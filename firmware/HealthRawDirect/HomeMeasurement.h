#pragma once
#include <limits.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "FirmwareTypes.h"
#include "HomeSha256.h"

// Pure C++17 HOME_ASSESSMENT protocol, manifest, fence, and state-machine policy.
// Compiled by both ESP32 firmware and host native tests (no Arduino dependencies).
namespace HomeMeasure {

constexpr uint8_t PROTOCOL_VERSION = 1;
constexpr uint32_t MAX_COMMAND_BYTES = 1024;
constexpr uint32_t MAX_STATUS_BYTES = 1536;
constexpr uint32_t MAX_ACK_BYTES = 512;
constexpr uint32_t MAX_DEVICE_STATUS_BYTES = 768;
constexpr int64_t MAX_COMMAND_TTL_S = 30;
constexpr int64_t CONFIRM_BUDGET_S = 120;
constexpr int64_t SEARCH_BUDGET_S = 60;
constexpr int64_t MIN_TRUSTED_EPOCH_S = 1700000000LL;
constexpr int64_t MAX_EPOCH_S = 4102444800LL;
constexpr int32_t MAX_FENCE = 2147483647L;
constexpr size_t CMD_CACHE_CAPACITY = 16;

inline bool isLowerHex(const char* s, size_t len) {
  if (!s) return false;
  for (size_t i = 0; i < len; ++i) {
    char c = s[i];
    if (!((c >= '0' && c <= '9') || (c >= 'a' && c <= 'f'))) return false;
  }
  return s[len] == '\0';
}

inline bool validDeviceId(const char* s) {
  if (!s) return false;
  size_t n = strnlen(s, 32);
  if (n == 0 || n > 31) return false;
  for (size_t i = 0; i < n; ++i) {
    char c = s[i];
    if (!((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
          (c >= '0' && c <= '9') || c == '-' || c == '_')) return false;
  }
  return true;
}

inline bool validPrefixedId(const char* s, const char* prefix) {
  if (!s || !prefix) return false;
  size_t plen = strlen(prefix);
  if (strncmp(s, prefix, plen) != 0) return false;
  return isLowerHex(s + plen, 32);
}

inline bool validSessionId(const char* s) {
  if (!s) return false;
  size_t n = strnlen(s, 80);
  if (n == 0 || n > 79) return false;
  for (size_t i = 0; i < n; ++i) {
    char c = s[i];
    if (!((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
          (c >= '0' && c <= '9') || c == '_' || c == '.' || c == ':' || c == '-'))
      return false;
  }
  return true;
}

inline bool validAsciiPrint(const char* s, size_t maxLen) {
  if (!s) return false;
  size_t n = strnlen(s, maxLen + 1);
  if (n > maxLen) return false;
  for (size_t i = 0; i < n; ++i) {
    unsigned char c = static_cast<unsigned char>(s[i]);
    if (c < 32 || c > 126) return false;
  }
  return true;
}

enum class CommandType : uint8_t { NONE = 0, START = 1, CANCEL = 2, QUERY = 3 };

enum class Phase : uint8_t {
  IDLE = 0,
  ACCEPTED = 1,
  WAITING_CONFIRMATION = 2,
  WAITING_CONTACT = 3,
  ACQUIRING = 4,
  UPLOADING = 5,
  COMPLETE = 6,
  FAILED = 7,
  CANCELLED = 8,
  REJECTED = 9
};

inline const char* phaseName(Phase p) {
  switch (p) {
    case Phase::IDLE: return "idle";
    case Phase::ACCEPTED: return "accepted";
    case Phase::WAITING_CONFIRMATION: return "waiting_confirmation";
    case Phase::WAITING_CONTACT: return "waiting_contact";
    case Phase::ACQUIRING: return "acquiring";
    case Phase::UPLOADING: return "uploading";
    case Phase::COMPLETE: return "complete";
    case Phase::FAILED: return "failed";
    case Phase::CANCELLED: return "cancelled";
    case Phase::REJECTED: return "rejected";
  }
  return "failed";
}

inline bool isActivePhase(Phase p) {
  return p == Phase::ACCEPTED || p == Phase::WAITING_CONFIRMATION ||
         p == Phase::WAITING_CONTACT || p == Phase::ACQUIRING || p == Phase::UPLOADING;
}

inline bool isTerminalPhase(Phase p) {
  return p == Phase::COMPLETE || p == Phase::FAILED ||
         p == Phase::CANCELLED || p == Phase::REJECTED;
}

inline const char* commandTypeName(CommandType t) {
  switch (t) {
    case CommandType::START: return "start";
    case CommandType::CANCEL: return "cancel";
    case CommandType::QUERY: return "query";
    default: return "";
  }
}

struct Command {
  uint8_t schemaVersion;
  CommandType type;
  char deviceId[32];
  char commandId[37];
  bool hasIdentity;
  char requestId[37];
  char leaseToken[33];
  int32_t fence;
  char expectedBootId[38];
  int64_t issuedAtS;
  int64_t expiresAtS;
};

inline bool validateCommand(const Command& c, const char* expectedDevice) {
  if (c.schemaVersion != PROTOCOL_VERSION) return false;
  if (c.type != CommandType::START && c.type != CommandType::CANCEL && c.type != CommandType::QUERY)
    return false;
  if (!validDeviceId(c.deviceId) || (expectedDevice && strcmp(c.deviceId, expectedDevice) != 0))
    return false;
  if (!validPrefixedId(c.commandId, "cmd_")) return false;
  if (c.issuedAtS < 0 || c.issuedAtS > MAX_EPOCH_S || c.expiresAtS < 0 || c.expiresAtS > MAX_EPOCH_S)
    return false;
  int64_t ttl = c.expiresAtS - c.issuedAtS;
  if (ttl <= 0 || ttl > MAX_COMMAND_TTL_S) return false;
  if (c.type != CommandType::QUERY && !c.hasIdentity) return false;
  if (c.hasIdentity) {
    if (!validPrefixedId(c.requestId, "req_")) return false;
    if (!isLowerHex(c.leaseToken, 32)) return false;
    if (c.fence < 1 || c.fence > MAX_FENCE) return false;
    if (!validPrefixedId(c.expectedBootId, "boot_")) return false;
  } else {
    if (c.requestId[0] || c.leaseToken[0] || c.fence != 0 || c.expectedBootId[0]) return false;
  }
  return true;
}

inline bool serializeCanonicalCommand(const Command& c, char* out, size_t cap) {
  if (!validateCommand(c, nullptr)) return false;
  int n = 0;
  if (c.hasIdentity) {
    n = snprintf(
        out, cap,
        "{\"command_id\":\"%s\",\"device_id\":\"%s\",\"expected_boot_id\":\"%s\","
        "\"expires_at_s\":%lld,\"fence\":%ld,\"issued_at_s\":%lld,"
        "\"lease_token\":\"%s\",\"request_id\":\"%s\",\"schema_version\":%u,\"type\":\"%s\"}",
        c.commandId, c.deviceId, c.expectedBootId, (long long)c.expiresAtS, (long)c.fence,
        (long long)c.issuedAtS, c.leaseToken, c.requestId, (unsigned)c.schemaVersion,
        commandTypeName(c.type));
  } else {
    n = snprintf(
        out, cap,
        "{\"command_id\":\"%s\",\"device_id\":\"%s\",\"expected_boot_id\":null,"
        "\"expires_at_s\":%lld,\"fence\":null,\"issued_at_s\":%lld,"
        "\"lease_token\":null,\"request_id\":null,\"schema_version\":%u,\"type\":\"%s\"}",
        c.commandId, c.deviceId, (long long)c.expiresAtS, (long long)c.issuedAtS,
        (unsigned)c.schemaVersion, commandTypeName(c.type));
  }
  return n > 0 && size_t(n) < cap;
}

inline bool commandDigest(const Command& c, char out[65]) {
  char buf[MAX_COMMAND_BYTES];
  if (!serializeCanonicalCommand(c, buf, sizeof(buf))) return false;
  HomeCrypto::sha256Hex(buf, out);
  return true;
}

struct StatusMessage {
  uint8_t schemaVersion;
  char deviceId[32];
  char requestId[37];
  char leaseToken[33];
  int32_t fence;
  char bootId[38];
  int32_t revision;
  bool hasSession;
  char sessionId[80];
  Phase state;
  char reason[32];
  uint16_t sampleCount;
  bool hasSamplesSha;
  char samplesSha256[65];
  bool clockSynced;
  int64_t reportedAtS;
  uint32_t uptimeMs;
  char digest[65];
};

inline bool validStatusFields(const StatusMessage& s) {
  if (s.schemaVersion != PROTOCOL_VERSION) return false;
  if (!validDeviceId(s.deviceId)) return false;
  if (!validPrefixedId(s.requestId, "req_")) return false;
  if (!isLowerHex(s.leaseToken, 32)) return false;
  if (s.fence < 1 || s.fence > MAX_FENCE) return false;
  if (!validPrefixedId(s.bootId, "boot_")) return false;
  if (s.revision < 1 || s.revision > MAX_FENCE) return false;
  if (s.state == Phase::IDLE) return false;
  if (!validAsciiPrint(s.reason, 31) || !s.reason[0]) return false;
  if (s.sampleCount != 0 && s.sampleCount != SESSION_PAIRS) return false;
  if ((s.sampleCount == SESSION_PAIRS) != s.hasSamplesSha) return false;
  if (s.hasSamplesSha && !isLowerHex(s.samplesSha256, 64)) return false;
  if (s.hasSession && !validSessionId(s.sessionId)) return false;
  if (!s.hasSession && s.sessionId[0]) return false;
  if (s.state == Phase::REJECTED && (s.hasSession || s.sampleCount != 0)) return false;
  if (isActivePhase(s.state) || s.state == Phase::COMPLETE) {
    if (!s.hasSession || strcmp(s.reason, "none") != 0) return false;
  }
  if (s.state == Phase::UPLOADING || s.state == Phase::COMPLETE) {
    if (s.sampleCount != SESSION_PAIRS || !s.hasSamplesSha) return false;
  }
  if (s.state == Phase::FAILED || s.state == Phase::CANCELLED || s.state == Phase::REJECTED) {
    if (strcmp(s.reason, "none") == 0) return false;
  }
  if (s.clockSynced && (s.reportedAtS < 0 || s.reportedAtS > MAX_EPOCH_S)) return false;
  return true;
}

inline bool serializeStatusBodyNoDigest(const StatusMessage& s, char* out, size_t cap) {
  if (!validStatusFields(s)) return false;
  char reportedBuf[24];
  if (s.clockSynced) snprintf(reportedBuf, sizeof(reportedBuf), "%lld", (long long)s.reportedAtS);
  else snprintf(reportedBuf, sizeof(reportedBuf), "null");

  char sessionBuf[90];
  if (s.hasSession) snprintf(sessionBuf, sizeof(sessionBuf), "\"%s\"", s.sessionId);
  else snprintf(sessionBuf, sizeof(sessionBuf), "null");

  char shaBuf[70];
  if (s.hasSamplesSha) snprintf(shaBuf, sizeof(shaBuf), "\"%s\"", s.samplesSha256);
  else snprintf(shaBuf, sizeof(shaBuf), "null");

  // Keys strictly in alphabetical order matching Python json.dumps(..., sort_keys=True, separators=(",", ":")).
  int n = snprintf(
      out, cap,
      "{\"boot_id\":\"%s\",\"clock_synced\":%s,\"device_id\":\"%s\",\"fence\":%ld,"
      "\"lease_token\":\"%s\",\"reason\":\"%s\",\"reported_at_s\":%s,"
      "\"request_id\":\"%s\",\"revision\":%ld,\"sample_count\":%u,"
      "\"samples_sha256\":%s,\"schema_version\":%u,\"session_id\":%s,"
      "\"state\":\"%s\",\"type\":\"measurement_status\",\"uptime_ms\":%lu}",
      s.bootId, s.clockSynced ? "true" : "false", s.deviceId, (long)s.fence,
      s.leaseToken, s.reason, reportedBuf, s.requestId, (long)s.revision,
      (unsigned)s.sampleCount, shaBuf, (unsigned)s.schemaVersion, sessionBuf,
      phaseName(s.state), (unsigned long)s.uptimeMs);
  return n > 0 && size_t(n) < cap;
}

inline bool finalizeAndSerializeStatus(StatusMessage& s, char* out, size_t cap) {
  char body[MAX_STATUS_BYTES];
  if (!serializeStatusBodyNoDigest(s, body, sizeof(body))) return false;
  HomeCrypto::sha256Hex(body, s.digest);

  // Insert "digest":"..." right after "device_id":"..." to preserve sorted canonical keys.
  const char* anchor = strstr(body, ",\"fence\":");
  if (!anchor) return false;
  size_t prefixLen = size_t(anchor - body);
  int n = snprintf(out, cap, "%.*s,\"digest\":\"%s\"%s", int(prefixLen), body, s.digest, anchor);
  return n > 0 && size_t(n) < cap;
}

struct DeviceStatus {
  uint8_t schemaVersion;
  char deviceId[32];
  char commandId[37];
  char bootId[38];
  bool hasActive;
  char activeRequestId[37];
  int32_t activeFence;
  int32_t lastFence;
  char phase[16];  // idle | busy | recovering | fault
  uint8_t rawPending;
  uint8_t metadataPending;
  bool clockSynced;
  uint32_t uptimeMs;
};

inline bool serializeDeviceStatus(const DeviceStatus& ds, char* out, size_t cap) {
  if (ds.schemaVersion != PROTOCOL_VERSION || !validDeviceId(ds.deviceId) ||
      !validPrefixedId(ds.commandId, "cmd_") || !validPrefixedId(ds.bootId, "boot_"))
    return false;
  if (ds.rawPending > 8 || ds.metadataPending > 64 || ds.lastFence < 0) return false;
  if (ds.hasActive && (!validPrefixedId(ds.activeRequestId, "req_") || ds.activeFence < 1))
    return false;
  if (!strcmp(ds.phase, "idle") && (ds.hasActive || ds.rawPending || ds.metadataPending))
    return false;
  char reqBuf[42], fenceBuf[16];
  if (ds.hasActive) {
    snprintf(reqBuf, sizeof(reqBuf), "\"%s\"", ds.activeRequestId);
    snprintf(fenceBuf, sizeof(fenceBuf), "%ld", (long)ds.activeFence);
  } else {
    snprintf(reqBuf, sizeof(reqBuf), "null");
    snprintf(fenceBuf, sizeof(fenceBuf), "null");
  }
  int n = snprintf(
      out, cap,
      "{\"active_fence\":%s,\"active_request_id\":%s,\"boot_id\":\"%s\","
      "\"clock_synced\":%s,\"command_id\":\"%s\",\"device_id\":\"%s\","
      "\"last_fence\":%ld,\"metadata_pending\":%u,\"phase\":\"%s\","
      "\"raw_pending\":%u,\"schema_version\":%u,\"type\":\"device_status\",\"uptime_ms\":%lu}",
      fenceBuf, reqBuf, ds.bootId, ds.clockSynced ? "true" : "false",
      ds.commandId, ds.deviceId, (long)ds.lastFence, (unsigned)ds.metadataPending,
      ds.phase, (unsigned)ds.rawPending, (unsigned)ds.schemaVersion,
      (unsigned long)ds.uptimeMs);
  return n > 0 && size_t(n) < cap;
}

struct StatusAck {
  uint8_t schemaVersion;
  char deviceId[32];
  char requestId[37];
  int32_t revision;
  char digest[65];
  bool saved;
  bool finalized;
};

// Strict flat-JSON parser for measurement_control and measurement_status_ack.
// Enforces exact key count, no duplicate keys, no unknown keys, strict int vs bool,
// ASCII printable strings, and no trailing garbage.
namespace JsonWire {

inline void skipWs(const char*& p, const char* end) {
  while (p < end && (*p == ' ' || *p == '\t' || *p == '\r' || *p == '\n')) ++p;
}

inline bool parseString(const char*& p, const char* end, char* out, size_t cap) {
  if (p >= end || *p != '"') return false;
  ++p;
  size_t len = 0;
  while (p < end && *p != '"') {
    unsigned char c = static_cast<unsigned char>(*p++);
    if (c == '\\' || c < 32 || c > 126) return false;  // IDs/enums/tokens require unescaped ASCII.
    if (len + 1 >= cap) return false;
    out[len++] = static_cast<char>(c);
  }
  if (p >= end || *p != '"') return false;
  ++p;
  out[len] = '\0';
  return true;
}

inline bool parseInt64(const char*& p, const char* end, int64_t& val) {
  if (p >= end) return false;
  bool neg = false;
  if (*p == '-') { neg = true; ++p; }
  if (p >= end || *p < '0' || *p > '9') return false;
  if (*p == '0' && (p + 1 < end) && (p[1] >= '0' && p[1] <= '9')) return false;
  uint64_t acc = 0;
  while (p < end && *p >= '0' && *p <= '9') {
    uint64_t digit = uint64_t(*p++ - '0');
    if (acc > (uint64_t(INT64_MAX) - digit) / 10ULL) return false;
    acc = acc * 10ULL + digit;
  }
  if (p < end && (*p == '.' || *p == 'e' || *p == 'E')) return false;
  val = neg ? -int64_t(acc) : int64_t(acc);
  return true;
}

inline bool parseBool(const char*& p, const char* end, bool& val) {
  if (end - p >= 4 && memcmp(p, "true", 4) == 0) { val = true; p += 4; return true; }
  if (end - p >= 5 && memcmp(p, "false", 5) == 0) { val = false; p += 5; return true; }
  return false;
}

inline bool parseNull(const char*& p, const char* end) {
  if (end - p >= 4 && memcmp(p, "null", 4) == 0) { p += 4; return true; }
  return false;
}

inline bool parseCommand(const char* raw, size_t len, const char* expectedDevice, Command& out) {
  memset(&out, 0, sizeof(out));
  if (!raw || len == 0 || len > MAX_COMMAND_BYTES) return false;
  const char* p = raw;
  const char* end = raw + len;
  skipWs(p, end);
  if (p >= end || *p != '{') return false;
  ++p;

  uint32_t seenMask = 0;
  bool sawNullId = false, sawSetId = false;
  uint8_t idMask = 0;

  while (true) {
    skipWs(p, end);
    if (p < end && *p == '}') { ++p; break; }
    if (seenMask != 0) {
      if (p >= end || *p != ',') return false;
      ++p;
      skipWs(p, end);
    }
    char key[32];
    if (!parseString(p, end, key, sizeof(key))) return false;
    skipWs(p, end);
    if (p >= end || *p != ':') return false;
    ++p;
    skipWs(p, end);

    int bit = -1;
    if (strcmp(key, "schema_version") == 0) {
      bit = 0;
      int64_t v = 0;
      if (!parseInt64(p, end, v) || v != PROTOCOL_VERSION) return false;
      out.schemaVersion = uint8_t(v);
    } else if (strcmp(key, "type") == 0) {
      bit = 1;
      char v[16];
      if (!parseString(p, end, v, sizeof(v))) return false;
      if (strcmp(v, "start") == 0) out.type = CommandType::START;
      else if (strcmp(v, "cancel") == 0) out.type = CommandType::CANCEL;
      else if (strcmp(v, "query") == 0) out.type = CommandType::QUERY;
      else return false;
    } else if (strcmp(key, "device_id") == 0) {
      bit = 2;
      if (!parseString(p, end, out.deviceId, sizeof(out.deviceId))) return false;
    } else if (strcmp(key, "command_id") == 0) {
      bit = 3;
      if (!parseString(p, end, out.commandId, sizeof(out.commandId))) return false;
    } else if (strcmp(key, "request_id") == 0) {
      bit = 4;
      if (parseNull(p, end)) { sawNullId = true; }
      else if (parseString(p, end, out.requestId, sizeof(out.requestId))) { sawSetId = true; idMask |= 1; }
      else return false;
    } else if (strcmp(key, "lease_token") == 0) {
      bit = 5;
      if (parseNull(p, end)) { sawNullId = true; }
      else if (parseString(p, end, out.leaseToken, sizeof(out.leaseToken))) { sawSetId = true; idMask |= 2; }
      else return false;
    } else if (strcmp(key, "fence") == 0) {
      bit = 6;
      if (parseNull(p, end)) { sawNullId = true; }
      else {
        int64_t v = 0;
        if (!parseInt64(p, end, v) || v < 1 || v > MAX_FENCE) return false;
        out.fence = int32_t(v);
        sawSetId = true;
        idMask |= 4;
      }
    } else if (strcmp(key, "expected_boot_id") == 0) {
      bit = 7;
      if (parseNull(p, end)) { sawNullId = true; }
      else if (parseString(p, end, out.expectedBootId, sizeof(out.expectedBootId))) { sawSetId = true; idMask |= 8; }
      else return false;
    } else if (strcmp(key, "issued_at_s") == 0) {
      bit = 8;
      if (!parseInt64(p, end, out.issuedAtS)) return false;
    } else if (strcmp(key, "expires_at_s") == 0) {
      bit = 9;
      if (!parseInt64(p, end, out.expiresAtS)) return false;
    } else {
      return false;  // Reject unknown fields.
    }

    if (seenMask & (1u << bit)) return false;  // Reject duplicate keys.
    seenMask |= (1u << bit);
  }
  skipWs(p, end);
  if (p != end) return false;
  if (seenMask != ((1u << 10) - 1u)) return false;
  if (sawNullId && sawSetId) return false;
  out.hasIdentity = sawSetId && (idMask == 0x0Fu);
  return validateCommand(out, expectedDevice);
}

inline bool parseStatusAck(const char* raw, size_t len, const char* expectedDevice, StatusAck& out) {
  memset(&out, 0, sizeof(out));
  if (!raw || len == 0 || len > MAX_ACK_BYTES) return false;
  const char* p = raw;
  const char* end = raw + len;
  skipWs(p, end);
  if (p >= end || *p != '{') return false;
  ++p;

  uint32_t seenMask = 0;
  while (true) {
    skipWs(p, end);
    if (p < end && *p == '}') { ++p; break; }
    if (seenMask != 0) {
      if (p >= end || *p != ',') return false;
      ++p;
      skipWs(p, end);
    }
    char key[32];
    if (!parseString(p, end, key, sizeof(key))) return false;
    skipWs(p, end);
    if (p >= end || *p != ':') return false;
    ++p;
    skipWs(p, end);

    int bit = -1;
    if (strcmp(key, "schema_version") == 0) {
      bit = 0;
      int64_t v = 0;
      if (!parseInt64(p, end, v) || v != PROTOCOL_VERSION) return false;
      out.schemaVersion = uint8_t(v);
    } else if (strcmp(key, "type") == 0) {
      bit = 1;
      char v[32];
      if (!parseString(p, end, v, sizeof(v)) || strcmp(v, "measurement_status_ack") != 0) return false;
    } else if (strcmp(key, "device_id") == 0) {
      bit = 2;
      if (!parseString(p, end, out.deviceId, sizeof(out.deviceId))) return false;
    } else if (strcmp(key, "request_id") == 0) {
      bit = 3;
      if (!parseString(p, end, out.requestId, sizeof(out.requestId))) return false;
    } else if (strcmp(key, "revision") == 0) {
      bit = 4;
      int64_t v = 0;
      if (!parseInt64(p, end, v) || v < 1 || v > MAX_FENCE) return false;
      out.revision = int32_t(v);
    } else if (strcmp(key, "digest") == 0) {
      bit = 5;
      if (!parseString(p, end, out.digest, sizeof(out.digest))) return false;
    } else if (strcmp(key, "saved") == 0) {
      bit = 6;
      if (!parseBool(p, end, out.saved) || !out.saved) return false;
    } else if (strcmp(key, "finalized") == 0) {
      bit = 7;
      if (!parseBool(p, end, out.finalized)) return false;
    } else {
      return false;
    }
    if (seenMask & (1u << bit)) return false;
    seenMask |= (1u << bit);
  }
  skipWs(p, end);
  if (p != end || seenMask != ((1u << 8) - 1u)) return false;
  if (!validDeviceId(out.deviceId) || (expectedDevice && strcmp(out.deviceId, expectedDevice) != 0))
    return false;
  if (!validPrefixedId(out.requestId, "req_") || !isLowerHex(out.digest, 64)) return false;
  return true;
}

}  // namespace JsonWire

// Durable persistence snapshots with CRC32 verification.
constexpr uint32_t FENCE_MAGIC = 0x534C4631u;    // SLF1
constexpr uint32_t CMD_CACHE_MAGIC = 0x534C4331u; // SLC1
constexpr uint32_t MANIFEST_MAGIC = 0x534C4D31u;  // SLM1

inline uint32_t bytesCrc32(const uint8_t* p, size_t n) {
  return crc32Update(0xFFFFFFFFUL, p, n) ^ 0xFFFFFFFFUL;
}

struct FenceJournal {
  uint32_t magic;
  uint16_t version;
  uint16_t reserved;
  int32_t lastFence;
  uint32_t crc;
};

inline void finalizeFence(FenceJournal& fj) {
  fj.magic = FENCE_MAGIC;
  fj.version = 1;
  fj.reserved = 0;
  fj.crc = bytesCrc32(reinterpret_cast<const uint8_t*>(&fj), offsetof(FenceJournal, crc));
}

inline bool validateFence(const FenceJournal& fj) {
  if (fj.magic != FENCE_MAGIC || fj.version != 1 || fj.lastFence < 0 || fj.lastFence > MAX_FENCE)
    return false;
  return fj.crc == bytesCrc32(reinterpret_cast<const uint8_t*>(&fj), offsetof(FenceJournal, crc));
}

enum class CachedReplyKind : uint8_t { NONE = 0, DEVICE_STATUS = 1, STATUS = 2 };

struct CommandCacheEntry {
  char commandId[37];
  char commandDigest[65];
  int64_t expiresAtS;
  CachedReplyKind replyKind;
  bool hasStatus;
  StatusMessage status;
  DeviceStatus deviceStatus;
};

struct CommandCache {
  uint32_t magic;
  uint16_t version;
  uint16_t nextSlot;
  CommandCacheEntry entries[CMD_CACHE_CAPACITY];
  uint32_t crc;

  int findById(const char* cmdId) const {
    for (size_t i = 0; i < CMD_CACHE_CAPACITY; ++i) {
      if (entries[i].commandId[0] && strcmp(entries[i].commandId, cmdId) == 0) return int(i);
    }
    return -1;
  }

  int selectSlot(const char* cmdId, int64_t nowS, bool clockSynced,
                 const char* protectedCommandId = nullptr) const {
    int idx = findById(cmdId);
    if (idx >= 0) return idx;
    // 1. Prefer empty slot.
    for (size_t i = 0; i < CMD_CACHE_CAPACITY; ++i) {
      if (!entries[i].commandId[0]) return int(i);
    }
    // 2. Prefer expired non-protected slot when clock is trusted.
    if (clockSynced && nowS >= MIN_TRUSTED_EPOCH_S) {
      for (size_t i = 0; i < CMD_CACHE_CAPACITY; ++i) {
        bool isProtected = protectedCommandId && protectedCommandId[0] &&
                           strcmp(entries[i].commandId, protectedCommandId) == 0;
        if (!isProtected && entries[i].expiresAtS <= nowS) return int(i);
      }
    }
    // 3. Read-only QUERY entries (DEVICE_STATUS) can rotate cleanly without
    // ever evicting unexpired side-effecting START/CANCEL entries (STATUS).
    for (size_t k = 0; k < CMD_CACHE_CAPACITY; ++k) {
      size_t cand = (nextSlot + k) % CMD_CACHE_CAPACITY;
      bool isProtected = protectedCommandId && protectedCommandId[0] &&
                         strcmp(entries[cand].commandId, protectedCommandId) == 0;
      if (!isProtected && entries[cand].replyKind == CachedReplyKind::DEVICE_STATUS) {
        return int(cand);
      }
    }
    // Cache is genuinely full of unexpired STATUS entries (plus any protected entry).
    return -1;
  }

  bool record(const Command& cmd, const char cmdDigest[65], CachedReplyKind kind,
              const StatusMessage* status, const DeviceStatus* devStatus, int64_t nowS,
              bool clockSynced, const char* protectedCommandId = nullptr, int* outIdx = nullptr) {
    int existing = findById(cmd.commandId);
    int idx = existing >= 0 ? existing : selectSlot(cmd.commandId, nowS, clockSynced, protectedCommandId);
    if (idx < 0) return false;
    if (existing < 0) {
      nextSlot = uint16_t((idx + 1) % CMD_CACHE_CAPACITY);
    }
    CommandCacheEntry& e = entries[idx];
    memset(&e, 0, sizeof(e));
    snprintf(e.commandId, sizeof(e.commandId), "%s", cmd.commandId);
    snprintf(e.commandDigest, sizeof(e.commandDigest), "%s", cmdDigest);
    e.expiresAtS = cmd.expiresAtS;
    e.replyKind = kind;
    if (status) {
      e.hasStatus = true;
      e.status = *status;
    }
    if (devStatus) e.deviceStatus = *devStatus;
    if (outIdx) *outIdx = idx;
    return true;
  }
};

inline void finalizeCommandCache(CommandCache& cc) {
  cc.magic = CMD_CACHE_MAGIC;
  cc.version = 1;
  cc.crc = bytesCrc32(reinterpret_cast<const uint8_t*>(&cc), offsetof(CommandCache, crc));
}

inline bool validateCommandCache(const CommandCache& cc) {
  if (cc.magic != CMD_CACHE_MAGIC || cc.version != 1 || cc.nextSlot >= CMD_CACHE_CAPACITY)
    return false;
  return cc.crc == bytesCrc32(reinterpret_cast<const uint8_t*>(&cc), offsetof(CommandCache, crc));
}

struct Manifest {
  uint32_t magic;
  uint16_t version;
  uint8_t active;
  uint8_t rawCommitted;
  uint8_t rawUploaded;
  uint8_t lastStatusSaved;
  uint8_t terminalAcked;
  uint8_t reserved;
  char deviceId[32];
  char requestId[37];
  char commandId[37];
  char commandDigest[65];
  char leaseToken[33];
  int32_t fence;
  char sessionId[80];
  char originBootId[38];
  Phase phase;
  int32_t revision;
  int64_t confirmDeadlineS;
  int64_t searchDeadlineS;
  uint16_t sampleCount;
  char samplesSha256[65];
  char reason[32];
  StatusMessage lastStatus;
  uint32_t crc;
};

inline void finalizeManifest(Manifest& m) {
  m.magic = MANIFEST_MAGIC;
  m.version = 1;
  m.crc = bytesCrc32(reinterpret_cast<const uint8_t*>(&m), offsetof(Manifest, crc));
}

inline bool validateManifest(const Manifest& m) {
  if (m.magic != MANIFEST_MAGIC || m.version != 1) return false;
  if (m.crc != bytesCrc32(reinterpret_cast<const uint8_t*>(&m), offsetof(Manifest, crc)))
    return false;
  if (!m.active) {
    return m.phase == Phase::IDLE && !m.rawCommitted && !m.rawUploaded && !m.terminalAcked;
  }
  if (!validDeviceId(m.deviceId) || !validPrefixedId(m.requestId, "req_") ||
      !validPrefixedId(m.commandId, "cmd_") || !isLowerHex(m.commandDigest, 64) ||
      !isLowerHex(m.leaseToken, 32) || m.fence < 1 || m.fence > MAX_FENCE ||
      !validPrefixedId(m.originBootId, "boot_") || !validSessionId(m.sessionId))
    return false;
  if (m.phase == Phase::IDLE || m.revision < 1 || m.revision > MAX_FENCE) return false;
  if (m.rawUploaded && !m.rawCommitted) return false;
  if (m.rawCommitted) {
    if (m.sampleCount != SESSION_PAIRS || !isLowerHex(m.samplesSha256, 64)) return false;
  } else {
    if (m.sampleCount != 0 || m.samplesSha256[0] != '\0') return false;
  }
  if ((m.phase == Phase::UPLOADING || m.phase == Phase::COMPLETE) && !m.rawCommitted) return false;
  if (m.phase == Phase::COMPLETE && !m.rawUploaded) return false;
  if (!validStatusFields(m.lastStatus)) return false;
  if (strcmp(m.lastStatus.deviceId, m.deviceId) != 0 ||
      strcmp(m.lastStatus.requestId, m.requestId) != 0 ||
      strcmp(m.lastStatus.leaseToken, m.leaseToken) != 0 ||
      m.lastStatus.fence != m.fence ||
      m.lastStatus.revision != m.revision ||
      m.lastStatus.state != m.phase ||
      !m.lastStatus.hasSession ||
      strcmp(m.lastStatus.sessionId, m.sessionId) != 0)
    return false;
  if ((m.rawCommitted != 0) != m.lastStatus.hasSamplesSha) return false;
  if (m.rawCommitted) {
    if (m.lastStatus.sampleCount != m.sampleCount ||
        strcmp(m.lastStatus.samplesSha256, m.samplesSha256) != 0)
      return false;
  } else if (m.lastStatus.sampleCount != 0) {
    return false;
  }
  return true;
}

static_assert(sizeof(FenceJournal) <= 64, "FenceJournal must stay compact in NVS");
static_assert(sizeof(Manifest) <= 2048, "Manifest must fit in a single NVS blob page");
static_assert(sizeof(CommandCache) <= 12288, "CommandCache must stay bounded inside default NVS partition");

struct CommandOutcome {
  bool accepted{false};
  bool duplicate{false};
  bool conflict{false};
  bool cacheFull{false};
  bool emitStatus{false};
  bool emitDeviceStatus{false};
  bool startConfirmed{false};
  bool abortCapture{false};
  StatusMessage status{};
  DeviceStatus deviceStatus{};
};

// Stack-safe single-slot delta backup (~1.3 KB) for atomic NVS rollback if persistence fails.
struct StateBackup {
  FenceJournal fence{};
  Manifest manifest{};
  uint16_t nextSlot{0};
  uint32_t cacheCrc{0};
  int cacheIdx{-1};
  bool hasCacheSlot{false};
  CommandCacheEntry cacheEntry{};
  uint32_t conflictCount{0};
};

// Pure protocol/state-machine coordinator. Callers persist FenceJournal, Manifest,
// and CommandCache before publishing emitted messages.
class Controller {
 public:
  FenceJournal fence{};
  Manifest manifest{};
  CommandCache cache{};
  char deviceId[32]{};
  char bootId[38]{};
  bool storageFault{false};
  uint32_t sessionCounter{0};
  uint32_t conflictCount{0};

  void initFresh(const char* devId, const char* boot) {
    memset(&fence, 0, sizeof(fence));
    finalizeFence(fence);
    memset(&manifest, 0, sizeof(manifest));
    manifest.phase = Phase::IDLE;
    finalizeManifest(manifest);
    memset(&cache, 0, sizeof(cache));
    finalizeCommandCache(cache);
    snprintf(deviceId, sizeof(deviceId), "%s", devId ? devId : "");
    snprintf(bootId, sizeof(bootId), "%s", boot ? boot : "");
    storageFault = false;
    conflictCount = 0;
  }

  void rollbackCommand(const StateBackup& b) {
    fence = b.fence;
    manifest = b.manifest;
    cache.nextSlot = b.nextSlot;
    cache.crc = b.cacheCrc;
    if (b.hasCacheSlot && b.cacheIdx >= 0 && b.cacheIdx < int(CMD_CACHE_CAPACITY)) {
      cache.entries[b.cacheIdx] = b.cacheEntry;
    }
    conflictCount = b.conflictCount;
    storageFault = true;
  }

  bool hasLiveRequest() const { return manifest.active && !isTerminalPhase(manifest.phase); }

  bool hasUnfinalizedMetadata() const {
    return manifest.active && (!isTerminalPhase(manifest.phase) || !manifest.terminalAcked);
  }

  DeviceStatus buildDeviceStatus(const char* cmdId, bool clockSynced, uint32_t uptimeMs,
                                 uint8_t rawBacklogCount) const {
    DeviceStatus ds{};
    ds.schemaVersion = PROTOCOL_VERSION;
    snprintf(ds.deviceId, sizeof(ds.deviceId), "%s", deviceId);
    snprintf(ds.commandId, sizeof(ds.commandId), "%s", cmdId);
    snprintf(ds.bootId, sizeof(ds.bootId), "%s", bootId);
    ds.lastFence = fence.lastFence;
    ds.rawPending = rawBacklogCount;
    ds.metadataPending = hasUnfinalizedMetadata() ? 1 : 0;
    ds.clockSynced = clockSynced;
    ds.uptimeMs = uptimeMs;
    if (storageFault) {
      snprintf(ds.phase, sizeof(ds.phase), "fault");
    } else if (hasLiveRequest()) {
      ds.hasActive = true;
      snprintf(ds.activeRequestId, sizeof(ds.activeRequestId), "%s", manifest.requestId);
      ds.activeFence = manifest.fence;
      snprintf(ds.phase, sizeof(ds.phase), "busy");
    } else if (ds.rawPending > 0 || ds.metadataPending > 0) {
      snprintf(ds.phase, sizeof(ds.phase), "recovering");
    } else {
      snprintf(ds.phase, sizeof(ds.phase), "idle");
    }
    return ds;
  }

  // Called once at boot after loading persisted FenceJournal/Manifest/CommandCache.
  bool recoverAfterBoot(const Pair* readyPairs, uint16_t readyCount, uint16_t readyRate,
                        int64_t nowS, bool clockSynced, uint32_t uptimeMs) {
    if (storageFault || !manifest.active) return false;
    if (manifest.phase == Phase::REJECTED) {
      return !manifest.terminalAcked;
    }
    if (readyPairs && readyCount == SESSION_PAIRS) {
      char sha[65];
      if (!HomeCrypto::computeSamplesSha256(readyPairs, readyCount, readyRate, sha)) {
        storageFault = true;
        return false;
      }
      if (!manifest.rawCommitted) {
        if (isActivePhase(manifest.phase)) {
          manifest.rawCommitted = 1;
          manifest.sampleCount = readyCount;
          snprintf(manifest.samplesSha256, sizeof(manifest.samplesSha256), "%s", sha);
          transitionTo(Phase::UPLOADING, "none", true, nowS, clockSynced, uptimeMs);
          return true;
        }
        return !manifest.terminalAcked;
      }
      if (strcmp(sha, manifest.samplesSha256) != 0) {
        storageFault = true;
        return false;
      }
      return !manifest.terminalAcked;
    }
    if (manifest.phase == Phase::UPLOADING && !manifest.rawUploaded && !manifest.terminalAcked) {
      // Committed raw file vanished before upload finished; report storage_error cleanly.
      manifest.rawCommitted = 0;
      manifest.sampleCount = 0;
      manifest.samplesSha256[0] = '\0';
      transitionTo(Phase::FAILED, "storage_error", false, nowS, clockSynced, uptimeMs);
      return true;
    }
    if (manifest.phase == Phase::COMPLETE || manifest.rawCommitted) {
      return !manifest.terminalAcked;
    }
    if (isActivePhase(manifest.phase)) {
      // Interrupted before raw file was durably committed; fail cleanly with existing sessionId.
      transitionTo(Phase::FAILED, "interrupted", false, nowS, clockSynced, uptimeMs);
      return true;
    }
    return !manifest.terminalAcked;
  }

  CommandOutcome handleCommand(const Command& cmd, int64_t nowS, bool clockSynced, uint32_t uptimeMs,
                               bool sensorsOK, bool flashOK, uint8_t rawBacklogCount,
                               uint32_t randomA = 0, uint32_t randomB = 0,
                               StateBackup* backup = nullptr) {
    CommandOutcome out{};
    if (backup) {
      backup->fence = fence;
      backup->manifest = manifest;
      backup->nextSlot = cache.nextSlot;
      backup->cacheCrc = cache.crc;
      backup->cacheIdx = -1;
      backup->hasCacheSlot = false;
      backup->conflictCount = conflictCount;
    }
    if (!validateCommand(cmd, deviceId)) return out;
    char cmdDig[65];
    if (!commandDigest(cmd, cmdDig)) return out;

    // 1. Check duplicate/conflict command cache BEFORE expiry checks (DATA-01).
    int cachedIdx = cache.findById(cmd.commandId);
    if (cachedIdx >= 0) {
      const CommandCacheEntry& entry = cache.entries[cachedIdx];
      if (strcmp(entry.commandDigest, cmdDig) != 0) {
        ++conflictCount;
        out.conflict = true;
        return out;
      }
      out.duplicate = true;
      out.accepted = true;
      if (entry.replyKind == CachedReplyKind::DEVICE_STATUS) {
        out.emitDeviceStatus = true;
        out.deviceStatus = entry.deviceStatus;
      } else if (entry.replyKind == CachedReplyKind::STATUS && entry.hasStatus) {
        out.emitStatus = true;
        out.status = entry.status;
      }
      return out;
    }

    auto recordWithBackup = [&](CachedReplyKind kind, const StatusMessage* st,
                                const DeviceStatus* ds, const char* protCmd) -> bool {
      int targetSlot = cache.selectSlot(cmd.commandId, nowS, clockSynced, protCmd);
      if (targetSlot < 0) {
        out.cacheFull = true;
        return false;
      }
      if (backup) {
        backup->cacheIdx = targetSlot;
        backup->hasCacheSlot = true;
        backup->cacheEntry = cache.entries[targetSlot];
      }
      int writtenIdx = -1;
      if (!cache.record(cmd, cmdDig, kind, st, ds, nowS, clockSynced, protCmd, &writtenIdx)) {
        out.cacheFull = true;
        return false;
      }
      finalizeCommandCache(cache);
      return true;
    };

    // 2. Query works even before NTP clock sync.
    const char* protCmd = manifest.active ? manifest.commandId : nullptr;
    if (cmd.type == CommandType::QUERY) {
      DeviceStatus ds = buildDeviceStatus(cmd.commandId, clockSynced, uptimeMs, rawBacklogCount);
      if (!recordWithBackup(CachedReplyKind::DEVICE_STATUS, nullptr, &ds, protCmd)) {
        return out;
      }
      out.accepted = true;
      out.emitDeviceStatus = true;
      out.deviceStatus = ds;
      return out;
    }

    // Helper to build a rejected status without committing fence or session.
    auto makeRejected = [&](const char* reason) {
      out.emitStatus = true;
      out.status = buildStatus(cmd.requestId, cmd.leaseToken, cmd.fence, 1, nullptr,
                               Phase::REJECTED, reason, 0, nullptr, clockSynced, nowS, uptimeMs);
      recordWithBackup(CachedReplyKind::STATUS, &out.status, nullptr, protCmd);
    };

    // 3. Start / Cancel require trusted NTP clock, valid expiry, and matching boot_id.
    if (!clockSynced || nowS < MIN_TRUSTED_EPOCH_S) {
      if (cmd.type == CommandType::START && !hasUnfinalizedMetadata()) makeRejected("clock_untrusted");
      return out;
    }
    if (nowS < cmd.issuedAtS || nowS >= cmd.expiresAtS) {
      if (cmd.type == CommandType::START && !hasUnfinalizedMetadata()) makeRejected("expired");
      return out;
    }
    if (strcmp(cmd.expectedBootId, bootId) != 0) {
      if (cmd.type == CommandType::START && !hasUnfinalizedMetadata()) makeRejected("boot_mismatch");
      return out;
    }

    if (cmd.type == CommandType::CANCEL) {
      if (!manifest.active || strcmp(manifest.requestId, cmd.requestId) != 0 ||
          strcmp(manifest.leaseToken, cmd.leaseToken) != 0 || manifest.fence != cmd.fence) {
        return out;
      }
      if (cache.selectSlot(cmd.commandId, nowS, clockSynced, protCmd) < 0) {
        out.cacheFull = true;
        return out;
      }
      out.accepted = true;
      if (isTerminalPhase(manifest.phase)) {
        // Already complete/terminal: preserve terminal state and re-emit existing status.
        out.emitStatus = true;
        out.status = manifest.lastStatus;
      } else {
        if (manifest.phase == Phase::ACQUIRING || manifest.phase == Phase::WAITING_CONTACT) {
          out.abortCapture = true;
        }
        transitionTo(Phase::CANCELLED, "cancelled_by_operator", manifest.rawCommitted != 0,
                     nowS, clockSynced, uptimeMs);
        out.emitStatus = true;
        out.status = manifest.lastStatus;
      }
      recordWithBackup(CachedReplyKind::STATUS, &out.status, nullptr, protCmd);
      return out;
    }

    // 4. Start command checks (busy takes priority over full-flash so active request stays clear).
    if (storageFault) {
      if (!hasUnfinalizedMetadata()) makeRejected("storage_error");
      return out;
    }
    if (cmd.fence <= fence.lastFence) {
      if (!hasUnfinalizedMetadata()) makeRejected("stale_fence");
      return out;
    }
    if (hasUnfinalizedMetadata() || rawBacklogCount > 0) {
      makeRejected("busy");
      return out;
    }
    if (!flashOK) {
      makeRejected("storage_error");
      return out;
    }
    if (!sensorsOK) {
      makeRejected("sensor_error");
      return out;
    }
    if (cache.selectSlot(cmd.commandId, nowS, clockSynced, protCmd) < 0) {
      out.cacheFull = true;
      out.emitStatus = true;
      out.status = buildStatus(cmd.requestId, cmd.leaseToken, cmd.fence, 1, nullptr,
                               Phase::REJECTED, "busy", 0, nullptr, clockSynced, nowS, uptimeMs);
      return out;
    }

    // Commit fence + manifest + session_id BEFORE returning accepted.
    fence.lastFence = cmd.fence;
    finalizeFence(fence);

    memset(&manifest, 0, sizeof(manifest));
    manifest.active = 1;
    snprintf(manifest.deviceId, sizeof(manifest.deviceId), "%s", deviceId);
    snprintf(manifest.requestId, sizeof(manifest.requestId), "%s", cmd.requestId);
    snprintf(manifest.commandId, sizeof(manifest.commandId), "%s", cmd.commandId);
    snprintf(manifest.commandDigest, sizeof(manifest.commandDigest), "%s", cmdDig);
    snprintf(manifest.leaseToken, sizeof(manifest.leaseToken), "%s", cmd.leaseToken);
    manifest.fence = cmd.fence;
    snprintf(manifest.originBootId, sizeof(manifest.originBootId), "%s", bootId);
    snprintf(manifest.sessionId, sizeof(manifest.sessionId), "%s-%08lx%08lx-%ld",
             deviceId, (unsigned long)randomA, (unsigned long)randomB, (long)cmd.fence);
    manifest.confirmDeadlineS = nowS + CONFIRM_BUDGET_S;
    manifest.searchDeadlineS = 0;

    // Emit accepted (rev 1) and move to waiting_confirmation (rev 2) after button wait.
    transitionTo(Phase::ACCEPTED, "none", false, nowS, clockSynced, uptimeMs);
    out.accepted = true;
    out.emitStatus = true;
    out.status = manifest.lastStatus;
    recordWithBackup(CachedReplyKind::STATUS, &out.status, nullptr, manifest.commandId);
    return out;
  }

  bool enterWaitingConfirmation(int64_t nowS, bool clockSynced, uint32_t uptimeMs, StatusMessage& out) {
    if (!manifest.active || manifest.phase != Phase::ACCEPTED) return false;
    transitionTo(Phase::WAITING_CONFIRMATION, "none", false, nowS, clockSynced, uptimeMs);
    out = manifest.lastStatus;
    return true;
  }

  bool confirmButton(int64_t nowS, bool clockSynced, uint32_t uptimeMs, StatusMessage& out) {
    if (!manifest.active || manifest.phase != Phase::WAITING_CONFIRMATION) return false;
    manifest.searchDeadlineS = nowS + SEARCH_BUDGET_S;
    transitionTo(Phase::WAITING_CONTACT, "none", false, nowS, clockSynced, uptimeMs);
    out = manifest.lastStatus;
    return true;
  }

  bool cancelButton(int64_t nowS, bool clockSynced, uint32_t uptimeMs, StatusMessage& out) {
    if (!manifest.active || !isActivePhase(manifest.phase)) return false;
    transitionTo(Phase::CANCELLED, "cancelled_on_device", manifest.rawCommitted != 0,
                 nowS, clockSynced, uptimeMs);
    out = manifest.lastStatus;
    return true;
  }

  bool startAcquiring(int64_t nowS, bool clockSynced, uint32_t uptimeMs, StatusMessage& out) {
    if (!manifest.active || manifest.phase != Phase::WAITING_CONTACT) return false;
    // Guarantee at least 30s once finger contact is acquired so a ~16s run is not cut off at search budget edge.
    if (manifest.searchDeadlineS < nowS + 30) {
      manifest.searchDeadlineS = nowS + 30;
    }
    transitionTo(Phase::ACQUIRING, "none", false, nowS, clockSynced, uptimeMs);
    out = manifest.lastStatus;
    return true;
  }

  bool failCapture(const char* reason, int64_t nowS, bool clockSynced, uint32_t uptimeMs, StatusMessage& out) {
    if (!manifest.active || !isActivePhase(manifest.phase)) return false;
    transitionTo(Phase::FAILED, reason, manifest.rawCommitted != 0, nowS, clockSynced, uptimeMs);
    out = manifest.lastStatus;
    return true;
  }

  bool commitRawSamples(const Pair* pairs, uint16_t count, uint16_t rate,
                        int64_t nowS, bool clockSynced, uint32_t uptimeMs, StatusMessage& out) {
    if (!manifest.active || (manifest.phase != Phase::ACQUIRING && manifest.phase != Phase::WAITING_CONTACT))
      return false;
    char sha[65];
    if (!HomeCrypto::computeSamplesSha256(pairs, count, rate, sha)) return false;
    manifest.rawCommitted = 1;
    manifest.sampleCount = count;
    snprintf(manifest.samplesSha256, sizeof(manifest.samplesSha256), "%s", sha);
    transitionTo(Phase::UPLOADING, "none", true, nowS, clockSynced, uptimeMs);
    out = manifest.lastStatus;
    return true;
  }

  bool markRawUploaded(int64_t nowS, bool clockSynced, uint32_t uptimeMs, StatusMessage& out) {
    if (!manifest.active || !manifest.rawCommitted) return false;
    manifest.rawUploaded = 1;
    if (manifest.phase != Phase::UPLOADING) {
      finalizeManifest(manifest);
      return false;
    }
    transitionTo(Phase::COMPLETE, "none", true, nowS, clockSynced, uptimeMs);
    out = manifest.lastStatus;
    return true;
  }

  bool checkTimeouts(int64_t nowS, bool clockSynced, uint32_t uptimeMs, StatusMessage& out) {
    if (!manifest.active) return false;
    if (manifest.phase == Phase::WAITING_CONFIRMATION &&
        (!clockSynced || nowS >= manifest.confirmDeadlineS)) {
      return failCapture("confirmation_timeout", nowS, clockSynced, uptimeMs, out);
    }
    if ((manifest.phase == Phase::WAITING_CONTACT || manifest.phase == Phase::ACQUIRING) &&
        (!clockSynced || nowS >= manifest.searchDeadlineS)) {
      return failCapture("contact_timeout", nowS, clockSynced, uptimeMs, out);
    }
    return false;
  }

  bool handleStatusAck(const StatusAck& ack, bool rawStillOnFlash) {
    if (!manifest.active || ack.schemaVersion != PROTOCOL_VERSION || !ack.saved) return false;
    if (strcmp(ack.deviceId, deviceId) != 0 || strcmp(ack.requestId, manifest.requestId) != 0)
      return false;
    if (ack.revision != manifest.lastStatus.revision ||
        strcmp(ack.digest, manifest.lastStatus.digest) != 0)
      return false;
    manifest.lastStatusSaved = 1;
    if (ack.finalized && isTerminalPhase(manifest.phase)) {
      manifest.terminalAcked = 1;
      if (!rawStillOnFlash) {
        clearManifest();
      } else {
        finalizeManifest(manifest);
      }
    } else {
      finalizeManifest(manifest);
    }
    return true;
  }

  bool verifyReadySession(const char* sessionId, const Pair* pairs, uint16_t count, uint16_t rate) {
    if (storageFault) return false;
    if (!sessionId || !sessionId[0] || !pairs || count != SESSION_PAIRS) {
      storageFault = true;
      return false;
    }
    if (manifest.active && strcmp(manifest.sessionId, sessionId) == 0 && manifest.rawCommitted) {
      char sha[65];
      if (!HomeCrypto::computeSamplesSha256(pairs, count, rate, sha) ||
          strcmp(sha, manifest.samplesSha256) != 0) {
        storageFault = true;
        return false;
      }
    }
    return true;
  }

  bool canDeleteRaw(const char* sessionId) const {
    if (storageFault || !sessionId || !sessionId[0]) return false;
    if (manifest.active && strcmp(manifest.sessionId, sessionId) == 0) {
      return isTerminalPhase(manifest.phase) && manifest.terminalAcked != 0;
    }
    // Unowned legacy raw backlog can be deleted after 30 raw ACKs.
    return true;
  }

  void notifyRawDeleted(const char* sessionId) {
    if (manifest.active && sessionId && strcmp(manifest.sessionId, sessionId) == 0 &&
        manifest.terminalAcked) {
      clearManifest();
    }
  }

 private:
  void clearManifest() {
    memset(&manifest, 0, sizeof(manifest));
    manifest.phase = Phase::IDLE;
    finalizeManifest(manifest);
  }

  StatusMessage buildStatus(const char* reqId, const char* token, int32_t reqFence, int32_t rev,
                            const char* sid, Phase st, const char* reason, uint16_t count,
                            const char* sha, bool clockSynced, int64_t nowS, uint32_t uptimeMs) const {
    StatusMessage s{};
    s.schemaVersion = PROTOCOL_VERSION;
    snprintf(s.deviceId, sizeof(s.deviceId), "%s", deviceId);
    snprintf(s.requestId, sizeof(s.requestId), "%s", reqId);
    snprintf(s.leaseToken, sizeof(s.leaseToken), "%s", token);
    s.fence = reqFence;
    snprintf(s.bootId, sizeof(s.bootId), "%s", bootId);
    s.revision = rev;
    if (sid && sid[0]) {
      s.hasSession = true;
      snprintf(s.sessionId, sizeof(s.sessionId), "%s", sid);
    }
    s.state = st;
    snprintf(s.reason, sizeof(s.reason), "%s", reason);
    s.sampleCount = count;
    if (sha && sha[0] && count == SESSION_PAIRS) {
      s.hasSamplesSha = true;
      snprintf(s.samplesSha256, sizeof(s.samplesSha256), "%s", sha);
    }
    s.clockSynced = clockSynced;
    s.reportedAtS = clockSynced ? nowS : 0;
    s.uptimeMs = uptimeMs;
    // Only the digest is needed here. Do not nest a second full JSON buffer
    // through finalizeAndSerializeStatus on the physical-button task stack.
    char body[MAX_STATUS_BYTES];
    if (serializeStatusBodyNoDigest(s, body, sizeof(body))) HomeCrypto::sha256Hex(body, s.digest);
    return s;
  }

  void transitionTo(Phase next, const char* reason, bool includeRaw,
                    int64_t nowS, bool clockSynced, uint32_t uptimeMs) {
    manifest.phase = next;
    manifest.revision += 1;
    manifest.lastStatusSaved = 0;
    snprintf(manifest.reason, sizeof(manifest.reason), "%s", reason);
    uint16_t count = includeRaw ? manifest.sampleCount : 0;
    const char* sha = includeRaw ? manifest.samplesSha256 : nullptr;
    manifest.lastStatus = buildStatus(manifest.requestId, manifest.leaseToken, manifest.fence,
                                      manifest.revision, manifest.sessionId, next, reason,
                                      count, sha, clockSynced, nowS, uptimeMs);
    finalizeManifest(manifest);
  }
};

}  // namespace HomeMeasure

// Pure C++17 LED and buzzer state indicator policy for HOME_ASSESSMENT.
// Kept pure so host tests verify every operating, waiting, upload, and fault cue.
namespace HomeIndicator {

enum class CueKind : uint8_t {
  NONE = 0,
  REQUEST_ARRIVED = 1,
  CONFIRMED = 2,
  CAPTURE_DONE = 3,
  FINALIZED = 4,
  ERROR_OR_CANCEL = 5
};

constexpr uint32_t CUE_CLOCK_MASK = (1u << 28) - 1u;
constexpr uint32_t CUE_DURATION_MS = 450u;

inline uint32_t cueWord(uint32_t nowMs, CueKind kind) {
  if (kind == CueKind::NONE) return 0;
  return (uint32_t(kind) << 28) | (nowMs & CUE_CLOCK_MASK);
}

inline CueKind cueKindOf(uint32_t word) {
  return CueKind((word >> 28) & 0x0Fu);
}

inline uint32_t cueElapsed(uint32_t nowMs, uint32_t word) {
  return (nowMs - word) & CUE_CLOCK_MASK;
}

inline bool buzzerForCue(CueKind kind, uint32_t elapsedMs) {
  switch (kind) {
    case CueKind::REQUEST_ARRIVED:
      return elapsedMs < 120u || (elapsedMs >= 220u && elapsedMs < 340u);
    case CueKind::CONFIRMED:
      return elapsedMs < 100u;
    case CueKind::CAPTURE_DONE:
      return elapsedMs < 100u || (elapsedMs >= 180u && elapsedMs < 360u);
    case CueKind::FINALIZED:
      return elapsedMs < 220u;
    case CueKind::ERROR_OR_CANCEL:
      return elapsedMs < 80u || (elapsedMs >= 160u && elapsedMs < 240u) ||
             (elapsedMs >= 320u && elapsedMs < 400u);
    default:
      return false;
  }
}

struct LedState {
  bool red;
  bool green;
  bool blue;
  const char* pattern;
};

inline LedState evaluateLed(HomeMeasure::Phase phase, bool storageFault, bool terminalAcked,
                            bool sendingRaw, bool capturingActive, bool sensorsOK,
                            bool netOnline, bool doneLatchActive, uint32_t nowMs) {
  if (storageFault ||
      ((phase == HomeMeasure::Phase::FAILED || phase == HomeMeasure::Phase::REJECTED) && !terminalAcked)) {
    return {(nowMs % 500u) < 250u, false, false, "fault_fast_red"};
  }
  if (phase == HomeMeasure::Phase::CANCELLED && !terminalAcked) {
    return {(nowMs % 1000u) < 200u, false, false, "cancelled_slow_red"};
  }
  if (sendingRaw || phase == HomeMeasure::Phase::UPLOADING) {
    return {false, (nowMs % 500u) < 200u, false, "uploading_fast_green"};
  }
  if (phase == HomeMeasure::Phase::COMPLETE && !terminalAcked) {
    return {false, (nowMs % 1000u) < 200u, false, "reconciling_slow_green"};
  }
  if (doneLatchActive) {
    return {false, true, false, "finalized_solid_green"};
  }
  if (phase == HomeMeasure::Phase::ACQUIRING && capturingActive) {
    return {false, false, true, "acquiring_solid_blue"};
  }
  if (phase == HomeMeasure::Phase::WAITING_CONTACT || phase == HomeMeasure::Phase::ACQUIRING) {
    return {false, false, (nowMs % 800u) < 400u, "waiting_contact_blink_blue"};
  }
  if (phase == HomeMeasure::Phase::ACCEPTED || phase == HomeMeasure::Phase::WAITING_CONFIRMATION) {
    uint32_t m = nowMs % 1400u;
    bool on = (m < 150u) || (m >= 300u && m < 450u);
    return {false, false, on, "waiting_confirm_double_blue"};
  }
  // Idle states: distinguish sensor fault vs online ready vs network connecting.
  if (!sensorsOK) {
    return {(nowMs % 3000u) < 120u, false, false, "idle_sensor_warn_red"};
  }
  if (netOnline) {
    return {false, (nowMs % 3000u) < 120u, false, "idle_online_ready_green"};
  }
  return {false, false, (nowMs % 3000u) < 120u, "idle_net_connecting_blue"};
}

}  // namespace HomeIndicator
