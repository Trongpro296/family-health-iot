#pragma once
#include <Preferences.h>
#include <memory>
#include <new>
#include "WearableConfig.h"
#include "HomeMeasurement.h"
#include "HomeCacheStorage.h"
#include "HomeCacheFile.h"

// ESP32 runtime adapter for FIRMWARE_MODE_HOME_ASSESSMENT.
// Shares sensorMutex, mqttMutex, sound, reminderSound, and LittleFS raw session
// storage with HealthRawDirect.ino, without MPU/FallDetector/AlertJournal.

constexpr uint8_t HOME_ACTION_PIN = SOS_PIN;  // GPIO33: short press confirms request, 2s hold cancels.

SemaphoreHandle_t sensorMutex = nullptr;
SemaphoreHandle_t homeMutex = nullptr;
TaskHandle_t homeIoHandle = nullptr;

std::atomic<bool> homeCaptureAbort{false};
std::atomic<bool> homeCapturingActive{false};
std::atomic<bool> homeStorageReady{false};
std::atomic<bool> homeLedTesting{false};
std::atomic<bool> homeNetOnline{false};
std::atomic<uint8_t> homeNetStage{0};  // 0=wifi_wait, 1=ntp_wait, 2=mqtt_wait, 3=online
std::atomic<uint32_t> homeLedTestStarted{0};
std::atomic<uint32_t> homeCueWord{0};
std::atomic<uint32_t> homeDoneLatchUntilMs{0};
std::atomic<uint8_t> homeRawPendingCount{0};

Preferences homePrefs;
// Accessed only at startup or while homeMutex is held.
bool homeCacheFileReady = false;
char homeStatusScratch[HomeMeasure::MAX_STATUS_BYTES]{};
HomeMeasure::Controller homeCtrl;
String homeControlTopic, homeStatusTopic, homeStatusAckTopic;
bool homeUploadedInRam = false;
char homeLastUploadedSession[80]{};

struct HomeQueuedMsg {
  bool isDeviceStatus{false};
  char payload[HomeMeasure::MAX_STATUS_BYTES]{};
};

constexpr size_t HOME_OUTBOX_CAP = 12;
HomeQueuedMsg homeOutbox[HOME_OUTBOX_CAP]{};
size_t homeOutboxCount = 0;
uint32_t homeLastStatusRetryMs = 0;
uint32_t homeRetryIntervalMs = 2000;

inline void homeTriggerCue(HomeIndicator::CueKind kind) {
  homeCueWord.store(HomeIndicator::cueWord(millis(), kind));
}

inline const char* homeNetStageName(uint8_t stage) {
  switch (stage) {
    case 1: return "ntp_wait";
    case 2: return "mqtt_wait";
    case 3: return "online";
    default: return "wifi_wait";
  }
}

inline bool homeFlashSpaceOK() {
  if (!filesystemReady || flashProblem) return false;
  size_t total = LittleFS.totalBytes();
  size_t used = LittleFS.usedBytes();
  return total > used && (total - used) >= (sizeof(session) + 16384UL);
}

inline void writeHomeLed(uint8_t pin, bool on, uint8_t activeLevel) {
  digitalWrite(pin, on ? activeLevel : !activeLevel);
}

inline int64_t homeEpochNow(bool& synced) {
  time_t t = time(nullptr);
  synced = (t >= HomeMeasure::MIN_TRUSTED_EPOCH_S && t <= HomeMeasure::MAX_EPOCH_S);
  return int64_t(t);
}

inline bool persistHomeState(bool writeFence, bool writeManifest, bool writeCache) {
  if (!homeStorageReady.load()) return false;
  auto putBlob = [](const char* key, const void* value, size_t bytes) {
    const size_t written = homePrefs.putBytes(key, value, bytes);
    if (written != bytes) {
      Serial.printf("HOME NVS WRITE ERROR: key=%s written=%u expected=%u free_entries=%u\n",
                    key, unsigned(written), unsigned(bytes), unsigned(homePrefs.freeEntries()));
    }
    return written == bytes;
  };
  bool ok = true;
  if (writeFence) {
    HomeMeasure::finalizeFence(homeCtrl.fence);
    ok = putBlob("fence_v1", &homeCtrl.fence, sizeof(homeCtrl.fence)) && ok;
  }
  if (writeManifest) {
    HomeMeasure::finalizeManifest(homeCtrl.manifest);
    ok = putBlob("manifest_v1", &homeCtrl.manifest, sizeof(homeCtrl.manifest)) && ok;
  }
  if (writeCache) {
    HomeMeasure::finalizeCommandCache(homeCtrl.cache);
    if (!filesystemReady || !HomeCacheFile::save(LittleFS, homeCtrl.cache)) {
      Serial.println("HOME CACHE FILE ERROR: khong commit duoc cache; giu ban cu.");
      ok = false;
    } else if (!homeCacheFileReady) {
      // Durable marker forbids falling back to a stale legacy NVS copy if the
      // authoritative file ever disappears. Keep all old NVS data untouched.
      homeCacheFileReady = homePrefs.getBool("cache_fs_v1", false) ||
                           homePrefs.putBool("cache_fs_v1", true) == 1;
      ok = homeCacheFileReady && ok;
    }
  }
  if (!ok) {
    homeCtrl.storageFault = true;
    Serial.println("HOME STORAGE ERROR: khong luu duoc trang thai; giu du lieu cu.");
  }
  return ok;
}

