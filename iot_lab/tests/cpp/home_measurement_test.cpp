#include <cassert>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>
#include <map>

#include "BuildMode.h"
#include "HomeMeasurement.h"
#include "HomeCacheStorage.h"
#include "HomeCacheFile.h"

static_assert(FIRMWARE_MODE == FIRMWARE_MODE_WEARABLE_EMERGENCY, "default mode preserved");
static_assert(sizeof(RawSession) == 12632, "RawSession binary size unchanged");
static_assert(SESSION_MAGIC == 0x534C4142u, "SESSION_MAGIC unchanged");
static_assert(SESSION_VERSION == 1, "SESSION_VERSION unchanged");
static_assert(SESSION_PAIRS == 1500, "SESSION_PAIRS unchanged");

namespace {

constexpr const char* DEV = "TEST-HOME-01";
constexpr const char* BOOT1 = "boot_44444444444444448444444444444444";
constexpr const char* BOOT2 = "boot_99999999999949998999999999999999";
constexpr const char* TOKEN = "33333333333343338333333333333333";
constexpr int64_t BASE_S = 1795996800LL;

std::vector<Pair> makeSamplePairs() {
  std::vector<Pair> pairs(SESSION_PAIRS);
  for (uint16_t i = 0; i < SESSION_PAIRS; ++i) {
    pairs[i].red = 70000u + uint32_t(i % 17);
    pairs[i].ir = 80000u + uint32_t(i % 23);
  }
  return pairs;
}

std::string makeStartJson(const char* cmdId, const char* reqId, int32_t fence,
                          const char* bootId = BOOT1, int64_t issued = BASE_S,
                          int64_t expires = BASE_S + 30) {
  char buf[512];
  std::snprintf(
      buf, sizeof(buf),
      "{\"schema_version\":1,\"type\":\"start\",\"device_id\":\"%s\","
      "\"command_id\":\"%s\",\"request_id\":\"%s\",\"lease_token\":\"%s\","
      "\"fence\":%ld,\"expected_boot_id\":\"%s\",\"issued_at_s\":%lld,\"expires_at_s\":%lld}",
      DEV, cmdId, reqId, TOKEN, (long)fence, bootId, (long long)issued, (long long)expires);
  return std::string(buf);
}

std::string makeCancelJson(const char* cmdId, const char* reqId, int32_t fence,
                           const char* bootId = BOOT1, const char* token = TOKEN,
                           int64_t issued = BASE_S, int64_t expires = BASE_S + 30) {
  char buf[512];
  std::snprintf(
      buf, sizeof(buf),
      "{\"schema_version\":1,\"type\":\"cancel\",\"device_id\":\"%s\","
      "\"command_id\":\"%s\",\"request_id\":\"%s\",\"lease_token\":\"%s\","
      "\"fence\":%ld,\"expected_boot_id\":\"%s\",\"issued_at_s\":%lld,\"expires_at_s\":%lld}",
      DEV, cmdId, reqId, token, (long)fence, bootId, (long long)issued, (long long)expires);
  return std::string(buf);
}

std::string makeQueryJson(const char* cmdId, int64_t issued = BASE_S, int64_t expires = BASE_S + 30) {
  char buf[512];
  std::snprintf(
      buf, sizeof(buf),
      "{\"schema_version\":1,\"type\":\"query\",\"device_id\":\"%s\","
      "\"command_id\":\"%s\",\"request_id\":null,\"lease_token\":null,"
      "\"fence\":null,\"expected_boot_id\":null,\"issued_at_s\":%lld,\"expires_at_s\":%lld}",
      DEV, cmdId, (long long)issued, (long long)expires);
  return std::string(buf);
}

std::string makeAckJson(const char* reqId, int32_t rev, const char* digest, bool finalized) {
  char buf[512];
  std::snprintf(
      buf, sizeof(buf),
      "{\"schema_version\":1,\"type\":\"measurement_status_ack\",\"device_id\":\"%s\","
      "\"request_id\":\"%s\",\"revision\":%ld,\"digest\":\"%s\",\"saved\":true,\"finalized\":%s}",
      DEV, reqId, (long)rev, digest, finalized ? "true" : "false");
  return std::string(buf);
}

void testSha256() {
  char out[65];
  HomeCrypto::sha256Hex("", out);
  assert(std::strcmp(out, "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855") == 0);
  HomeCrypto::sha256Hex("abc", out);
  assert(std::strcmp(out, "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad") == 0);

  auto pairs = makeSamplePairs();
  assert(HomeCrypto::computeSamplesSha256(pairs.data(), SESSION_PAIRS, SAMPLE_HZ, out));
  assert(std::strlen(out) == 64);

  // Invalid inputs must fail cleanly.
  assert(!HomeCrypto::computeSamplesSha256(pairs.data(), SESSION_PAIRS - 1, SAMPLE_HZ, out));
  assert(!HomeCrypto::computeSamplesSha256(pairs.data(), SESSION_PAIRS, 50, out));
  pairs[0].ir = 262144u;
  assert(!HomeCrypto::computeSamplesSha256(pairs.data(), SESSION_PAIRS, SAMPLE_HZ, out));
}

void testJsonParsers() {
  HomeMeasure::Command cmd{};
  auto start = makeStartJson("cmd_11111111111141118111111111111111",
                             "req_22222222222242228222222222222222", 1);
  assert(HomeMeasure::JsonWire::parseCommand(start.c_str(), start.size(), DEV, cmd));
  assert(cmd.type == HomeMeasure::CommandType::START);
  assert(cmd.fence == 1);
  assert(cmd.hasIdentity);

  auto query = makeQueryJson("cmd_55555555555545558555555555555555");
  assert(HomeMeasure::JsonWire::parseCommand(query.c_str(), query.size(), DEV, cmd));
  assert(cmd.type == HomeMeasure::CommandType::QUERY);
  assert(!cmd.hasIdentity);

  // Wrong device
  assert(!HomeMeasure::JsonWire::parseCommand(start.c_str(), start.size(), "OTHER-DEV", cmd));

  // Extra field (no patient data on wire)
  std::string patientField =
      "{\"schema_version\":1,\"type\":\"query\",\"device_id\":\"TEST-HOME-01\","
      "\"command_id\":\"cmd_55555555555545558555555555555555\",\"request_id\":null,"
      "\"lease_token\":null,\"fence\":null,\"expected_boot_id\":null,"
      "\"issued_at_s\":1795996800,\"expires_at_s\":1795996830,\"patient_name\":\"DEMO\"}";
  assert(!HomeMeasure::JsonWire::parseCommand(patientField.c_str(), patientField.size(), DEV, cmd));

  // Duplicate key
  std::string dupKey =
      "{\"schema_version\":1,\"schema_version\":1,\"type\":\"query\",\"device_id\":\"TEST-HOME-01\","
      "\"command_id\":\"cmd_55555555555545558555555555555555\",\"request_id\":null,"
      "\"lease_token\":null,\"fence\":null,\"expected_boot_id\":null,"
      "\"issued_at_s\":1795996800,\"expires_at_s\":1795996830}";
  assert(!HomeMeasure::JsonWire::parseCommand(dupKey.c_str(), dupKey.size(), DEV, cmd));

  // Boolean as fence
  std::string boolFence =
      "{\"schema_version\":1,\"type\":\"start\",\"device_id\":\"TEST-HOME-01\","
      "\"command_id\":\"cmd_11111111111141118111111111111111\","
      "\"request_id\":\"req_22222222222242228222222222222222\","
      "\"lease_token\":\"33333333333343338333333333333333\","
      "\"fence\":true,\"expected_boot_id\":\"boot_44444444444444448444444444444444\","
      "\"issued_at_s\":1795996800,\"expires_at_s\":1795996830}";
  assert(!HomeMeasure::JsonWire::parseCommand(boolFence.c_str(), boolFence.size(), DEV, cmd));

  // Partial null identity in query
  std::string partialNull =
      "{\"schema_version\":1,\"type\":\"query\",\"device_id\":\"TEST-HOME-01\","
      "\"command_id\":\"cmd_55555555555545558555555555555555\","
      "\"request_id\":\"req_22222222222242228222222222222222\","
      "\"lease_token\":null,\"fence\":null,\"expected_boot_id\":null,"
      "\"issued_at_s\":1795996800,\"expires_at_s\":1795996830}";
  assert(!HomeMeasure::JsonWire::parseCommand(partialNull.c_str(), partialNull.size(), DEV, cmd));

  // TTL > 30s or <= 0s
  auto tooLong = makeStartJson("cmd_11111111111141118111111111111111",
                               "req_22222222222242228222222222222222", 1, BOOT1, BASE_S, BASE_S + 31);
  assert(!HomeMeasure::JsonWire::parseCommand(tooLong.c_str(), tooLong.size(), DEV, cmd));

  // Trailing garbage
  std::string trailing = start + " extra";
  assert(!HomeMeasure::JsonWire::parseCommand(trailing.c_str(), trailing.size(), DEV, cmd));

  // Status ACK checks
  HomeMeasure::StatusAck ack{};
  std::string digest(64, 'a');
  auto goodAck = makeAckJson("req_22222222222242228222222222222222", 1, digest.c_str(), false);
  assert(HomeMeasure::JsonWire::parseStatusAck(goodAck.c_str(), goodAck.size(), DEV, ack));
  assert(ack.saved && !ack.finalized);

  std::string unsavedAck =
      "{\"schema_version\":1,\"type\":\"measurement_status_ack\",\"device_id\":\"TEST-HOME-01\","
      "\"request_id\":\"req_22222222222242228222222222222222\",\"revision\":1,"
      "\"digest\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\","
      "\"saved\":false,\"finalized\":false}";
  assert(!HomeMeasure::JsonWire::parseStatusAck(unsavedAck.c_str(), unsavedAck.size(), DEV, ack));
}

void testControllerLifecycleAndSafety() {
  HomeMeasure::Controller ctrl;
  ctrl.initFresh(DEV, BOOT1);
  auto pairs = makeSamplePairs();
  HomeMeasure::Command cmd{};

  // 1. Query allowed before NTP clock sync
  auto qPreNtp = makeQueryJson("cmd_00000000000000000000000000000001");
  assert(HomeMeasure::JsonWire::parseCommand(qPreNtp.c_str(), qPreNtp.size(), DEV, cmd));
  auto rQ = ctrl.handleCommand(cmd, 0, false, 1000, true, true, 0);
  assert(rQ.accepted && rQ.emitDeviceStatus && !rQ.emitStatus);
  assert(std::strcmp(rQ.deviceStatus.phase, "idle") == 0);
  assert(!rQ.deviceStatus.clockSynced);

  // 2. Start rejected before NTP clock sync without advancing fence
  auto sEarly = makeStartJson("cmd_00000000000000000000000000000002",
                              "req_00000000000000000000000000000002", 1);
  assert(HomeMeasure::JsonWire::parseCommand(sEarly.c_str(), sEarly.size(), DEV, cmd));
  auto rUntrusted = ctrl.handleCommand(cmd, 0, false, 1100, true, true, 0);
  assert(!rUntrusted.accepted && rUntrusted.emitStatus);
  assert(rUntrusted.status.state == HomeMeasure::Phase::REJECTED);
  assert(std::strcmp(rUntrusted.status.reason, "clock_untrusted") == 0);
  assert(ctrl.fence.lastFence == 0);

  // Exact replay after expiry still returns cached response (and conflict if content differs).
  auto rReplay = ctrl.handleCommand(cmd, BASE_S + 999, true, 1200, true, true, 0);
  assert(rReplay.duplicate && rReplay.emitStatus);
  assert(std::strcmp(rReplay.status.reason, "clock_untrusted") == 0);

  auto sConflict = makeStartJson("cmd_00000000000000000000000000000002",
                                 "req_00000000000000000000000000000002", 99);
  assert(HomeMeasure::JsonWire::parseCommand(sConflict.c_str(), sConflict.size(), DEV, cmd));
  auto rConf = ctrl.handleCommand(cmd, BASE_S + 1, true, 1250, true, true, 0);
  assert(rConf.conflict && !rConf.emitStatus);

  // 3. Expired, boot mismatch, sensor error, backlog busy
  auto sExp = makeStartJson("cmd_00000000000000000000000000000003",
                            "req_00000000000000000000000000000003", 1);
  assert(HomeMeasure::JsonWire::parseCommand(sExp.c_str(), sExp.size(), DEV, cmd));
  auto rExp = ctrl.handleCommand(cmd, BASE_S + 30, true, 1300, true, true, 0);
  assert(!rExp.accepted && std::strcmp(rExp.status.reason, "expired") == 0);

  auto sBoot = makeStartJson("cmd_00000000000000000000000000000004",
                             "req_00000000000000000000000000000004", 1, BOOT2);
  assert(HomeMeasure::JsonWire::parseCommand(sBoot.c_str(), sBoot.size(), DEV, cmd));
  auto rBoot = ctrl.handleCommand(cmd, BASE_S + 1, true, 1350, true, true, 0);
  assert(!rBoot.accepted && std::strcmp(rBoot.status.reason, "boot_mismatch") == 0);

  auto sSensor = makeStartJson("cmd_00000000000000000000000000000005",
                               "req_00000000000000000000000000000005", 1);
  assert(HomeMeasure::JsonWire::parseCommand(sSensor.c_str(), sSensor.size(), DEV, cmd));
  auto rSens = ctrl.handleCommand(cmd, BASE_S + 1, true, 1400, false, true, 0);
  assert(!rSens.accepted && std::strcmp(rSens.status.reason, "sensor_error") == 0);

  auto sBusyRaw = makeStartJson("cmd_00000000000000000000000000000006",
                                "req_00000000000000000000000000000006", 1);
  assert(HomeMeasure::JsonWire::parseCommand(sBusyRaw.c_str(), sBusyRaw.size(), DEV, cmd));
  auto rBacklog = ctrl.handleCommand(cmd, BASE_S + 1, true, 1450, true, true, 1);
  assert(!rBacklog.accepted && std::strcmp(rBacklog.status.reason, "busy") == 0);
  assert(ctrl.fence.lastFence == 0);

  // 4. Valid start -> accepted -> waiting_confirmation -> confirm -> acquiring -> uploading -> complete
  const char* reqA = "req_22222222222242228222222222222222";
  auto sOk = makeStartJson("cmd_11111111111141118111111111111111", reqA, 5);
  assert(HomeMeasure::JsonWire::parseCommand(sOk.c_str(), sOk.size(), DEV, cmd));
  auto rStart = ctrl.handleCommand(cmd, BASE_S + 1, true, 1500, true, true, 0, 0x11223344u, 0x55667788u);
  assert(rStart.accepted && rStart.emitStatus);
  assert(rStart.status.state == HomeMeasure::Phase::ACCEPTED);
  assert(rStart.status.revision == 1);
  assert(ctrl.fence.lastFence == 5);
  std::string sid = rStart.status.sessionId;
  assert(!sid.empty());

  HomeMeasure::StatusMessage msg{};
  assert(ctrl.enterWaitingConfirmation(BASE_S + 1, true, 1510, msg));
  assert(msg.state == HomeMeasure::Phase::WAITING_CONFIRMATION && msg.revision == 2);

  // Competing start while active rejected as busy without overriding manifest/fence
  auto sComp = makeStartJson("cmd_00000000000000000000000000000007",
                             "req_99999999999949998999999999999999", 6);
  assert(HomeMeasure::JsonWire::parseCommand(sComp.c_str(), sComp.size(), DEV, cmd));
  auto rComp = ctrl.handleCommand(cmd, BASE_S + 2, true, 1600, true, true, 0);
  assert(!rComp.accepted && std::strcmp(rComp.status.reason, "busy") == 0);
  assert(ctrl.fence.lastFence == 5);
  assert(std::strcmp(ctrl.manifest.requestId, reqA) == 0);

  // Cancel with wrong fence or token does NOT touch active request
  auto cWrongFence = makeCancelJson("cmd_00000000000000000000000000000008", reqA, 4);
  assert(HomeMeasure::JsonWire::parseCommand(cWrongFence.c_str(), cWrongFence.size(), DEV, cmd));
  auto rWrongC = ctrl.handleCommand(cmd, BASE_S + 2, true, 1650, true, true, 0);
  assert(!rWrongC.accepted && !rWrongC.emitStatus);
  assert(ctrl.manifest.phase == HomeMeasure::Phase::WAITING_CONFIRMATION);

  // Confirm button -> acquiring -> raw committed -> uploaded
  assert(ctrl.confirmButton(BASE_S + 3, true, 2000, msg));
  assert(msg.state == HomeMeasure::Phase::WAITING_CONTACT && msg.revision == 3);
  assert(ctrl.startAcquiring(BASE_S + 4, true, 3000, msg));
  assert(msg.state == HomeMeasure::Phase::ACQUIRING && msg.revision == 4);
  assert(ctrl.commitRawSamples(pairs.data(), SESSION_PAIRS, SAMPLE_HZ, BASE_S + 20, true, 19000, msg));
  assert(msg.state == HomeMeasure::Phase::UPLOADING && msg.revision == 5);
  assert(msg.sampleCount == SESSION_PAIRS && msg.hasSamplesSha);
  assert(ctrl.markRawUploaded(BASE_S + 25, true, 24000, msg));
  assert(msg.state == HomeMeasure::Phase::COMPLETE && msg.revision == 6);
  assert(std::strcmp(msg.sessionId, sid.c_str()) == 0);

  // Cancel AFTER complete keeps terminal complete without rewriting cancelled
  auto cAfterDone = makeCancelJson("cmd_00000000000000000000000000000009", reqA, 5);
  assert(HomeMeasure::JsonWire::parseCommand(cAfterDone.c_str(), cAfterDone.size(), DEV, cmd));
  auto rAfterDone = ctrl.handleCommand(cmd, BASE_S + 26, true, 25000, true, true, 0);
  assert(rAfterDone.accepted && rAfterDone.status.state == HomeMeasure::Phase::COMPLETE);
  assert(rAfterDone.status.revision == 6);

  // Saved-only ACK (finalized=false) MUST NOT allow deleting raw
  HomeMeasure::StatusAck ack{};
  auto savedAck = makeAckJson(reqA, msg.revision, msg.digest, false);
  assert(HomeMeasure::JsonWire::parseStatusAck(savedAck.c_str(), savedAck.size(), DEV, ack));
  assert(ctrl.handleStatusAck(ack, true));
  assert(ctrl.manifest.lastStatusSaved && !ctrl.manifest.terminalAcked);
  assert(!ctrl.canDeleteRaw(sid.c_str()));
  assert(ctrl.canDeleteRaw("esp32-01-legacy-99"));  // unowned legacy backlog stays deletable

  // Finalized ACK enables raw deletion and clears manifest cleanly
  auto finalAck = makeAckJson(reqA, msg.revision, msg.digest, true);
  assert(HomeMeasure::JsonWire::parseStatusAck(finalAck.c_str(), finalAck.size(), DEV, ack));
  assert(ctrl.handleStatusAck(ack, true));
  assert(ctrl.manifest.terminalAcked);
  assert(ctrl.canDeleteRaw(sid.c_str()));
  ctrl.notifyRawDeleted(sid.c_str());
  assert(!ctrl.manifest.active && ctrl.manifest.phase == HomeMeasure::Phase::IDLE);

  // Stale fence rejected after completion
  auto sStale = makeStartJson("cmd_0000000000000000000000000000000a",
                              "req_0000000000000000000000000000000a", 5);
  assert(HomeMeasure::JsonWire::parseCommand(sStale.c_str(), sStale.size(), DEV, cmd));
  auto rStale = ctrl.handleCommand(cmd, BASE_S + 27, true, 26000, true, true, 0);
  assert(!rStale.accepted && std::strcmp(rStale.status.reason, "stale_fence") == 0);
}

void testTimeoutsAndRecoveryAndCorruption() {
  auto pairs = makeSamplePairs();
  HomeMeasure::Controller ctrl;
  ctrl.initFresh(DEV, BOOT1);
  HomeMeasure::Command cmd{};
  HomeMeasure::StatusMessage msg{};

  // Confirmation timeout
  auto s1 = makeStartJson("cmd_00000000000000000000000000000010",
                          "req_00000000000000000000000000000010", 1);
  assert(HomeMeasure::JsonWire::parseCommand(s1.c_str(), s1.size(), DEV, cmd));
  auto r1 = ctrl.handleCommand(cmd, BASE_S + 1, true, 1000, true, true, 0);
  assert(r1.accepted && ctrl.enterWaitingConfirmation(BASE_S + 1, true, 1010, msg));
  assert(ctrl.checkTimeouts(BASE_S + 1 + HomeMeasure::CONFIRM_BUDGET_S, true, 121010, msg));
  assert(msg.state == HomeMeasure::Phase::FAILED);
  assert(std::strcmp(msg.reason, "confirmation_timeout") == 0);

  // Clear via finalized ack
  HomeMeasure::StatusAck ack{};
  auto ack1 = makeAckJson("req_00000000000000000000000000000010", msg.revision, msg.digest, true);
  assert(HomeMeasure::JsonWire::parseStatusAck(ack1.c_str(), ack1.size(), DEV, ack));
  assert(ctrl.handleStatusAck(ack, false));
  assert(!ctrl.manifest.active);

  // Boot recovery without committed raw -> failed/interrupted keeping session_id
  auto s2 = makeStartJson("cmd_00000000000000000000000000000011",
                          "req_00000000000000000000000000000011", 2);
  assert(HomeMeasure::JsonWire::parseCommand(s2.c_str(), s2.size(), DEV, cmd));
  auto r2 = ctrl.handleCommand(cmd, BASE_S + 5, true, 2000, true, true, 0, 11, 22);
  assert(r2.accepted && ctrl.enterWaitingConfirmation(BASE_S + 5, true, 2010, msg));
  assert(ctrl.confirmButton(BASE_S + 6, true, 2100, msg));
  std::string origSid = ctrl.manifest.sessionId;

  // Case A: rebooted mid-capture without .ready on flash
  HomeMeasure::Controller rebootedA = ctrl;
  std::snprintf(rebootedA.bootId, sizeof(rebootedA.bootId), "%s", BOOT2);
  assert(rebootedA.recoverAfterBoot(nullptr, 0, 0, BASE_S + 50, true, 500));
  assert(rebootedA.manifest.phase == HomeMeasure::Phase::FAILED);
  assert(std::strcmp(rebootedA.manifest.reason, "interrupted") == 0);
  assert(std::strcmp(rebootedA.manifest.sessionId, origSid.c_str()) == 0);

  // Case B: crash after .ready saved on LittleFS before commitRawSamples updated manifest
  HomeMeasure::Controller rebootedB = ctrl;
  std::snprintf(rebootedB.bootId, sizeof(rebootedB.bootId), "%s", BOOT2);
  assert(rebootedB.recoverAfterBoot(pairs.data(), SESSION_PAIRS, SAMPLE_HZ, BASE_S + 50, true, 500));
  assert(rebootedB.manifest.phase == HomeMeasure::Phase::UPLOADING);
  assert(rebootedB.manifest.rawCommitted == 1 && rebootedB.manifest.sampleCount == SESSION_PAIRS);
  assert(std::strcmp(rebootedB.manifest.sessionId, origSid.c_str()) == 0);

  // CRC corruption detection (never silently resets fence=0)
  auto badFence = ctrl.fence;
  badFence.lastFence ^= 1;
  assert(!HomeMeasure::validateFence(badFence));
  auto badMf = ctrl.manifest;
  badMf.revision ^= 1;
  assert(!HomeMeasure::validateManifest(badMf));
  auto badCache = ctrl.cache;
  badCache.entries[0].expiresAtS ^= 1;
  assert(!HomeMeasure::validateCommandCache(badCache));
}

void testFw02ErrorPathsAndDuplicates() {
  auto pairs = makeSamplePairs();
  HomeMeasure::Controller ctrl;
  ctrl.initFresh(DEV, BOOT1);
  HomeMeasure::Command cmd{};
  HomeMeasure::StatusMessage msg{};
  HomeMeasure::StatusAck ack{};

  // 1. Pre-start flash full rejected cleanly without advancing fence
  auto sFlash = makeStartJson("cmd_00000000000000000000000000000020",
                              "req_00000000000000000000000000000020", 1);
  assert(HomeMeasure::JsonWire::parseCommand(sFlash.c_str(), sFlash.size(), DEV, cmd));
  auto rFlash = ctrl.handleCommand(cmd, BASE_S + 1, true, 1000, true, false, 0);
  assert(!rFlash.accepted && std::strcmp(rFlash.status.reason, "storage_error") == 0);
  assert(ctrl.fence.lastFence == 0);

  // 2. Active command_id protected in CommandCache across >16 queries + expiry
  const char* activeCmdId = "cmd_00000000000000000000000000000021";
  const char* activeReqId = "req_00000000000000000000000000000021";
  auto sRun = makeStartJson(activeCmdId, activeReqId, 1, BOOT1, BASE_S, BASE_S + 30);
  assert(HomeMeasure::JsonWire::parseCommand(sRun.c_str(), sRun.size(), DEV, cmd));
  auto rRun = ctrl.handleCommand(cmd, BASE_S + 2, true, 1100, true, true, 0, 101, 202);
  assert(rRun.accepted && ctrl.enterWaitingConfirmation(BASE_S + 2, true, 1110, msg));
  std::string sid1 = ctrl.manifest.sessionId;

  // Pump 20 distinct queries well past expiry
  for (int i = 0; i < 20; ++i) {
    char qCmd[37];
    std::snprintf(qCmd, sizeof(qCmd), "cmd_700000000000000000000000000000%02x", i);
    auto qj = makeQueryJson(qCmd, BASE_S + 40, BASE_S + 70);
    assert(HomeMeasure::JsonWire::parseCommand(qj.c_str(), qj.size(), DEV, cmd));
    auto rQ = ctrl.handleCommand(cmd, BASE_S + 41, true, uint32_t(2000 + i), true, true, 0);
    assert(rQ.accepted && rQ.emitDeviceStatus);
    assert(std::strcmp(rQ.deviceStatus.phase, "busy") == 0);
  }
  // Replay active start after 20 queries + expiry STILL returns duplicate without creating session 2
  assert(HomeMeasure::JsonWire::parseCommand(sRun.c_str(), sRun.size(), DEV, cmd));
  auto rDup = ctrl.handleCommand(cmd, BASE_S + 50, true, 3000, true, true, 0);
  assert(rDup.duplicate && rDup.accepted && rDup.status.state == HomeMeasure::Phase::ACCEPTED);
  assert(std::strcmp(ctrl.manifest.sessionId, sid1.c_str()) == 0);

  // 3. Contact timeout when user confirms but never places finger
  assert(ctrl.confirmButton(BASE_S + 10, true, 4000, msg));
  assert(msg.state == HomeMeasure::Phase::WAITING_CONTACT);
  assert(!ctrl.confirmButton(BASE_S + 11, true, 4100, msg));  // second confirm click ignored
  assert(ctrl.checkTimeouts(BASE_S + 10 + HomeMeasure::SEARCH_BUDGET_S, true, 64000, msg));
  assert(msg.state == HomeMeasure::Phase::FAILED);
  assert(std::strcmp(msg.reason, "contact_timeout") == 0);
  assert(std::strcmp(msg.sessionId, sid1.c_str()) == 0);
  auto ackCt = makeAckJson(activeReqId, msg.revision, msg.digest, true);
  assert(HomeMeasure::JsonWire::parseStatusAck(ackCt.c_str(), ackCt.size(), DEV, ack));
  assert(ctrl.handleStatusAck(ack, false) && !ctrl.manifest.active);

  // 4. Re-measure requires NEW request with higher fence; sensor dies mid-capture
  const char* req2 = "req_00000000000000000000000000000022";
  auto s2 = makeStartJson("cmd_00000000000000000000000000000022", req2, 2, BOOT1, BASE_S + 75, BASE_S + 105);
  assert(HomeMeasure::JsonWire::parseCommand(s2.c_str(), s2.size(), DEV, cmd));
  auto r2 = ctrl.handleCommand(cmd, BASE_S + 76, true, 65000, true, true, 0, 303, 404);
  assert(r2.accepted && ctrl.enterWaitingConfirmation(BASE_S + 76, true, 65010, msg));
  std::string sid2 = ctrl.manifest.sessionId;
  assert(sid2 != sid1);
  assert(ctrl.confirmButton(BASE_S + 77, true, 66000, msg));
  assert(ctrl.startAcquiring(BASE_S + 79, true, 68000, msg));
  // Simulate MAX30102/MLX90614 failure mid-capture
  assert(ctrl.failCapture("sensor_error", BASE_S + 83, true, 72000, msg));
  assert(msg.state == HomeMeasure::Phase::FAILED && std::strcmp(msg.reason, "sensor_error") == 0);
  assert(std::strcmp(msg.sessionId, sid2.c_str()) == 0);
  auto ackSens = makeAckJson(req2, msg.revision, msg.digest, true);
  assert(HomeMeasure::JsonWire::parseStatusAck(ackSens.c_str(), ackSens.size(), DEV, ack));
  assert(ctrl.handleStatusAck(ack, false) && !ctrl.manifest.active);

  // 5. Finger removed near search edge -> startAcquiring gives 30s runway, completes or times out cleanly
  const char* req3 = "req_00000000000000000000000000000023";
  auto s3 = makeStartJson("cmd_00000000000000000000000000000023", req3, 3, BOOT1, BASE_S + 90, BASE_S + 120);
  assert(HomeMeasure::JsonWire::parseCommand(s3.c_str(), s3.size(), DEV, cmd));
  auto r3 = ctrl.handleCommand(cmd, BASE_S + 91, true, 75000, true, true, 0, 505, 606);
  assert(r3.accepted && ctrl.enterWaitingConfirmation(BASE_S + 91, true, 75010, msg));
  assert(ctrl.confirmButton(BASE_S + 92, true, 76000, msg));
  // Place finger at t = confirm + 50s -> startAcquiring extends searchDeadlineS to +30s
  assert(ctrl.startAcquiring(BASE_S + 142, true, 126000, msg));
  // At +16s into acquiring (t = +66s past confirm), NOT yet timed out because 30s runway granted
  assert(!ctrl.checkTimeouts(BASE_S + 158, true, 142000, msg));
  // If finger permanently removed past 30s runway, clean contact_timeout occurs
  assert(ctrl.checkTimeouts(BASE_S + 172, true, 156000, msg));
  assert(msg.state == HomeMeasure::Phase::FAILED && std::strcmp(msg.reason, "contact_timeout") == 0);
  auto ackF3 = makeAckJson(req3, msg.revision, msg.digest, true);
  assert(HomeMeasure::JsonWire::parseStatusAck(ackF3.c_str(), ackF3.size(), DEV, ack));
  assert(ctrl.handleStatusAck(ack, false) && !ctrl.manifest.active);

  // 6. Button cancel during UPLOADING keeps committed raw until finalized=true, never reverts to COMPLETE
  const char* req4 = "req_00000000000000000000000000000024";
  auto s4 = makeStartJson("cmd_00000000000000000000000000000024", req4, 4, BOOT1, BASE_S + 180, BASE_S + 210);
  assert(HomeMeasure::JsonWire::parseCommand(s4.c_str(), s4.size(), DEV, cmd));
  auto r4 = ctrl.handleCommand(cmd, BASE_S + 181, true, 160000, true, true, 0, 707, 808);
  assert(r4.accepted && ctrl.enterWaitingConfirmation(BASE_S + 181, true, 160010, msg));
  std::string sid4 = ctrl.manifest.sessionId;
  assert(ctrl.confirmButton(BASE_S + 182, true, 161000, msg));
  assert(ctrl.startAcquiring(BASE_S + 183, true, 162000, msg));
  assert(ctrl.commitRawSamples(pairs.data(), SESSION_PAIRS, SAMPLE_HZ, BASE_S + 199, true, 178000, msg));
  assert(ctrl.cancelButton(BASE_S + 200, true, 179000, msg));
  assert(msg.state == HomeMeasure::Phase::CANCELLED);
  assert(std::strcmp(msg.reason, "cancelled_on_device") == 0);
  assert(msg.sampleCount == SESSION_PAIRS && msg.hasSamplesSha);
  assert(!ctrl.canDeleteRaw(sid4.c_str()));
  // If upload completes in background while cancelled, keep CANCELLED cleanly (no revert to COMPLETE)
  assert(!ctrl.markRawUploaded(BASE_S + 201, true, 180000, msg));
  assert(ctrl.manifest.phase == HomeMeasure::Phase::CANCELLED);
  // Finalized ACK after reboot still keeps delete permission ready before flash cleanup
  auto ack4 = makeAckJson(req4, ctrl.manifest.lastStatus.revision, ctrl.manifest.lastStatus.digest, true);
  assert(HomeMeasure::JsonWire::parseStatusAck(ack4.c_str(), ack4.size(), DEV, ack));
  assert(ctrl.handleStatusAck(ack, true));
  assert(ctrl.manifest.active && ctrl.manifest.terminalAcked);
  HomeMeasure::Controller afterAckReboot = ctrl;
  std::snprintf(afterAckReboot.bootId, sizeof(afterAckReboot.bootId), "%s", BOOT2);
  assert(!afterAckReboot.recoverAfterBoot(pairs.data(), SESSION_PAIRS, SAMPLE_HZ, BASE_S + 210, true, 500));
  assert(afterAckReboot.canDeleteRaw(sid4.c_str()));
  afterAckReboot.notifyRawDeleted(sid4.c_str());
  assert(!afterAckReboot.manifest.active);
}

void testFw02LedAndBuzzerPolicy() {
  using Phase = HomeMeasure::Phase;
  using Cue = HomeIndicator::CueKind;

  // IDLE priority: sensor error > online > connecting
  auto idleWarn = HomeIndicator::evaluateLed(Phase::IDLE, false, false, false, false, false, true, false, 50);
  assert(idleWarn.red && !idleWarn.green && !idleWarn.blue);
  assert(std::strcmp(idleWarn.pattern, "idle_sensor_warn_red") == 0);
  auto idleReadyOff = HomeIndicator::evaluateLed(Phase::IDLE, false, false, false, false, true, true, false, 200);
  assert(!idleReadyOff.red && !idleReadyOff.green && !idleReadyOff.blue);
  auto idleReadyOn = HomeIndicator::evaluateLed(Phase::IDLE, false, false, false, false, true, true, false, 50);
  assert(idleReadyOn.green && std::strcmp(idleReadyOn.pattern, "idle_online_ready_green") == 0);
  auto idleConn = HomeIndicator::evaluateLed(Phase::IDLE, false, false, false, false, true, false, false, 50);
  assert(idleConn.blue && std::strcmp(idleConn.pattern, "idle_net_connecting_blue") == 0);

  // Active capture workflow distinct patterns
  auto waitConf1 = HomeIndicator::evaluateLed(Phase::WAITING_CONFIRMATION, false, false, false, false, true, true, false, 100);
  auto waitConfGap = HomeIndicator::evaluateLed(Phase::WAITING_CONFIRMATION, false, false, false, false, true, true, false, 200);
  auto waitConf2 = HomeIndicator::evaluateLed(Phase::WAITING_CONFIRMATION, false, false, false, false, true, true, false, 350);
  assert(waitConf1.blue && !waitConfGap.blue && waitConf2.blue);
  assert(std::strcmp(waitConf1.pattern, "waiting_confirm_double_blue") == 0);

  auto waitContact = HomeIndicator::evaluateLed(Phase::WAITING_CONTACT, false, false, false, false, true, true, false, 100);
  assert(waitContact.blue && std::strcmp(waitContact.pattern, "waiting_contact_blink_blue") == 0);

  // Finger removed during ACQUIRING (capturingActive=false) blinks vs solid while sampling
  auto acqDropped = HomeIndicator::evaluateLed(Phase::ACQUIRING, false, false, false, false, true, true, false, 500);
  assert(!acqDropped.blue && std::strcmp(acqDropped.pattern, "waiting_contact_blink_blue") == 0);
  auto acqSolid = HomeIndicator::evaluateLed(Phase::ACQUIRING, false, false, false, true, true, true, false, 500);
  assert(acqSolid.blue && std::strcmp(acqSolid.pattern, "acquiring_solid_blue") == 0);

  auto uploading = HomeIndicator::evaluateLed(Phase::UPLOADING, false, false, true, false, true, true, false, 100);
  assert(uploading.green && std::strcmp(uploading.pattern, "uploading_fast_green") == 0);
  auto completeWait = HomeIndicator::evaluateLed(Phase::COMPLETE, false, false, false, false, true, true, false, 500);
  assert(!completeWait.green && std::strcmp(completeWait.pattern, "reconciling_slow_green") == 0);
  auto doneLatch = HomeIndicator::evaluateLed(Phase::IDLE, false, false, false, false, true, true, true, 500);
  assert(doneLatch.green && std::strcmp(doneLatch.pattern, "finalized_solid_green") == 0);

  auto cancelled = HomeIndicator::evaluateLed(Phase::CANCELLED, false, false, false, false, true, true, false, 100);
  assert(cancelled.red && std::strcmp(cancelled.pattern, "cancelled_slow_red") == 0);
  auto failed = HomeIndicator::evaluateLed(Phase::FAILED, false, false, false, false, true, true, false, 100);
  assert(failed.red && std::strcmp(failed.pattern, "fault_fast_red") == 0);

  // Buzzer cues & wrap-around clock math
  uint32_t wReq = HomeIndicator::cueWord(HomeIndicator::CUE_CLOCK_MASK - 50u, Cue::REQUEST_ARRIVED);
  assert(HomeIndicator::cueKindOf(wReq) == Cue::REQUEST_ARRIVED);
  assert(HomeIndicator::cueElapsed(20u, wReq) == 71u);
  assert(HomeIndicator::buzzerForCue(Cue::REQUEST_ARRIVED, 50u));
  assert(!HomeIndicator::buzzerForCue(Cue::REQUEST_ARRIVED, 150u));
  assert(HomeIndicator::buzzerForCue(Cue::REQUEST_ARRIVED, 250u));
  assert(HomeIndicator::buzzerForCue(Cue::CAPTURE_DONE, 200u));
  assert(!HomeIndicator::buzzerForCue(Cue::CAPTURE_DONE, 380u));
  assert(HomeIndicator::buzzerForCue(Cue::ERROR_OR_CANCEL, 350u));
}

void testFw03CommandDedupCacheAndRollback() {
  HomeMeasure::Controller ctrl;
  ctrl.initFresh(DEV, BOOT1);
  HomeMeasure::Command cmd{};
  HomeMeasure::StateBackup backup{};

  // 1. Accept START #0 (cmd_a0, fence=1) and persist NVS snapshots byte-for-byte
  auto s0 = makeStartJson("cmd_a0000000000000000000000000000000",
                          "req_a0000000000000000000000000000000", 1, BOOT1, BASE_S, BASE_S + 30);
  assert(HomeMeasure::JsonWire::parseCommand(s0.c_str(), s0.size(), DEV, cmd));
  auto r0 = ctrl.handleCommand(cmd, BASE_S + 1, true, 1000, true, true, 0, 0xaaaa, 0xbbbb, &backup);
  assert(r0.accepted && !r0.conflict && !r0.cacheFull);
  std::string sid0 = r0.status.sessionId;

  uint8_t nvsFence[sizeof(HomeMeasure::FenceJournal)];
  uint8_t nvsManifest[sizeof(HomeMeasure::Manifest)];
  uint8_t nvsCache[sizeof(HomeMeasure::CommandCache)];
  std::memcpy(nvsFence, &ctrl.fence, sizeof(nvsFence));
  std::memcpy(nvsManifest, &ctrl.manifest, sizeof(nvsManifest));
  std::memcpy(nvsCache, &ctrl.cache, sizeof(nvsCache));

  // Restore after reboot with BOOT2
  HomeMeasure::Controller restored;
  restored.initFresh(DEV, BOOT2);
  std::memcpy(&restored.fence, nvsFence, sizeof(nvsFence));
  std::memcpy(&restored.manifest, nvsManifest, sizeof(nvsManifest));
  std::memcpy(&restored.cache, nvsCache, sizeof(nvsCache));
  assert(HomeMeasure::validateFence(restored.fence));
  assert(HomeMeasure::validateManifest(restored.manifest));
  assert(HomeMeasure::validateCommandCache(restored.cache));

  // Replay exact same cmd_a0 AFTER reset and AFTER TTL expiry -> duplicate cached reply, NO second session
  assert(HomeMeasure::JsonWire::parseCommand(s0.c_str(), s0.size(), DEV, cmd));
  auto rReplay = restored.handleCommand(cmd, BASE_S + 90, true, 500, true, true, 0);
  assert(rReplay.duplicate && rReplay.accepted && rReplay.emitStatus);
  assert(std::strcmp(rReplay.status.sessionId, sid0.c_str()) == 0);
  assert(std::strcmp(rReplay.status.bootId, BOOT1) == 0);  // preserves original response
  assert(restored.fence.lastFence == 1);

  // Same command_id with mutated fence -> conflict recorded without overwriting manifest/cache
  auto s0Mutated = makeStartJson("cmd_a0000000000000000000000000000000",
                                 "req_a0000000000000000000000000000000", 7, BOOT1, BASE_S, BASE_S + 30);
  assert(HomeMeasure::JsonWire::parseCommand(s0Mutated.c_str(), s0Mutated.size(), DEV, cmd));
  auto rMut = restored.handleCommand(cmd, BASE_S + 2, true, 600, true, true, 0);
  assert(rMut.conflict && !rMut.accepted && !rMut.emitStatus);
  assert(restored.conflictCount == 1);
  assert(restored.fence.lastFence == 1);
  assert(std::strcmp(restored.manifest.sessionId, sid0.c_str()) == 0);

  // 2. Fill remaining 15 slots with unexpired STATUS entries (rejected/busy), verify NO eviction occurs
  for (int i = 1; i < int(HomeMeasure::CMD_CACHE_CAPACITY); ++i) {
    char cId[37], rId[37];
    std::snprintf(cId, sizeof(cId), "cmd_a00000000000000000000000000000%02x", i);
    std::snprintf(rId, sizeof(rId), "req_a00000000000000000000000000000%02x", i);
    auto sj = makeStartJson(cId, rId, i + 1, BOOT2, BASE_S, BASE_S + 30);
    assert(HomeMeasure::JsonWire::parseCommand(sj.c_str(), sj.size(), DEV, cmd));
    auto ri = restored.handleCommand(cmd, BASE_S + 2, true, uint32_t(700 + i), true, true, 0);
    assert(!ri.accepted && ri.emitStatus && !ri.cacheFull);
    assert(std::strcmp(ri.status.reason, "busy") == 0);
  }
  // Now all 16 slots hold unexpired STATUS entries! Send 17th unexpired START -> must fail safely
  auto s17 = makeStartJson("cmd_b0000000000000000000000000000010",
                           "req_b0000000000000000000000000000010", 50, BOOT2, BASE_S, BASE_S + 30);
  assert(HomeMeasure::JsonWire::parseCommand(s17.c_str(), s17.size(), DEV, cmd));
  auto r17 = restored.handleCommand(cmd, BASE_S + 3, true, 800, true, true, 0);
  assert(!r17.accepted && r17.cacheFull && r17.emitStatus);
  assert(std::strcmp(r17.status.reason, "busy") == 0);
  assert(restored.fence.lastFence == 1);  // never advanced

  // Even a QUERY when all 16 slots are unexpired STATUS entries must NOT evict any unexpired STATUS entry
  auto qFull = makeQueryJson("cmd_b0000000000000000000000000000011", BASE_S, BASE_S + 30);
  assert(HomeMeasure::JsonWire::parseCommand(qFull.c_str(), qFull.size(), DEV, cmd));
  auto rQFull = restored.handleCommand(cmd, BASE_S + 3, true, 810, true, true, 0);
  assert(rQFull.cacheFull && !rQFull.emitDeviceStatus);
  assert(restored.cache.findById("cmd_a0000000000000000000000000000000") >= 0);
  assert(restored.cache.findById("cmd_a0000000000000000000000000000001") >= 0);

  // Advance clock past TTL (BASE_S + 31): expired slots free up, while cmd_a0 stays protected!
  auto s18 = makeStartJson("cmd_b0000000000000000000000000000012",
                           "req_b0000000000000000000000000000012", 51, BOOT2, BASE_S + 31, BASE_S + 61);
  assert(HomeMeasure::JsonWire::parseCommand(s18.c_str(), s18.size(), DEV, cmd));
  auto r18 = restored.handleCommand(cmd, BASE_S + 32, true, 900, true, true, 0);
  assert(!r18.cacheFull && r18.emitStatus && std::strcmp(r18.status.reason, "busy") == 0);
  assert(restored.cache.findById("cmd_a0000000000000000000000000000000") >= 0);  // protected active cmd kept

  // 3. Simulated NVS write failure -> atomic rollback restores fence, manifest, and cache + sets fault
  HomeMeasure::Controller nvsCtrl;
  nvsCtrl.initFresh(DEV, BOOT1);
  auto sNvs = makeStartJson("cmd_c0000000000000000000000000000001",
                            "req_c0000000000000000000000000000001", 4, BOOT1, BASE_S, BASE_S + 30);
  assert(HomeMeasure::JsonWire::parseCommand(sNvs.c_str(), sNvs.size(), DEV, cmd));
  HomeMeasure::StateBackup nvsBackup{};
  auto rNvs = nvsCtrl.handleCommand(cmd, BASE_S + 1, true, 1000, true, true, 0, 1, 2, &nvsBackup);
  assert(rNvs.accepted && nvsCtrl.fence.lastFence == 4 && nvsCtrl.manifest.active == 1);
  // NVS putBytes fails -> rollbackCommand!
  nvsCtrl.rollbackCommand(nvsBackup);
  assert(nvsCtrl.storageFault);
  assert(nvsCtrl.fence.lastFence == 0);
  assert(nvsCtrl.manifest.active == 0);
  assert(nvsCtrl.cache.findById("cmd_c0000000000000000000000000000001") < 0);
  assert(HomeMeasure::validateCommandCache(nvsCtrl.cache));

  // Query after rollback reports fault cleanly; subsequent START rejects storage_error without moving fence
  auto qFault = makeQueryJson("cmd_c0000000000000000000000000000002", BASE_S + 2, BASE_S + 32);
  assert(HomeMeasure::JsonWire::parseCommand(qFault.c_str(), qFault.size(), DEV, cmd));
  auto rFaultQ = nvsCtrl.handleCommand(cmd, BASE_S + 2, true, 1100, true, true, 0);
  assert(rFaultQ.emitDeviceStatus && std::strcmp(rFaultQ.deviceStatus.phase, "fault") == 0);
  assert(nvsCtrl.fence.lastFence == 0);

  auto sAfterFault = makeStartJson("cmd_c0000000000000000000000000000003",
                                   "req_c0000000000000000000000000000003", 5, BOOT1, BASE_S + 2, BASE_S + 32);
  assert(HomeMeasure::JsonWire::parseCommand(sAfterFault.c_str(), sAfterFault.size(), DEV, cmd));
  auto rAfterFault = nvsCtrl.handleCommand(cmd, BASE_S + 3, true, 1200, true, true, 0);
  assert(!rAfterFault.accepted && rAfterFault.emitStatus);
  assert(std::strcmp(rAfterFault.status.reason, "storage_error") == 0);
  assert(nvsCtrl.fence.lastFence == 0);
}

void testFw04ManifestRecoveryAndCompatibility() {
  static constexpr const char* BOOT3 = "boot_bbbbbbbbbbbb4bbb8bbbbbbbbbbbbbbb";
  static_assert(sizeof(RawSession) == 12632, "RawSession binary size changed");
  static_assert(SESSION_MAGIC == 0x534C4142UL, "SESSION_MAGIC changed");
  static_assert(SESSION_VERSION == 1, "SESSION_VERSION changed");
  static_assert(SAMPLE_HZ == 100 && PAIRS_PER_BATCH == 50 && SESSION_PAIRS == 1500 && SESSION_BATCHES == 30,
                "Raw batch layout changed");
  static_assert(sizeof(HomeMeasure::FenceJournal) <= 64, "FenceJournal exceeds NVS bound");
  static_assert(sizeof(HomeMeasure::Manifest) <= 2048, "Manifest exceeds NVS bound");
  static_assert(sizeof(HomeMeasure::CommandCache) <= 12288, "CommandCache exceeds NVS bound");

  auto pairs = makeSamplePairs();
  auto rebootFromNvs = [&](const HomeMeasure::Controller& persisted, const char* nextBoot) {
    uint8_t fj[sizeof(HomeMeasure::FenceJournal)];
    uint8_t mf[sizeof(HomeMeasure::Manifest)];
    uint8_t cc[sizeof(HomeMeasure::CommandCache)];
    std::memcpy(fj, &persisted.fence, sizeof(fj));
    std::memcpy(mf, &persisted.manifest, sizeof(mf));
    std::memcpy(cc, &persisted.cache, sizeof(cc));

    HomeMeasure::Controller booted;
    booted.initFresh(DEV, nextBoot);
    std::memcpy(&booted.fence, fj, sizeof(fj));
    std::memcpy(&booted.manifest, mf, sizeof(mf));
    std::memcpy(&booted.cache, cc, sizeof(cc));
    assert(HomeMeasure::validateFence(booted.fence));
    assert(HomeMeasure::validateManifest(booted.manifest));
    assert(HomeMeasure::validateCommandCache(booted.cache));
    return booted;
  };

  // 2. Strict validateManifest invariant checks across tampered fields (with recomputed CRC)
  HomeMeasure::Controller ctrl;
  ctrl.initFresh(DEV, BOOT1);
  HomeMeasure::Command cmd{};
  HomeMeasure::StatusMessage msg{};
  const char* req1 = "req_d0000000000000000000000000000001";
  auto s1 = makeStartJson("cmd_d0000000000000000000000000000001", req1, 1, BOOT1, BASE_S, BASE_S + 30);
  assert(HomeMeasure::JsonWire::parseCommand(s1.c_str(), s1.size(), DEV, cmd));
  assert(ctrl.handleCommand(cmd, BASE_S + 1, true, 100, true, true, 0, 11, 22).accepted);
  assert(HomeMeasure::validateManifest(ctrl.manifest));

  // Reboot at ACCEPTED without .ready -> fails cleanly as interrupted with same session_id
  auto recAcc = rebootFromNvs(ctrl, BOOT2);
  std::string sid1 = ctrl.manifest.sessionId;
  assert(recAcc.recoverAfterBoot(nullptr, 0, 0, BASE_S + 2, true, 120));
  assert(recAcc.manifest.phase == HomeMeasure::Phase::FAILED);
  assert(std::strcmp(recAcc.manifest.reason, "interrupted") == 0);
  assert(std::strcmp(recAcc.manifest.sessionId, sid1.c_str()) == 0);
  assert(!recAcc.canDeleteRaw(sid1.c_str()));

  // Mutated manifest fields fail validateManifest even with freshly finalized CRC
  auto badMf = ctrl.manifest;
  badMf.sessionId[0] = '\0';
  HomeMeasure::finalizeManifest(badMf);
  assert(!HomeMeasure::validateManifest(badMf));

  badMf = ctrl.manifest;
  std::snprintf(badMf.originBootId, sizeof(badMf.originBootId), "invalid_boot");
  HomeMeasure::finalizeManifest(badMf);
  assert(!HomeMeasure::validateManifest(badMf));

  badMf = ctrl.manifest;
  badMf.lastStatus.revision += 1;
  HomeMeasure::finalizeManifest(badMf);
  assert(!HomeMeasure::validateManifest(badMf));

  badMf = ctrl.manifest;
  badMf.rawCommitted = 1;
  HomeMeasure::finalizeManifest(badMf);
  assert(!HomeMeasure::validateManifest(badMf));

  badMf = ctrl.manifest;
  badMf.active = 0;
  badMf.phase = HomeMeasure::Phase::IDLE;
  badMf.rawCommitted = 1;
  HomeMeasure::finalizeManifest(badMf);
  assert(!HomeMeasure::validateManifest(badMf));

  // 3. Reset at WAITING_CONFIRMATION -> interrupted
  assert(ctrl.enterWaitingConfirmation(BASE_S + 2, true, 200, msg));
  auto recWaitBtn = rebootFromNvs(ctrl, BOOT2);
  assert(recWaitBtn.recoverAfterBoot(nullptr, 0, 0, BASE_S + 3, true, 120));
  assert(recWaitBtn.manifest.phase == HomeMeasure::Phase::FAILED);
  assert(std::strcmp(recWaitBtn.manifest.reason, "interrupted") == 0);

  // 4. Reset at ACQUIRING: before .ready -> interrupted; after .ready -> promotes UPLOADING with SHA
  assert(ctrl.confirmButton(BASE_S + 3, true, 300, msg));
  assert(ctrl.startAcquiring(BASE_S + 4, true, 400, msg));
  auto recNoReady = rebootFromNvs(ctrl, BOOT2);
  assert(recNoReady.recoverAfterBoot(nullptr, 0, 0, BASE_S + 10, true, 120));
  assert(recNoReady.manifest.phase == HomeMeasure::Phase::FAILED);

  auto recWithReady = rebootFromNvs(ctrl, BOOT2);
  assert(recWithReady.recoverAfterBoot(pairs.data(), SESSION_PAIRS, SAMPLE_HZ, BASE_S + 20, true, 250));
  assert(recWithReady.manifest.phase == HomeMeasure::Phase::UPLOADING);
  assert(recWithReady.manifest.rawCommitted == 1);
  assert(recWithReady.manifest.sampleCount == SESSION_PAIRS);
  assert(std::strcmp(recWithReady.manifest.sessionId, sid1.c_str()) == 0);
  assert(!recWithReady.canDeleteRaw(sid1.c_str()));

  // 5. Commit normal path -> UPLOADING reboot variants (good SHA, bit-rot SHA mismatch, missing .ready)
  assert(ctrl.commitRawSamples(pairs.data(), SESSION_PAIRS, SAMPLE_HZ, BASE_S + 20, true, 5000, msg));
  assert(HomeMeasure::validateManifest(ctrl.manifest));

  auto recUpGood = rebootFromNvs(ctrl, BOOT2);
  assert(recUpGood.recoverAfterBoot(pairs.data(), SESSION_PAIRS, SAMPLE_HZ, BASE_S + 22, true, 300));
  assert(!recUpGood.storageFault && recUpGood.manifest.phase == HomeMeasure::Phase::UPLOADING);
  assert(recUpGood.verifyReadySession(sid1.c_str(), pairs.data(), SESSION_PAIRS, SAMPLE_HZ));

  auto badPairs = pairs;
  badPairs[42].ir += 7;
  auto recUpCorrupt = rebootFromNvs(ctrl, BOOT2);
  assert(!recUpCorrupt.recoverAfterBoot(badPairs.data(), SESSION_PAIRS, SAMPLE_HZ, BASE_S + 22, true, 300));
  assert(recUpCorrupt.storageFault);
  assert(recUpCorrupt.manifest.phase == HomeMeasure::Phase::UPLOADING);
  assert(!recUpCorrupt.canDeleteRaw(sid1.c_str()));  // never delete mismatched raw

  auto recPreUploadTamper = rebootFromNvs(ctrl, BOOT2);
  assert(!recPreUploadTamper.verifyReadySession(sid1.c_str(), badPairs.data(), SESSION_PAIRS, SAMPLE_HZ));
  assert(recPreUploadTamper.storageFault);
  assert(!recPreUploadTamper.canDeleteRaw(sid1.c_str()));

  auto recUpMissing = rebootFromNvs(ctrl, BOOT2);
  assert(recUpMissing.recoverAfterBoot(nullptr, 0, 0, BASE_S + 22, true, 300));
  assert(recUpMissing.manifest.phase == HomeMeasure::Phase::FAILED);
  assert(std::strcmp(recUpMissing.manifest.reason, "storage_error") == 0);
  assert(std::strcmp(recUpMissing.manifest.sessionId, sid1.c_str()) == 0);
  assert(HomeMeasure::validateManifest(recUpMissing.manifest));

  // 6. Complete -> reboot before finalized=true replays original status & digest cleanly; after finalized=true allows cleanup
  assert(ctrl.markRawUploaded(BASE_S + 25, true, 6000, msg));
  assert(HomeMeasure::validateManifest(ctrl.manifest));
  std::string completeDigest = ctrl.manifest.lastStatus.digest;

  auto recPreFinal = rebootFromNvs(ctrl, BOOT2);
  assert(recPreFinal.recoverAfterBoot(pairs.data(), SESSION_PAIRS, SAMPLE_HZ, BASE_S + 26, true, 200));
  assert(std::strcmp(recPreFinal.manifest.lastStatus.digest, completeDigest.c_str()) == 0);
  assert(std::strcmp(recPreFinal.manifest.lastStatus.bootId, BOOT1) == 0);
  assert(!recPreFinal.canDeleteRaw(sid1.c_str()));

  HomeMeasure::StatusAck ack{};
  auto finAck = makeAckJson(req1, ctrl.manifest.lastStatus.revision, completeDigest.c_str(), true);
  assert(HomeMeasure::JsonWire::parseStatusAck(finAck.c_str(), finAck.size(), DEV, ack));
  assert(ctrl.handleStatusAck(ack, true));
  assert(ctrl.manifest.active && ctrl.manifest.terminalAcked);

  auto recPostFinal = rebootFromNvs(ctrl, BOOT3);
  assert(!recPostFinal.recoverAfterBoot(pairs.data(), SESSION_PAIRS, SAMPLE_HZ, BASE_S + 30, true, 150));
  assert(recPostFinal.canDeleteRaw(sid1.c_str()));
  recPostFinal.notifyRawDeleted(sid1.c_str());
  assert(!recPostFinal.manifest.active && recPostFinal.fence.lastFence == 1);

  // 7. Missing/cleared manifest with orphan legacy raw backlog reports recovering and rejects patient starts;
  //    corrupt manifest (storageFault=true) locks deletion completely.
  auto qOrphan = makeQueryJson("cmd_d0000000000000000000000000000002", BASE_S + 35, BASE_S + 65);
  assert(HomeMeasure::JsonWire::parseCommand(qOrphan.c_str(), qOrphan.size(), DEV, cmd));
  auto rOrphanQ = recPostFinal.handleCommand(cmd, BASE_S + 35, true, 400, true, true, 1);
  assert(rOrphanQ.accepted && rOrphanQ.emitDeviceStatus);
  assert(std::strcmp(rOrphanQ.deviceStatus.phase, "recovering") == 0);
  assert(rOrphanQ.deviceStatus.rawPending == 1 && !rOrphanQ.deviceStatus.hasActive);

  auto sBusyOrphan = makeStartJson("cmd_d0000000000000000000000000000003",
                                   "req_d0000000000000000000000000000003", 2, BOOT3, BASE_S + 36, BASE_S + 66);
  assert(HomeMeasure::JsonWire::parseCommand(sBusyOrphan.c_str(), sBusyOrphan.size(), DEV, cmd));
  auto rBusyOrphan = recPostFinal.handleCommand(cmd, BASE_S + 36, true, 410, true, true, 1);
  assert(!rBusyOrphan.accepted && std::strcmp(rBusyOrphan.status.reason, "busy") == 0);
  assert(recPostFinal.canDeleteRaw("legacy-wearable-ses-1"));

  recPostFinal.storageFault = true;
  assert(!recPostFinal.canDeleteRaw("legacy-wearable-ses-1"));
}

int runWireRepl(const char* devId, const char* bootId) {
  std::setvbuf(stdout, nullptr, _IONBF, 0);
  HomeMeasure::Controller ctrl;
  ctrl.initFresh(devId, bootId);
  auto pairs = makeSamplePairs();
  char line[2048];
  char out[HomeMeasure::MAX_STATUS_BYTES];

  auto emitSt = [&](HomeMeasure::StatusMessage& st) {
    if (HomeMeasure::finalizeAndSerializeStatus(st, out, sizeof(out))) {
      std::printf("STATUS %s\n", out);
    } else {
      std::printf("ERR serialize_status\n");
    }
  };
  auto emitDs = [&](const HomeMeasure::DeviceStatus& ds) {
    if (HomeMeasure::serializeDeviceStatus(ds, out, sizeof(out))) {
      std::printf("DEVICE_STATUS %s\n", out);
    } else {
      std::printf("ERR serialize_device_status\n");
    }
  };

  while (std::fgets(line, sizeof(line), stdin)) {
    size_t n = std::strlen(line);
    while (n > 0 && (line[n - 1] == '\n' || line[n - 1] == '\r')) line[--n] = '\0';
    if (n == 0) continue;

    if (std::strncmp(line, "CMD ", 4) == 0) {
      long long nowS = 0;
      unsigned long upMs = 0;
      int sens = 1, flash = 1, backlog = 0;
      const char* p = line + 4;
      int offset = 0;
      if (std::sscanf(p, "%lld %lu %d %d %d %n", &nowS, &upMs, &sens, &flash, &backlog, &offset) < 5 ||
          offset <= 0) {
        std::printf("ERR bad_cmd_args\n");
        continue;
      }
      const char* json = p + offset;
      HomeMeasure::Command cmd{};
      if (!HomeMeasure::JsonWire::parseCommand(json, std::strlen(json), devId, cmd)) {
        std::printf("REJECTED_WIRE\n");
        continue;
      }
      auto res = ctrl.handleCommand(cmd, nowS, nowS >= HomeMeasure::MIN_TRUSTED_EPOCH_S,
                                    uint32_t(upMs), sens != 0, flash != 0, uint8_t(backlog),
                                    0x12345678u, 0x9abcdef0u);
      if (res.conflict) {
        std::printf("CONFLICT\n");
        continue;
      }
      if (res.emitDeviceStatus) emitDs(res.deviceStatus);
      if (res.emitStatus) {
        emitSt(res.status);
        if (cmd.type == HomeMeasure::CommandType::START && res.accepted && !res.duplicate) {
          HomeMeasure::StatusMessage w{};
          if (ctrl.enterWaitingConfirmation(nowS, true, uint32_t(upMs) + 10, w)) {
            emitSt(w);
          }
        }
      }
      if (!res.emitDeviceStatus && !res.emitStatus) std::printf("NOOP\n");
    } else if (std::strncmp(line, "CONFIRM ", 8) == 0) {
      long long nowS = 0;
      unsigned long upMs = 0;
      if (std::sscanf(line + 8, "%lld %lu", &nowS, &upMs) == 2) {
        HomeMeasure::StatusMessage msg{};
        if (ctrl.confirmButton(nowS, true, uint32_t(upMs), msg)) emitSt(msg);
        else std::printf("ERR confirm\n");
      }
    } else if (std::strncmp(line, "ACQUIRING ", 10) == 0) {
      long long nowS = 0;
      unsigned long upMs = 0;
      if (std::sscanf(line + 10, "%lld %lu", &nowS, &upMs) == 2) {
        HomeMeasure::StatusMessage msg{};
        if (ctrl.startAcquiring(nowS, true, uint32_t(upMs), msg)) emitSt(msg);
        else std::printf("ERR acquiring\n");
      }
    } else if (std::strncmp(line, "COMMIT ", 7) == 0) {
      long long nowS = 0;
      unsigned long upMs = 0;
      if (std::sscanf(line + 7, "%lld %lu", &nowS, &upMs) == 2) {
        HomeMeasure::StatusMessage msg{};
        if (ctrl.commitRawSamples(pairs.data(), SESSION_PAIRS, SAMPLE_HZ, nowS, true, uint32_t(upMs), msg))
          emitSt(msg);
        else
          std::printf("ERR commit\n");
      }
    } else if (std::strncmp(line, "UPLOADED ", 9) == 0) {
      long long nowS = 0;
      unsigned long upMs = 0;
      if (std::sscanf(line + 9, "%lld %lu", &nowS, &upMs) == 2) {
        HomeMeasure::StatusMessage msg{};
        if (ctrl.markRawUploaded(nowS, true, uint32_t(upMs), msg)) emitSt(msg);
        else std::printf("ERR uploaded\n");
      }
    } else if (std::strncmp(line, "CANCEL_BTN ", 11) == 0) {
      long long nowS = 0;
      unsigned long upMs = 0;
      if (std::sscanf(line + 11, "%lld %lu", &nowS, &upMs) == 2) {
        HomeMeasure::StatusMessage msg{};
        if (ctrl.cancelButton(nowS, true, uint32_t(upMs), msg)) emitSt(msg);
        else std::printf("ERR cancel_btn\n");
      }
    } else if (std::strncmp(line, "ACK ", 4) == 0) {
      int rawPending = 0;
      const char* p = line + 4;
      int offset = 0;
      if (std::sscanf(p, "%d %n", &rawPending, &offset) < 1 || offset <= 0) {
        std::printf("ERR ack_args\n");
        continue;
      }
      const char* json = p + offset;
      HomeMeasure::StatusAck ack{};
      if (!HomeMeasure::JsonWire::parseStatusAck(json, std::strlen(json), devId, ack)) {
        std::printf("ACK_REJECTED\n");
        continue;
      }
      bool ok = ctrl.handleStatusAck(ack, rawPending > 0);
      std::printf("ACK_RESULT applied=%d can_delete=%d active=%d\n",
                  int(ok), int(ctrl.canDeleteRaw(ctrl.manifest.sessionId)),
                  int(ctrl.manifest.active));
    } else if (std::strncmp(line, "FAIL ", 5) == 0) {
      char reason[32]{};
      long long nowS = 0;
      unsigned long upMs = 0;
      if (std::sscanf(line + 5, "%31s %lld %lu", reason, &nowS, &upMs) == 3) {
        HomeMeasure::StatusMessage msg{};
        if (ctrl.failCapture(reason, nowS, nowS >= HomeMeasure::MIN_TRUSTED_EPOCH_S, uint32_t(upMs), msg))
          emitSt(msg);
        else
          std::printf("ERR fail\n");
      }
    } else if (std::strncmp(line, "TIMEOUT ", 8) == 0) {
      long long nowS = 0;
      unsigned long upMs = 0;
      if (std::sscanf(line + 8, "%lld %lu", &nowS, &upMs) == 2) {
        HomeMeasure::StatusMessage msg{};
        if (ctrl.checkTimeouts(nowS, nowS >= HomeMeasure::MIN_TRUSTED_EPOCH_S, uint32_t(upMs), msg))
          emitSt(msg);
        else
          std::printf("NOOP\n");
      }
    } else if (std::strncmp(line, "REBOOT ", 7) == 0) {
      char nextBoot[38]{};
      int hasReady = 0;
      long long nowS = 0;
      unsigned long upMs = 0;
      if (std::sscanf(line + 7, "%37s %d %lld %lu", nextBoot, &hasReady, &nowS, &upMs) == 4) {
        std::snprintf(ctrl.bootId, sizeof(ctrl.bootId), "%s", nextBoot);
        const Pair* rp = hasReady ? pairs.data() : nullptr;
        uint16_t rc = hasReady ? SESSION_PAIRS : 0;
        uint16_t rr = hasReady ? SAMPLE_HZ : 0;
        if (ctrl.recoverAfterBoot(rp, rc, rr, nowS, nowS >= HomeMeasure::MIN_TRUSTED_EPOCH_S, uint32_t(upMs)))
          emitSt(ctrl.manifest.lastStatus);
        else
          std::printf("NOOP\n");
      }
    } else if (std::strcmp(line, "DELETE_RAW") == 0) {
      if (ctrl.canDeleteRaw(ctrl.manifest.sessionId)) {
        ctrl.notifyRawDeleted(ctrl.manifest.sessionId);
        std::printf("DELETED active=%d\n", int(ctrl.manifest.active));
      } else {
        std::printf("DELETE_DENIED active=%d\n", int(ctrl.manifest.active));
      }
    } else {
      std::printf("ERR unknown_cmd\n");
    }
    std::fflush(stdout);
  }
  return 0;
}

}  // namespace

