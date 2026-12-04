#pragma once
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "FirmwareTypes.h"

// Pure FIPS 180-4 SHA-256 implementation shared between ESP32 and host C++ tests.
namespace HomeCrypto {

class Sha256 {
 public:
  Sha256() { reset(); }

  void reset() {
    state_[0] = 0x6a09e667u;
    state_[1] = 0xbb67ae85u;
    state_[2] = 0x3c6ef372u;
    state_[3] = 0xa54ff53au;
    state_[4] = 0x510e527fu;
    state_[5] = 0x9b05688cu;
    state_[6] = 0x1f83d9abu;
    state_[7] = 0x5be0cd19u;
    bitlen_ = 0;
    datalen_ = 0;
  }

  void update(const uint8_t* data, size_t len) {
    for (size_t i = 0; i < len; ++i) {
      data_[datalen_++] = data[i];
      if (datalen_ == 64) {
        transform();
        bitlen_ += 512;
        datalen_ = 0;
      }
    }
  }

  void update(const char* text) {
    if (text) update(reinterpret_cast<const uint8_t*>(text), strlen(text));
  }

  void final(uint8_t hash[32]) {
    size_t i = datalen_;
    if (datalen_ < 56) {
      data_[i++] = 0x80;
      while (i < 56) data_[i++] = 0x00;
    } else {
      data_[i++] = 0x80;
      while (i < 64) data_[i++] = 0x00;
      transform();
      memset(data_, 0, 56);
    }
    bitlen_ += uint64_t(datalen_) * 8ULL;
    for (int j = 0; j < 8; ++j) {
      data_[63 - j] = uint8_t((bitlen_ >> (8 * j)) & 0xFFu);
    }
    transform();
    for (int j = 0; j < 8; ++j) {
      hash[j * 4 + 0] = uint8_t((state_[j] >> 24) & 0xFFu);
      hash[j * 4 + 1] = uint8_t((state_[j] >> 16) & 0xFFu);
      hash[j * 4 + 2] = uint8_t((state_[j] >> 8) & 0xFFu);
      hash[j * 4 + 3] = uint8_t(state_[j] & 0xFFu);
    }
  }

  void finalHex(char out[65]) {
    uint8_t hash[32];
    final(hash);
    for (int i = 0; i < 32; ++i) snprintf(out + i * 2, 3, "%02x", hash[i]);
    out[64] = '\0';
  }

 private:
  static inline uint32_t rotr(uint32_t x, uint32_t n) { return (x >> n) | (x << (32 - n)); }