inline void enqueueHomePayload(const char* payload, bool isDeviceStatus) {
  if (homeOutboxCount < HOME_OUTBOX_CAP) {
    homeOutbox[homeOutboxCount].isDeviceStatus = isDeviceStatus;
    snprintf(homeOutbox[homeOutboxCount].payload, sizeof(homeOutbox[0].payload), "%s", payload);
    ++homeOutboxCount;
    return;
  }
  // Queue full: replace tail only for device_status; manifest.lastStatus still retries safely.
  if (!isDeviceStatus) return;
  homeOutbox[HOME_OUTBOX_CAP - 1].isDeviceStatus = true;
  snprintf(homeOutbox[HOME_OUTBOX_CAP - 1].payload, sizeof(homeOutbox[0].payload), "%s", payload);
}

inline void queueHomeStatusMsg(HomeMeasure::StatusMessage& status) {
  // All callers hold homeMutex. Avoid a second 1.5 KiB buffer on home_io stack.
  if (HomeMeasure::finalizeAndSerializeStatus(status, homeStatusScratch, sizeof(homeStatusScratch))) {
    enqueueHomePayload(homeStatusScratch, false);
    homeLastStatusRetryMs = millis();
    homeRetryIntervalMs = 2000;
  }
}

inline void queueHomeDeviceStatusMsg(const HomeMeasure::DeviceStatus& ds) {
  char buf[HomeMeasure::MAX_DEVICE_STATUS_BYTES];
  if (HomeMeasure::serializeDeviceStatus(ds, buf, sizeof(buf))) {
    enqueueHomePayload(buf, true);
  }
}

inline void loadHomeControlState() {
  homeControlTopic = String("iot/") + DEVICE_ID + "/measurement_control";
  homeStatusTopic = String("iot/") + DEVICE_ID + "/measurement_status";
  homeStatusAckTopic = String("iot/") + DEVICE_ID + "/measurement_status_ack";

  char bootId[38];
  snprintf(bootId, sizeof(bootId), "boot_%08lx%08lx%08lx%08lx",
           (unsigned long)esp_random(), (unsigned long)esp_random(),
           (unsigned long)esp_random(), (unsigned long)esp_random());
  homeCtrl.initFresh(DEVICE_ID, bootId);

  if (!homePrefs.begin("slab-home", false)) {
    homeCtrl.storageFault = true;
    Serial.println("HOME NVS ERROR: cannot open slab-home namespace.");
    return;
  }
  homeStorageReady = true;

  if (!homePrefs.isKey("fence_v1")) {
    if (!persistHomeState(true, false, false)) return;
  } else {
    HomeMeasure::FenceJournal fj{};
    if (homePrefs.getBytesLength("fence_v1") != sizeof(fj) ||
        homePrefs.getBytes("fence_v1", &fj, sizeof(fj)) != sizeof(fj) ||
        !HomeMeasure::validateFence(fj)) {
      homeCtrl.storageFault = true;
      Serial.println("HOME FENCE ERROR: fence_v1 CRC/schema sai; giu nguyen NVS.");
      return;
    }
    homeCtrl.fence = fj;
  }

  if (!homePrefs.isKey("manifest_v1")) {
    if (!persistHomeState(false, true, false)) return;
  } else {
    HomeMeasure::Manifest mf{};
    if (homePrefs.getBytesLength("manifest_v1") != sizeof(mf) ||
        homePrefs.getBytes("manifest_v1", &mf, sizeof(mf)) != sizeof(mf) ||
        !HomeMeasure::validateManifest(mf)) {
      homeCtrl.storageFault = true;
      Serial.println("HOME MANIFEST ERROR: manifest_v1 CRC/schema sai; giu nguyen NVS.");
      return;
    }
    homeCtrl.manifest = mf;
  }

  {
    // The full cache exceeds the loop task's stack once the caller/NVS frames
    // are included. Keep a temporary on the heap and validate before replacing
    // the live cache. Never erase existing NVS on allocation/read failure.
    std::unique_ptr<HomeMeasure::CommandCache> cc(new (std::nothrow) HomeMeasure::CommandCache{});
    if (!cc) {
      homeCtrl.storageFault = true;
      Serial.println("HOME CACHE ERROR: khong du RAM doc cache; giu nguyen NVS.");
      return;
    }
    const int fileState = filesystemReady ? HomeCacheFile::load(LittleFS, *cc) : -1;
    if (fileState < 0 || (!fileState && homePrefs.getBool("cache_fs_v1", false))) {
      homeCtrl.storageFault = true;
      Serial.println("HOME CACHE FILE ERROR: thieu/hong cache da commit; giu du lieu.");
      return;
    }
    if (fileState > 0) {
      homeCtrl.cache = *cc;
      homeCacheFileReady = homePrefs.getBool("cache_fs_v1", false) ||
                           homePrefs.putBool("cache_fs_v1", true) == 1;
      if (!homeCacheFileReady) { homeCtrl.storageFault = true; return; }
    } else if (homePrefs.isKey("cache_v1")) {
    const size_t storedBytes = homePrefs.getBytesLength("cache_v1");
    std::unique_ptr<uint8_t[]> packed(storedBytes && storedBytes <= HomeCacheStorage::MAX_BYTES ?
                                    new (std::nothrow) uint8_t[storedBytes] : nullptr);
    if (!packed || homePrefs.getBytes("cache_v1", packed.get(), storedBytes) != storedBytes ||
        !HomeCacheStorage::decode(packed.get(), storedBytes, *cc)) {
      // Cache corruption does not reset fence; report fault cleanly.
      homeCtrl.storageFault = true;
      Serial.println("HOME CACHE ERROR: cache_v1 CRC sai; giu nguyen NVS.");
      return;
    }
    homeCtrl.cache = *cc;
    if (!persistHomeState(false, false, true)) return;
    Serial.println("HOME CACHE: migrated NVS -> LittleFS; giu nguyen NVS cu.");
    } else {
      if (!persistHomeState(false, false, true)) return;
    }
  }
  Serial.printf("HOME STATE: boot=%s last_fence=%ld active=%d phase=%s\n",
                homeCtrl.bootId, (long)homeCtrl.fence.lastFence,
                int(homeCtrl.manifest.active), HomeMeasure::phaseName(homeCtrl.manifest.phase));
}

