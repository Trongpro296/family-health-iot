#pragma once
#include <memory>
#include <new>
#include "HomeCacheStorage.h"

namespace HomeCacheFile {
constexpr const char* PATH = "/home_cache.bin";
constexpr const char* TEMP = "/home_cache.tmp";
// Filesystem adapter is templated so the actual commit path can be fault-tested
// on the host. LittleFS rename replaces a file atomically; never unlink PATH.
template <typename FS> int load(FS& fs, HomeMeasure::CommandCache& cache) {
  if (!fs.exists(PATH)) return 0;
  auto f = fs.open(PATH, "r");
  if (!f) return -1;
  const size_t n = f.size();
  if (!n || n > HomeCacheStorage::MAX_BYTES) { f.close(); return -1; }
  std::unique_ptr<uint8_t[]> buf(new (std::nothrow) uint8_t[n]);
  const bool read = buf && f.read(buf.get(), n) == n;
  f.close();
  return read && HomeCacheStorage::decode(buf.get(), n, cache) ? 1 : -1;
}
template <typename FS> bool save(FS& fs, const HomeMeasure::CommandCache& cache) {
  std::unique_ptr<uint8_t[]> buf(new (std::nothrow) uint8_t[HomeCacheStorage::MAX_BYTES]);
  if (!buf) return false;
  const size_t n = HomeCacheStorage::encode(cache, buf.get(), HomeCacheStorage::MAX_BYTES);
  if (!n) return false;
  auto f = fs.open(TEMP, "w");
  if (!f) return false;
  const bool written = f.write(buf.get(), n) == n;
  f.flush();
  f.close();
  if (!written) return false;
  auto check = fs.open(TEMP, "r");
  if (!check) return false;
  bool same = check.size() == n;
  uint8_t chunk[128];
  for (size_t pos = 0; same && pos < n;) {
    const size_t len = n - pos > sizeof(chunk) ? sizeof(chunk) : n - pos;
    same = check.read(chunk, len) == len && memcmp(chunk, buf.get() + pos, len) == 0;
    pos += len;
  }
  check.close();
  return same && fs.rename(TEMP, PATH);
}
}  // namespace HomeCacheFile
