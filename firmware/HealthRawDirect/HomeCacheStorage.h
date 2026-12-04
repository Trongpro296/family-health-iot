#pragma once
#include "HomeMeasurement.h"

namespace HomeCacheStorage {
// Lossless zero-run encoding of the existing CRC-protected cache. The RAM ABI,
// sixteen deduplication slots and command expiry/protection rules do not change.
constexpr size_t HEADER = 16;
constexpr size_t MAX_BYTES = HEADER + sizeof(HomeMeasure::CommandCache) +
                             (sizeof(HomeMeasure::CommandCache) + 127) / 128;
inline void put32(uint8_t* p, uint32_t v) {
  for (unsigned i = 0; i < 4; ++i) p[i] = uint8_t(v >> (8 * i));
}
inline uint32_t get32(const uint8_t* p) {
  uint32_t v = 0;
  for (unsigned i = 0; i < 4; ++i) v |= uint32_t(p[i]) << (8 * i);
  return v;
}
inline size_t encode(const HomeMeasure::CommandCache& cache, uint8_t* out, size_t cap) {
  if (!out || cap < HEADER || !HomeMeasure::validateCommandCache(cache)) return 0;
  const auto* src = reinterpret_cast<const uint8_t*>(&cache);
  size_t i = 0, n = HEADER;
  while (i < sizeof(cache)) {
    size_t run = 0;
    while (i + run < sizeof(cache) && !src[i + run] && run < 128) ++run;
    if (run >= 2) {
      if (n >= cap) return 0;
      out[n++] = uint8_t(0x80 | (run - 1));
      i += run;
    } else {
      const size_t start = i++;
      while (i < sizeof(cache) && i - start < 128) {
        if (!src[i] && i + 1 < sizeof(cache) && !src[i + 1]) break;
        ++i;
      }
      const size_t len = i - start;
      if (n + 1 + len > cap) return 0;
      out[n++] = uint8_t(len - 1);
      memcpy(out + n, src + start, len);
      n += len;
    }
  }
  memcpy(out, "HCC2", 4);
  put32(out + 4, sizeof(cache));
  put32(out + 8, uint32_t(n - HEADER));
  put32(out + 12, HomeMeasure::bytesCrc32(out + HEADER, n - HEADER));
  return n;
}
inline bool decode(const uint8_t* src, size_t bytes, HomeMeasure::CommandCache& cache) {
  if (!src) return false;
  if (bytes >= HEADER && memcmp(src, "HCC2", 4) == 0) {
    if (bytes > MAX_BYTES || get32(src + 4) != sizeof(cache) ||
        get32(src + 8) != bytes - HEADER ||
        get32(src + 12) != HomeMeasure::bytesCrc32(src + HEADER, bytes - HEADER)) return false;
    auto* out = reinterpret_cast<uint8_t*>(&cache);
    size_t i = HEADER, n = 0;
    while (i < bytes) {
      const uint8_t token = src[i++];
      const size_t len = (token & 0x7f) + 1;
      if (n + len > sizeof(cache)) return false;
      if (token & 0x80) memset(out + n, 0, len);
      else {
        if (i + len > bytes) return false;
        memcpy(out + n, src + i, len);
        i += len;
      }
      n += len;
    }
    return n == sizeof(cache) && HomeMeasure::validateCommandCache(cache);
  }
  // Read legacy cache_v1 unchanged. Failed reads are never silently reset.
  if (bytes != sizeof(cache)) return false;
  memcpy(&cache, src, bytes);
  return HomeMeasure::validateCommandCache(cache);
}
}  // namespace HomeCacheStorage