inline void homeRecoverAfterBoot(const Pair* readyPairs, uint16_t readyCount, uint16_t readyRate) {
  xSemaphoreTake(homeMutex, portMAX_DELAY);
  bool synced = false;
  int64_t nowS = homeEpochNow(synced);
  HomeMeasure::Manifest prevMf = homeCtrl.manifest;
  if (homeCtrl.recoverAfterBoot(readyPairs, readyCount, readyRate, nowS, synced, millis())) {
    if (persistHomeState(false, true, false)) {
      queueHomeStatusMsg(homeCtrl.manifest.lastStatus);
    } else {
      homeCtrl.manifest = prevMf;
    }
  }
  xSemaphoreGive(homeMutex);
}

inline void receiveHomeControl(const byte* bytes, unsigned int length) {
  HomeMeasure::Command cmd{};
  if (!HomeMeasure::JsonWire::parseCommand(reinterpret_cast<const char*>(bytes), length, DEVICE_ID, cmd)) {
    Serial.println("HOME CONTROL REJECTED: bad JSON or schema.");
    return;
  }
  xSemaphoreTake(homeMutex, portMAX_DELAY);
  bool synced = false;
  int64_t nowS = homeEpochNow(synced);
  uint8_t backlog = homeRawPendingCount.load();
  bool flashOK = homeFlashSpaceOK();
  HomeMeasure::StateBackup backup{};
  auto out = homeCtrl.handleCommand(
      cmd, nowS, synced, millis(), measurementSensorsOK, flashOK,
      backlog, esp_random(), esp_random(), &backup);
  if (out.conflict) {
    Serial.printf("HOME CONTROL CONFLICT: cmd=%s conflicts=%lu (giu nguyen cache/manifest).\n",
                  cmd.commandId, (unsigned long)homeCtrl.conflictCount);
    xSemaphoreGive(homeMutex);
    return;
  }
  if (out.cacheFull) {
    Serial.printf("HOME CACHE FULL: tu choi cmd=%s, giu nguyen cac lenh con han.\n", cmd.commandId);
  }
  bool needFence = !out.duplicate && cmd.type == HomeMeasure::CommandType::START && out.accepted;
  bool needManifest = !out.duplicate && cmd.type != HomeMeasure::CommandType::QUERY && out.accepted;
  bool needCache = !out.duplicate && !out.cacheFull && (out.emitStatus || out.emitDeviceStatus);
  bool persisted = true;
  if (needFence || needManifest || needCache) {
    persisted = persistHomeState(needFence, needManifest, needCache);
    if (!persisted) {
      homeCtrl.rollbackCommand(backup);
      Serial.println("HOME NVS ROLLBACK: giu nguyen fence/manifest/cache cu khi ghi NVS loi.");
    }
  }
  if (persisted) {
    if (out.abortCapture) {
      homeCapturingActive = false;
      homeCaptureAbort = true;
    }
    if (out.emitDeviceStatus) queueHomeDeviceStatusMsg(out.deviceStatus);
    if (out.emitStatus) {
      queueHomeStatusMsg(out.status);
      if (cmd.type == HomeMeasure::CommandType::START && out.accepted && !out.duplicate) {
        HomeMeasure::StatusMessage waitMsg{};
        HomeMeasure::Manifest prevMf = homeCtrl.manifest;
        if (homeCtrl.enterWaitingConfirmation(nowS, synced, millis(), waitMsg)) {
          if (persistHomeState(false, true, false)) {
            queueHomeStatusMsg(waitMsg);
            homeTriggerCue(HomeIndicator::CueKind::REQUEST_ARRIVED);
            Serial.printf("HOME TRANSITION: phase=waiting_confirmation req=%s ses=%s rev=%ld -> bam ngan GPIO33 trong %llds.\n",
                          homeCtrl.manifest.requestId, homeCtrl.manifest.sessionId,
                          long(waitMsg.revision), (long long)HomeMeasure::CONFIRM_BUDGET_S);
          } else {
            homeCtrl.manifest = prevMf;
          }
        }
      } else if (!out.duplicate && out.status.state == HomeMeasure::Phase::CANCELLED) {
        homeTriggerCue(HomeIndicator::CueKind::ERROR_OR_CANCEL);
        Serial.printf("HOME TRANSITION: phase=cancelled req=%s reason=%s rev=%ld.\n",
                      out.status.requestId, out.status.reason, long(out.status.revision));
      } else if (!out.duplicate && out.status.state == HomeMeasure::Phase::REJECTED) {
        homeTriggerCue(HomeIndicator::CueKind::ERROR_OR_CANCEL);
        Serial.printf("HOME REJECTED: req=%s reason=%s (sensors=%d flash=%d backlog=%u).\n",
                      out.status.requestId, out.status.reason,
                      int(measurementSensorsOK), int(flashOK), unsigned(backlog));
      }
    }
  }
  xSemaphoreGive(homeMutex);
}