struct CacheTestFS {
  std::map<std::string, std::vector<uint8_t>> files;
  bool shortWrite{false}, failRename{false}, corruptFlush{false}, failOpen{false};
  struct File {
    CacheTestFS* fs{nullptr}; std::string path; size_t pos{0}; bool writable{false};
    explicit operator bool() const { return fs != nullptr; }
    size_t size() const { return fs->files.at(path).size(); }
    size_t write(const uint8_t* p, size_t n) {
      if (fs->shortWrite && n) --n;
      fs->files[path].assign(p, p + n); return n;
    }
    size_t read(uint8_t* p, size_t n) {
      auto& b = fs->files[path];
      if (n > b.size() - pos) n = b.size() - pos;
      memcpy(p, b.data() + pos, n); pos += n; return n;
    }
    void flush() { if (writable && fs->corruptFlush && size()) fs->files[path][0] ^= 1; }
    void close() {}
  };
  bool exists(const char* p) const { return files.count(p) != 0; }
  File open(const char* p, const char* mode) {
    bool writing = mode[0] == 'w';
    if ((writing && failOpen) || (!writing && !exists(p))) return {};
    if (writing) files[p].clear();
    return {this, p, 0, writing};
  }
  bool rename(const char* from, const char* to) {
    if (failRename || !exists(from)) return false;
    files[to] = files[from]; files.erase(from); return true;
  }
};