  void transform() {
    static constexpr uint32_t k[64] = {
        0x428a2f98u, 0x71374491u, 0xb5c0fbcfu, 0xe9b5dba5u, 0x3956c25bu, 0x59f111f1u, 0x923f82a4u, 0xab1c5ed5u,
        0xd807aa98u, 0x12835b01u, 0x243185beu, 0x550c7dc3u, 0x72be5d74u, 0x80deb1feu, 0x9bdc06a7u, 0xc19bf174u,
        0xe49b69c1u, 0xefbe4786u, 0x0fc19dc6u, 0x240ca1ccu, 0x2de92c6fu, 0x4a7484aau, 0x5cb0a9dcu, 0x76f988dau,
        0x983e5152u, 0xa831c66du, 0xb00327c8u, 0xbf597fc7u, 0xc6e00bf3u, 0xd5a79147u, 0x06ca6351u, 0x14292967u,
        0x27b70a85u, 0x2e1b2138u, 0x4d2c6dfcu, 0x53380d13u, 0x650a7354u, 0x766a0abbu, 0x81c2c92eu, 0x92722c85u,
        0xa2bfe8a1u, 0xa81a664bu, 0xc24b8b70u, 0xc76c51a3u, 0xd192e819u, 0xd6990624u, 0xf40e3585u, 0x106aa070u,
        0x19a4c116u, 0x1e376c08u, 0x2748774cu, 0x34b0bcb5u, 0x391c0cb3u, 0x4ed8aa4au, 0x5b9cca4fu, 0x682e6ff3u,
        0x748f82eeu, 0x78a5636fu, 0x84c87814u, 0x8cc70208u, 0x90befffau, 0xa4506cebu, 0xbef9a3f7u, 0xc67178f2u};
    uint32_t m[64];
    for (int i = 0; i < 16; ++i) {
      m[i] = (uint32_t(data_[i * 4]) << 24) | (uint32_t(data_[i * 4 + 1]) << 16) |
             (uint32_t(data_[i * 4 + 2]) << 8) | uint32_t(data_[i * 4 + 3]);
    }
    for (int i = 16; i < 64; ++i) {
      uint32_t s0 = rotr(m[i - 15], 7) ^ rotr(m[i - 15], 18) ^ (m[i - 15] >> 3);
      uint32_t s1 = rotr(m[i - 2], 17) ^ rotr(m[i - 2], 19) ^ (m[i - 2] >> 10);
      m[i] = m[i - 16] + s0 + m[i - 7] + s1;
    }
    uint32_t a = state_[0], b = state_[1], c = state_[2], d = state_[3];
    uint32_t e = state_[4], f = state_[5], g = state_[6], h = state_[7];
    for (int i = 0; i < 64; ++i) {
      uint32_t s1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25);
      uint32_t ch = (e & f) ^ ((~e) & g);
      uint32_t t1 = h + s1 + ch + k[i] + m[i];
      uint32_t s0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22);
      uint32_t maj = (a & b) ^ (a & c) ^ (b & c);
      uint32_t t2 = s0 + maj;
      h = g; g = f; f = e; e = d + t1;
      d = c; c = b; b = a; a = t1 + t2;
    }
    state_[0] += a; state_[1] += b; state_[2] += c; state_[3] += d;
    state_[4] += e; state_[5] += f; state_[6] += g; state_[7] += h;
  }

  uint32_t state_[8]{};
  uint64_t bitlen_{0};
  uint8_t data_[64]{};
  size_t datalen_{0};
};

inline void sha256Hex(const char* text, char out[65]) {
  Sha256 h;
  h.update(text);
  h.finalHex(out);
}

inline void putU16Le(uint8_t* dst, uint16_t v) {
  dst[0] = uint8_t(v & 0xFFu);
  dst[1] = uint8_t((v >> 8) & 0xFFu);
}

inline void putU32Le(uint8_t* dst, uint32_t v) {
  dst[0] = uint8_t(v & 0xFFu);
  dst[1] = uint8_t((v >> 8) & 0xFFu);
  dst[2] = uint8_t((v >> 16) & 0xFFu);
  dst[3] = uint8_t((v >> 24) & 0xFFu);
}

// Matches measurement_contract.samples_digest(red, ir, rate=100) byte-for-byte:
// b"SLRAW1\0" + uint16 LE rate + uint16 LE count + count*(uint32 LE red + uint32 LE ir).
inline bool computeSamplesSha256(const Pair* pairs, uint16_t count, uint16_t rate, char out[65]) {
  if (!pairs || count != SESSION_PAIRS || rate != SAMPLE_HZ) return false;
  Sha256 h;
  static constexpr uint8_t header[7] = {'S', 'L', 'R', 'A', 'W', '1', 0};
  h.update(header, sizeof(header));
  uint8_t meta[4];
  putU16Le(meta, rate);
  putU16Le(meta + 2, count);
  h.update(meta, sizeof(meta));
  uint8_t pairBytes[8];
  for (uint16_t i = 0; i < count; ++i) {
    if (pairs[i].ir > 262143u || pairs[i].red > 262143u) return false;
    putU32Le(pairBytes, pairs[i].red);
    putU32Le(pairBytes + 4, pairs[i].ir);
    h.update(pairBytes, sizeof(pairBytes));
  }
  h.finalHex(out);
  return true;
}

}  // namespace HomeCrypto