inline void receiveHomeStatusAck(const byte* bytes, unsigned int length) {
  HomeMeasure::StatusAck ack{};
  if (!HomeMeasure::JsonWire::parseStatusAck(reinterpret_cast<const char*>(bytes), length, DEVICE_ID, ack)) {
    Serial.println("HOME ACK REJECTED: bad schema.");
    return;
  }
  char ackReq[37];
  snprintf(ackReq, sizeof(ackReq), "%s", ack.requestId);
  long ackRev = long(ack.revision);
  bool ackFinal = ack.finalized;
  xSemaphoreTake(homeMutex, portMAX_DELAY);
  bool wasComplete = homeCtrl.manifest.active && homeCtrl.manifest.phase == HomeMeasure::Phase::COMPLETE;
  bool rawStillOnFlash = homeRawPendingCount.load() > 0;
  HomeMeasure::Manifest prevMf = homeCtrl.manifest;
  bool applied = homeCtrl.handleStatusAck(ack, rawStillOnFlash);
  if (applied) {
    if (persistHomeState(false, true, false)) {
      bool isFinalized = ackFinal && (!homeCtrl.manifest.active || homeCtrl.manifest.terminalAcked);
      if (isFinalized && wasComplete) {
        homeDoneLatchUntilMs.store(millis() + 2000UL);
        homeTriggerCue(HomeIndicator::CueKind::FINALIZED);
      }
      Serial.printf("HOME STATUS ACK: req=%s rev=%ld finalized=%d pending_raw=%d\n",
                    ackReq, ackRev, int(ackFinal), int(rawStillOnFlash));
    } else {
      homeCtrl.manifest = prevMf;
    }
  }
  xSemaphoreGive(homeMutex);
}

inline void flushHomeOutgoing() {
  // Caller holds mqttMutex. Do not dequeue if offline or publish returns false.
  if (!mqtt.connected()) return;

  char payload[HomeMeasure::MAX_STATUS_BYTES]{};
  bool fromOutbox = false;

  xSemaphoreTake(homeMutex, portMAX_DELAY);
  if (homeOutboxCount > 0) {
    snprintf(payload, sizeof(payload), "%s", homeOutbox[0].payload);
    fromOutbox = true;
  } else if (homeCtrl.manifest.active &&
             (!homeCtrl.manifest.lastStatusSaved ||
              (HomeMeasure::isTerminalPhase(homeCtrl.manifest.phase) && !homeCtrl.manifest.terminalAcked))) {
    uint32_t nowMs = millis();
    uint32_t interval = homeCtrl.manifest.lastStatusSaved ? 10000UL : homeRetryIntervalMs;
    if (!homeLastStatusRetryMs || nowMs - homeLastStatusRetryMs >= interval) {
      homeLastStatusRetryMs = nowMs;
      if (homeRetryIntervalMs < 10000) {
        homeRetryIntervalMs = homeRetryIntervalMs * 2;
        if (homeRetryIntervalMs > 10000) homeRetryIntervalMs = 10000;
      }
      HomeMeasure::finalizeAndSerializeStatus(homeCtrl.manifest.lastStatus, payload, sizeof(payload));
    }
  }
  xSemaphoreGive(homeMutex);

  if (payload[0] && mqtt.publish(homeStatusTopic.c_str(), payload, false) && fromOutbox) {
    xSemaphoreTake(homeMutex, portMAX_DELAY);
    if (homeOutboxCount > 0 && strcmp(homeOutbox[0].payload, payload) == 0) {
      for (size_t i = 0; i + 1 < homeOutboxCount; ++i) {
        homeOutbox[i] = homeOutbox[i + 1];
      }
      --homeOutboxCount;
    }
    xSemaphoreGive(homeMutex);
  }
}