static void testAtomicCacheFile() {
  HomeMeasure::Controller ctrl;
  ctrl.initFresh(DEV, BOOT1);
  CacheTestFS fs;
  HomeMeasure::CommandCache loaded{};
  assert(HomeCacheFile::load(fs, loaded) == 0);
  assert(HomeCacheFile::save(fs, ctrl.cache));
  const auto original = fs.files.at(HomeCacheFile::PATH);
  ctrl.cache.nextSlot = 1;
  HomeMeasure::finalizeCommandCache(ctrl.cache);
  for (int fault = 0; fault < 4; ++fault) {
    fs.shortWrite = fault == 0; fs.corruptFlush = fault == 1;
    fs.failRename = fault == 2; fs.failOpen = fault == 3;
    assert(!HomeCacheFile::save(fs, ctrl.cache));
    assert(fs.files.at(HomeCacheFile::PATH) == original);
    assert(HomeCacheFile::load(fs, loaded) == 1 && loaded.nextSlot == 0);
  }
  fs.shortWrite = fs.corruptFlush = fs.failRename = fs.failOpen = false;
  assert(HomeCacheFile::save(fs, ctrl.cache));
  assert(HomeCacheFile::load(fs, loaded) == 1 && loaded.nextSlot == 1);
  // Repeated updates replace the same file; NVS capacity no longer grows.
  HomeMeasure::Command query{};
  for (unsigned i = 0; i < 200; ++i) {
    char cmdId[37];
    snprintf(cmdId, sizeof(cmdId), "cmd_%032x", i + 1);
    const auto json = makeQueryJson(cmdId, BASE_S + i, BASE_S + i + 30);
    assert(HomeMeasure::JsonWire::parseCommand(json.c_str(), json.size(), DEV, query));
    assert(ctrl.handleCommand(query, BASE_S + i, true, 1000 + i, true, true, 0, 1, 2).emitDeviceStatus);
    HomeMeasure::finalizeCommandCache(ctrl.cache);
    assert(HomeCacheFile::save(fs, ctrl.cache));
    assert(HomeCacheFile::load(fs, loaded) == 1);
    assert(memcmp(&ctrl.cache, &loaded, sizeof(loaded)) == 0);
    assert(fs.files.size() == 1);
  }
  HomeMeasure::Controller rebooted;
  rebooted.initFresh(DEV, BOOT2);
  rebooted.cache = loaded;
  assert(rebooted.handleCommand(query, BASE_S + 300, true, 2000, true, true, 0, 1, 2).duplicate);
  fs.files[HomeCacheFile::PATH][0] ^= 1;
  assert(HomeCacheFile::load(fs, loaded) == -1);
  std::puts("PASS: atomic_cache_file faults and 200 reloads");
}