inline void homeIoTask(void*) {
  bool stablePressed = false, rawPrevious = false, holdDone = false;
  uint32_t changed = millis(), pressedAt = 0, lastLog = 0;
  int previousTestStep = -1;
  TickType_t tick = xTaskGetTickCount();
  for (;;) {
    uint32_t now = millis();
    bool pressed = digitalRead(HOME_ACTION_PIN) == LOW;
    if (pressed != rawPrevious) {
      rawPrevious = pressed;
      changed = now;
    }
    if (now - changed >= 30 && pressed != stablePressed) {
      stablePressed = pressed;
      if (pressed) {
        pressedAt = now;
        holdDone = false;
      } else if (!holdDone && now - pressedAt >= 30) {
        xSemaphoreTake(homeMutex, portMAX_DELAY);
        bool synced = false;
        int64_t nowS = homeEpochNow(synced);
        HomeMeasure::StatusMessage msg{};
        HomeMeasure::Manifest prevMf = homeCtrl.manifest;
        if (homeCtrl.confirmButton(nowS, synced, now, msg)) {
          if (persistHomeState(false, true, false)) {
            queueHomeStatusMsg(msg);
            homeTriggerCue(HomeIndicator::CueKind::CONFIRMED);
            Serial.printf("HOME TRANSITION: phase=waiting_contact req=%s ses=%s rev=%ld -> dat ngon tay trong %llds.\n",
                          msg.requestId, msg.sessionId, long(msg.revision),
                          (long long)HomeMeasure::SEARCH_BUDGET_S);
          } else {
            homeCtrl.manifest = prevMf;
          }
        } else {
          Serial.printf("HOME BUTTON: bo qua bam ngan (phase=%s).\n",
                        HomeMeasure::phaseName(homeCtrl.manifest.active ? homeCtrl.manifest.phase : HomeMeasure::Phase::IDLE));
        }
        xSemaphoreGive(homeMutex);
      }
    }
    if (stablePressed && !holdDone && now - pressedAt >= CANCEL_HOLD_MS) {
      holdDone = true;
      xSemaphoreTake(homeMutex, portMAX_DELAY);
      bool synced = false;
      int64_t nowS = homeEpochNow(synced);
      HomeMeasure::StatusMessage msg{};
      HomeMeasure::Manifest prevMf = homeCtrl.manifest;
      if (homeCtrl.cancelButton(nowS, synced, now, msg)) {
        if (persistHomeState(false, true, false)) {
          homeCapturingActive = false;
          homeCaptureAbort = true;
          queueHomeStatusMsg(msg);
          homeTriggerCue(HomeIndicator::CueKind::ERROR_OR_CANCEL);
          Serial.printf("HOME TRANSITION: phase=cancelled req=%s reason=cancelled_on_device rev=%ld raw_kept=%d.\n",
                        msg.requestId, long(msg.revision), int(msg.sampleCount == SESSION_PAIRS));
        } else {
          homeCtrl.manifest = prevMf;
        }
      } else {
        Serial.println("HOME BUTTON: giu nut 2s khong co hieu luc (khong co luot dang chay).");
      }
      xSemaphoreGive(homeMutex);
    }

    xSemaphoreTake(homeMutex, portMAX_DELAY);
    bool isActive = homeCtrl.manifest.active != 0;
    HomeMeasure::Phase phase = isActive ? homeCtrl.manifest.phase : HomeMeasure::Phase::IDLE;
    bool terminalAcked = isActive ? (homeCtrl.manifest.terminalAcked != 0) : false;
    bool fault = homeCtrl.storageFault || flashProblem;
    xSemaphoreGive(homeMutex);

    bool sending = sound.load() == SoundMode::WAITING ||
                   (homeRawPendingCount.load() > 0 && phase != HomeMeasure::Phase::COMPLETE && !fault &&
                    phase != HomeMeasure::Phase::CANCELLED && phase != HomeMeasure::Phase::FAILED);
    uint32_t latchUntil = homeDoneLatchUntilMs.load();
    bool doneLatchActive = latchUntil != 0 && int32_t(latchUntil - now) > 0;
    if (latchUntil != 0 && !doneLatchActive) {
      homeDoneLatchUntilMs.store(0);
    }

    HomeIndicator::LedState led = HomeIndicator::evaluateLed(
        phase, fault, terminalAcked, sending, homeCapturingActive.load(),
        measurementSensorsOK, homeNetOnline.load(), doneLatchActive, now);
    bool redOn = led.red, greenOn = led.green, blueOn = led.blue;

    if (homeLedTesting.load()) {
      uint32_t step = (now - homeLedTestStarted.load()) / 1000;
      if (step < 5) {
        redOn = (step == 1);
        greenOn = (step == 2);
        blueOn = (step == 3);
        if (int(step) != previousTestStep) {
          previousTestStep = int(step);
          Serial.printf("LED_TEST step=%lu RED26=%d GREEN27=%d BLUE32=%d\n",
                        (unsigned long)step, redOn, greenOn, blueOn);
        }
      } else {
        homeLedTesting = false;
        previousTestStep = -1;
      }
    } else {
      previousTestStep = -1;
    }

    writeHomeLed(LED_RED_PIN, redOn, LED_RED_ON_LEVEL);
    writeHomeLed(LED_GREEN_PIN, greenOn, LED_GREEN_ON_LEVEL);
    writeHomeLed(LED_BLUE_PIN, blueOn, LED_BLUE_ON_LEVEL);

    uint32_t cue = homeCueWord.load();
    uint32_t cueNow = millis();
    bool cueOn = false;
    if (cue != 0) {
      uint32_t elapsed = HomeIndicator::cueElapsed(cueNow, cue);
      if (elapsed >= HomeIndicator::CUE_DURATION_MS) {
        homeCueWord.compare_exchange_strong(cue, 0);
      } else {
        cueOn = HomeIndicator::buzzerForCue(HomeIndicator::cueKindOf(cue), elapsed);
      }
    }

    uint32_t reminder = reminderSound.load();
    uint32_t reminderNow = millis();
    if ((reminder & Reminder::SOUND_ACTIVE) && Reminder::soundElapsed(reminderNow, reminder) >= 10000UL) {
      reminderSound.compare_exchange_strong(reminder, 0);
    }
    bool reminderOn = (reminder & Reminder::SOUND_ACTIVE) && Reminder::buzzerOn(
        Reminder::soundElapsed(reminderNow, reminder), bool(reminder & Reminder::SOUND_MISSED), 0);
    buzzerWrite(cueOn || reminderOn);

    if (now - lastLog >= 5000) {
      lastLog = now;
      Serial.printf("HOME STATUS: net=%s sensors=%d flash=%d phase=%s led=%s R=%d G=%d B=%d raw_pending=%u io_stack_min=%u\n",
                    homeNetStageName(homeNetStage.load()), int(measurementSensorsOK), int(!fault),
                    HomeMeasure::phaseName(phase), led.pattern, redOn, greenOn, blueOn,
                    unsigned(homeRawPendingCount.load()), unsigned(uxTaskGetStackHighWaterMark(nullptr)));
    }
    vTaskDelayUntil(&tick, pdMS_TO_TICKS(10));
  }
}

inline void startHomeIo() {
  sensorMutex = xSemaphoreCreateMutex();
  homeMutex = xSemaphoreCreateMutex();
  pinMode(LED_RED_PIN, OUTPUT);
  writeHomeLed(LED_RED_PIN, false, LED_RED_ON_LEVEL);
  pinMode(LED_GREEN_PIN, OUTPUT);
  writeHomeLed(LED_GREEN_PIN, false, LED_GREEN_ON_LEVEL);
  pinMode(LED_BLUE_PIN, OUTPUT);
  writeHomeLed(LED_BLUE_PIN, false, LED_BLUE_ON_LEVEL);
  pinMode(HOME_ACTION_PIN, INPUT_PULLUP);
  if (!sensorMutex || !homeMutex) {
    Serial.println("ERROR: home mutex resources");
    while (true) delay(1000);
  }
  loadHomeControlState();
  if (xTaskCreatePinnedToCore(homeIoTask, "home_io", 12288, nullptr, 2, &homeIoHandle, 1) != pdPASS) {
    Serial.println("ERROR: home IO task");
    while (true) delay(1000);
  }
}

inline void serialHome() {
  static String command;
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') {
      command.trim();
      if (command == "LED_TEST") {
        homeLedTestStarted = millis();
        homeLedTesting = true;
        Serial.println("LED_TEST: ALL_OFF -> RED26 -> GREEN27 -> BLUE32 -> ALL_OFF");
      } else if (command.startsWith("TIME ")) {
        const char* text = command.c_str() + 5;
        char* end = nullptr;
        errno = 0;
        long long epoch = strtoll(text, &end, 10);
        if (!errno && end != text && *end == '\0' && epoch >= 1700000000LL && epoch <= 4102444800LL) {
          timeval clockValue{};
          clockValue.tv_sec = epoch;
          if (!settimeofday(&clockValue, nullptr)) Serial.printf("TIME SET manually: %lld\n", epoch);
          else Serial.println("TIME SET failed");
        } else {
          Serial.println("TIME invalid: use TIME <Unix seconds>.");
        }
      } else if (command == "STATUS") {
        xSemaphoreTake(homeMutex, portMAX_DELAY);
        Serial.printf("HOME: net=%s boot=%s fence=%ld active=%d phase=%s req=%s ses=%s rev=%ld raw_pending=%u conflicts=%lu sensors=%d flash=%d\n",
                      homeNetStageName(homeNetStage.load()),
                      homeCtrl.bootId, (long)homeCtrl.fence.lastFence,
                      int(homeCtrl.manifest.active), HomeMeasure::phaseName(homeCtrl.manifest.phase),
                      homeCtrl.manifest.requestId, homeCtrl.manifest.sessionId,
                      long(homeCtrl.manifest.revision), unsigned(homeRawPendingCount.load()),
                      (unsigned long)homeCtrl.conflictCount,
                      int(measurementSensorsOK), int(!homeCtrl.storageFault && !flashProblem));
        xSemaphoreGive(homeMutex);
      } else if (command == "HELP") {
        Serial.println("HOME CMD: STATUS | LED_TEST | TIME <Unix seconds>");
      }
      command = "";
    } else if (command.length() < 32) {
      command += c;
    }
  }
}