static void testCompactCacheStorage() {
  using namespace HomeMeasure;
  Controller ctrl;
  ctrl.initFresh("esp32-01", "boot_11111111111111111111111111111111");
  std::vector<uint8_t> packed(HomeCacheStorage::MAX_BYTES);
  CommandCache decoded{};
  const size_t emptyBytes = HomeCacheStorage::encode(ctrl.cache, packed.data(), packed.size());
  assert(emptyBytes > 0 && emptyBytes < 256);
  assert(HomeCacheStorage::decode(packed.data(), emptyBytes, decoded));
  assert(memcmp(&ctrl.cache, &decoded, sizeof(decoded)) == 0);
  // Legacy bytes remain readable, including occupied slots and full metadata.
  assert(HomeCacheStorage::decode(reinterpret_cast<const uint8_t*>(&ctrl.cache), sizeof(ctrl.cache), decoded));
  ctrl.initFresh(DEV, BOOT1);
  Command lastQuery{};
  for (size_t slot = 0; slot < CMD_CACHE_CAPACITY; ++slot) {
    char cmdId[37];
    snprintf(cmdId, sizeof(cmdId), "cmd_%032x", unsigned(slot + 1));
    const auto json = makeQueryJson(cmdId);
    assert(JsonWire::parseCommand(json.c_str(), json.size(), DEV, lastQuery));
    const auto reply = ctrl.handleCommand(lastQuery, BASE_S, true, 1000, true, true, 0, 1, 2);
    assert(reply.emitDeviceStatus && !reply.duplicate);
  }
  finalizeCommandCache(ctrl.cache);
  const size_t fullQueryBytes = HomeCacheStorage::encode(ctrl.cache, packed.data(), packed.size());
  assert(fullQueryBytes && HomeCacheStorage::decode(packed.data(), fullQueryBytes, decoded));
  assert(memcmp(&ctrl.cache, &decoded, sizeof(decoded)) == 0);
  Controller rebooted;
  rebooted.initFresh(DEV, BOOT2);
  rebooted.cache = decoded;
  assert(rebooted.handleCommand(lastQuery, BASE_S + 31, true, 2000, true, true, 0, 3, 4).duplicate);
  for (size_t i = 0; i < sizeof(ctrl.cache); ++i)
    reinterpret_cast<uint8_t*>(&ctrl.cache)[i] = uint8_t(1 + (i % 255));
  ctrl.cache.nextSlot = 15;
  finalizeCommandCache(ctrl.cache);
  size_t bytes = HomeCacheStorage::encode(ctrl.cache, packed.data(), packed.size());
  assert(bytes && HomeCacheStorage::decode(packed.data(), bytes, decoded));
  assert(memcmp(&ctrl.cache, &decoded, sizeof(decoded)) == 0);
  assert(!HomeCacheStorage::encode(ctrl.cache, packed.data(), 16));
  bytes = HomeCacheStorage::encode(ctrl.cache, packed.data(), packed.size());
  for (size_t n = 0; n < bytes; ++n) assert(!HomeCacheStorage::decode(packed.data(), n, decoded));
  packed[bytes - 1] ^= 1;
  assert(!HomeCacheStorage::decode(packed.data(), bytes, decoded));
  // Valid envelope CRC cannot bypass decoded length and original cache CRC.
  std::vector<uint8_t> malformed(18, 0);
  memcpy(malformed.data(), "HCC2", 4);
  HomeCacheStorage::put32(malformed.data() + 4, sizeof(decoded));
  HomeCacheStorage::put32(malformed.data() + 8, 2);
  malformed[16] = 127; // claims 128 literal bytes but has only one
  HomeCacheStorage::put32(malformed.data() + 12, bytesCrc32(malformed.data() + 16, 2));
  assert(!HomeCacheStorage::decode(malformed.data(), malformed.size(), decoded));
  std::printf("PASS: compact_cache_storage empty=%u full_queries=%u raw=%u\n",
              unsigned(emptyBytes), unsigned(fullQueryBytes), unsigned(sizeof(decoded)));
}

int main(int argc, char** argv) {
  if (argc >= 4 && std::strcmp(argv[1], "--wire-repl") == 0) {
    return runWireRepl(argv[2], argv[3]);
  }
  testSha256();
  testCompactCacheStorage();
  testAtomicCacheFile();
  testJsonParsers();
  testControllerLifecycleAndSafety();
  testTimeoutsAndRecoveryAndCorruption();
  testFw02ErrorPathsAndDuplicates();
  testFw02LedAndBuzzerPolicy();
  testFw03CommandDedupCacheAndRollback();
  testFw04ManifestRecoveryAndCompatibility();
  std::puts("PASS: home_measurement_test");
  return 0;
}