inline bool homeWaitingForCapture(char outSessionId[80]) {
  xSemaphoreTake(homeMutex, portMAX_DELAY);
  bool ready = homeCtrl.manifest.active &&
               !homeCtrl.storageFault &&
               !homeCtrl.manifest.rawCommitted &&
               (homeCtrl.manifest.phase == HomeMeasure::Phase::WAITING_CONTACT ||
                homeCtrl.manifest.phase == HomeMeasure::Phase::ACQUIRING);
  if (ready && outSessionId) {
    snprintf(outSessionId, 80, "%s", homeCtrl.manifest.sessionId);
  }
  xSemaphoreGive(homeMutex);
  return ready;
}

inline bool homeNotifyAcquiring() {
  xSemaphoreTake(homeMutex, portMAX_DELAY);
  bool synced = false;
  int64_t nowS = homeEpochNow(synced);
  HomeMeasure::StatusMessage msg{};
  bool acquired = homeCtrl.manifest.active && !homeCtrl.storageFault &&
                  homeCtrl.manifest.phase == HomeMeasure::Phase::ACQUIRING;
  if (homeCtrl.manifest.active && homeCtrl.manifest.phase == HomeMeasure::Phase::WAITING_CONTACT) {
    HomeMeasure::Manifest prevMf = homeCtrl.manifest;
    if (homeCtrl.startAcquiring(nowS, synced, millis(), msg)) {
      if (persistHomeState(false, true, false)) {
        acquired = true;
        queueHomeStatusMsg(msg);
        Serial.printf("HOME TRANSITION: phase=acquiring req=%s ses=%s rev=%ld -> giu yen ngon tay 15 giay.\n",
                      msg.requestId, msg.sessionId, long(msg.revision));
      } else {
        homeCtrl.manifest = prevMf;
        homeCapturingActive = false;
      }
    }
  }
  homeCapturingActive = acquired;
  xSemaphoreGive(homeMutex);
  return acquired;
}

inline void homeCheckCaptureTimeouts() {
  xSemaphoreTake(homeMutex, portMAX_DELAY);
  bool synced = false;
  int64_t nowS = homeEpochNow(synced);
  HomeMeasure::StatusMessage msg{};
  HomeMeasure::Manifest prevMf = homeCtrl.manifest;
  if (homeCtrl.checkTimeouts(nowS, synced, millis(), msg)) {
    if (persistHomeState(false, true, false)) {
      homeCapturingActive = false;
      homeCaptureAbort = true;
      queueHomeStatusMsg(msg);
      homeTriggerCue(HomeIndicator::CueKind::ERROR_OR_CANCEL);
      Serial.printf("HOME TRANSITION: phase=failed req=%s reason=%s rev=%ld.\n",
                    msg.requestId, msg.reason, long(msg.revision));
    } else {
      homeCtrl.manifest = prevMf;
    }
  }
  xSemaphoreGive(homeMutex);
}

inline bool homeCommitRawSamples(const Pair* pairs, uint16_t count, uint16_t rate) {
  homeCapturingActive = false;
  xSemaphoreTake(homeMutex, portMAX_DELAY);
  bool synced = false;
  int64_t nowS = homeEpochNow(synced);
  HomeMeasure::StatusMessage msg{};
  HomeMeasure::Manifest prevMf = homeCtrl.manifest;
  bool ok = homeCtrl.commitRawSamples(pairs, count, rate, nowS, synced, millis(), msg);
  if (ok) {
    ok = persistHomeState(false, true, false);
    if (ok) {
      queueHomeStatusMsg(msg);
      homeTriggerCue(HomeIndicator::CueKind::CAPTURE_DONE);
      Serial.printf("HOME TRANSITION: phase=uploading req=%s ses=%s rev=%ld -> xong 15s (nhac tay ra), dang gui server.\n",
                    msg.requestId, msg.sessionId, long(msg.revision));
    } else {
      homeCtrl.manifest = prevMf;
    }
  }
  xSemaphoreGive(homeMutex);
  return ok;
}

inline void homeNotifyRawUploaded(const char* sessionId) {
  homeUploadedInRam = true;
  snprintf(homeLastUploadedSession, sizeof(homeLastUploadedSession), "%s", sessionId);
  xSemaphoreTake(homeMutex, portMAX_DELAY);
  if (homeCtrl.manifest.active && strcmp(homeCtrl.manifest.sessionId, sessionId) == 0) {
    HomeMeasure::Manifest prevMf = homeCtrl.manifest;
    if (homeCtrl.manifest.phase == HomeMeasure::Phase::UPLOADING) {
      bool synced = false;
      int64_t nowS = homeEpochNow(synced);
      HomeMeasure::StatusMessage msg{};
      if (homeCtrl.markRawUploaded(nowS, synced, millis(), msg)) {
        if (persistHomeState(false, true, false)) {
          queueHomeStatusMsg(msg);
          Serial.printf("HOME TRANSITION: phase=complete req=%s ses=%s rev=%ld -> cho finalized=true.\n",
                        msg.requestId, msg.sessionId, long(msg.revision));
        } else {
          homeCtrl.manifest = prevMf;
        }
      }
    } else if (!homeCtrl.manifest.rawUploaded) {
      HomeMeasure::StatusMessage unused{};
      homeCtrl.markRawUploaded(0, false, millis(), unused);
      if (!persistHomeState(false, true, false)) {
        homeCtrl.manifest = prevMf;
      }
    }
  }
  xSemaphoreGive(homeMutex);
}

inline bool homeCanDeleteRaw(const char* sessionId) {
  xSemaphoreTake(homeMutex, portMAX_DELAY);
  bool allow = homeCtrl.canDeleteRaw(sessionId);
  xSemaphoreGive(homeMutex);
  return allow;
}

inline void homeNotifyRawDeleted(const char* sessionId) {
  if (strcmp(homeLastUploadedSession, sessionId) == 0) {
    homeUploadedInRam = false;
    homeLastUploadedSession[0] = '\0';
  }
  xSemaphoreTake(homeMutex, portMAX_DELAY);
  HomeMeasure::Manifest prevMf = homeCtrl.manifest;
  homeCtrl.notifyRawDeleted(sessionId);
  if (!persistHomeState(false, true, false)) {
    homeCtrl.manifest = prevMf;
  }
  xSemaphoreGive(homeMutex);
}

inline void homeFailCapture(const char* reason) {
  homeCapturingActive = false;
  xSemaphoreTake(homeMutex, portMAX_DELAY);
  bool synced = false;
  int64_t nowS = homeEpochNow(synced);
  HomeMeasure::StatusMessage msg{};
  HomeMeasure::Manifest prevMf = homeCtrl.manifest;
  if (homeCtrl.failCapture(reason, nowS, synced, millis(), msg)) {
    if (persistHomeState(false, true, false)) {
      queueHomeStatusMsg(msg);
      homeTriggerCue(HomeIndicator::CueKind::ERROR_OR_CANCEL);
      Serial.printf("HOME TRANSITION: phase=failed req=%s reason=%s rev=%ld.\n",
                    msg.requestId, msg.reason, long(msg.revision));
    } else {
      homeCtrl.manifest = prevMf;
    }
  }
  xSemaphoreGive(homeMutex);
}

inline bool homeCanFinalizeDeleteInRam() {
  if (!homeUploadedInRam || !homeLastUploadedSession[0]) return false;
  xSemaphoreTake(homeMutex, portMAX_DELAY);
  bool allow = homeCtrl.canDeleteRaw(homeLastUploadedSession);
  xSemaphoreGive(homeMutex);
  return allow;
}

inline bool homeHasActiveManifestSession(char outSessionId[80]) {
  xSemaphoreTake(homeMutex, portMAX_DELAY);
  bool active = homeCtrl.manifest.active && homeCtrl.manifest.sessionId[0] != '\0';
  if (active && outSessionId) {
    snprintf(outSessionId, 80, "%s", homeCtrl.manifest.sessionId);
  }
  xSemaphoreGive(homeMutex);
  return active;
}

inline bool homeStorageFault() {
  xSemaphoreTake(homeMutex, portMAX_DELAY);
  bool fault = homeCtrl.storageFault;
  xSemaphoreGive(homeMutex);
  return fault;
}

inline void homeMarkStorageFault() {
  xSemaphoreTake(homeMutex, portMAX_DELAY);
  homeCtrl.storageFault = true;
  xSemaphoreGive(homeMutex);
}

inline bool homeVerifyRawBeforeUpload(const char* sessionId, const Pair* pairs, uint16_t count, uint16_t rate) {
  xSemaphoreTake(homeMutex, portMAX_DELAY);
  bool ok = homeCtrl.verifyReadySession(sessionId, pairs, count, rate);
  xSemaphoreGive(homeMutex);
  return ok;
}

inline void homeSnapshotForReport(HomeMeasure::Phase& phase, bool& active, bool& terminalAcked,
                                  bool& waitingFinalize, bool& storageFaultOut) {
  xSemaphoreTake(homeMutex, portMAX_DELAY);
  active = homeCtrl.manifest.active != 0;
  phase = active ? homeCtrl.manifest.phase : HomeMeasure::Phase::IDLE;
  terminalAcked = homeCtrl.manifest.terminalAcked != 0;
  waitingFinalize = active && HomeMeasure::isTerminalPhase(phase) && !terminalAcked;
  storageFaultOut = homeCtrl.storageFault;
  xSemaphoreGive(homeMutex);
}

inline bool homeAlreadyUploadedInSession(const char* sessionId) {
  if (!homeUploadedInRam || strcmp(homeLastUploadedSession, sessionId) != 0) return false;
  xSemaphoreTake(homeMutex, portMAX_DELAY);
  bool owned = homeCtrl.manifest.active && strcmp(homeCtrl.manifest.sessionId, sessionId) == 0;
  xSemaphoreGive(homeMutex);
  return owned;
}
