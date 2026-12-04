#include <cassert>
#include <atomic>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <deque>
#include <vector>
#include "BuildMode.h"
#undef FIRMWARE_MODE
#define FIRMWARE_MODE FIRMWARE_MODE_HOME_ASSESSMENT
#include "FirmwareTypes.h"
using std::isfinite;
uint64_t fakeUs = 1000000;
uint32_t micros() { return uint32_t(fakeUs); }
uint32_t millis() { return uint32_t(fakeUs / 1000); }
struct Hardware {
  bool stopped{true}, stickyOverflow{false};
  uint8_t wr{0}, rd{0}, overflow{0}; uint32_t seq{0};
  std::deque<Pair> fifo;
  void clear() { fifo.clear(); wr = rd = overflow = 0; }
} hw;
void advance(uint32_t us) {
  const uint64_t until = fakeUs + us;
  while (fakeUs / 10000 < until / 10000) {
    fakeUs = (fakeUs / 10000 + 1) * 10000;
    if (hw.stopped) continue;
    if (hw.fifo.size() == 32) { if (hw.overflow < 31) ++hw.overflow; continue; }
    ++hw.seq; hw.fifo.push_back({60000 + hw.seq, 70000 + hw.seq});
    hw.wr = (hw.wr + 1) & 31;
  }
  fakeUs = until;
}
struct FakeWire {
  std::vector<uint8_t> tx, rx; size_t pos{0}; uint8_t reg{0}; unsigned reads{0};
  bool nack{false};
  void beginTransmission(uint8_t) { tx.clear(); }
  void write(uint8_t b) { tx.push_back(b); }
  uint8_t endTransmission(bool = true) {
    if (nack) return 2;
    reg = tx.at(0);
    if (tx.size() > 1) {
      if (reg == 4) hw.wr = tx[1];
      if (reg == 5) hw.overflow = tx[1];
      if (reg == 6) { hw.rd = tx[1]; hw.fifo.clear(); }
    }
    return 0;
  }
  uint8_t requestFrom(uint8_t, uint8_t n) {
    ++reads; rx.clear(); pos = 0;
    if (reg == 7 && n == 6) {
      if (hw.fifo.empty()) return 0;
      const Pair p = hw.fifo.front(); hw.fifo.pop_front(); hw.rd = (hw.rd + 1) & 31;
      hw.overflow = 0;
      for (uint32_t v : {p.red, p.ir}) for (int shift : {16, 8, 0}) rx.push_back(uint8_t(v >> shift));
    } else {
      rx.push_back(reg == 4 ? hw.wr : reg == 5 ? (hw.stickyOverflow ? 31 : hw.overflow) :
                   reg == 6 ? hw.rd : reg == 9 ? (hw.stopped ? 0x83 : 3) : 0);
    }
    return uint8_t(rx.size());
  }
  int read() { return rx.at(pos++); }
  int available() { return int(rx.size() - pos); }
} Wire;
struct FakeMax {
  void shutDown() { hw.stopped = true; }
  void wakeUp() { hw.stopped = false; }
  void clearFIFO() { hw.clear(); }
} maxSensor;
struct FakeMlx { float readObjectTempC() { return 36; } float readAmbientTempC() { return 29; } } mlx;
struct FakeSerial {
  template <class... T> void printf(const char*, T...) {}
  template <class T> void print(T) {}
  template <class T> void println(T) {}
} Serial;
RawSession session{};
bool capturing = false, commitOK = true;
std::atomic<bool> homeCapturingActive{false}, homeCaptureAbort{false};
uint32_t contactSince=0, lastTemperatureMs=0, lastDrainUs=0, lastSampleMs=0, latestIR=0, lostEvents=0, attempts=0;
float objectTemp=36, ambientTemp=29;
const char* DEVICE_ID = "esp32-01";
constexpr uint8_t MAX_ADDRESS = 0x57;
constexpr uint32_t FINGER_THRESHOLD=50000, CONTACT_STABLE_MS=1000, MAX_DRAIN_GAP_US=100000;
bool homeWaitingForCapture(char* id) { if (id) strcpy(id, "esp32-01-fixed-session"); return true; }
bool homeNotifyAcquiring() {
  assert(hw.stopped); // Old sketch persisted while conversions were running.
  advance(350000); // Slow NVS/JSON transition must not poison the capture FIFO.
  homeCapturingActive = commitOK;
  return commitOK;
}
// INSERT_ACTUAL_SKETCH_FUNCTIONS

void fresh() {
  hw = {}; Wire.nack=false; fakeUs=1000000; session={}; capturing=false;
  contactSince=lostEvents=attempts=0; homeCapturingActive=false; homeCaptureAbort=false;
  ppgRestartPending=ppgIoFault=false; ppgRecoveryFailures=ppgWindowRestarts=0; commitOK=true;
  assert(restartHomePpg());
}
void tick() { advance(10000); lastTemperatureMs=millis(); drainFifo(); }
void startWindow() {
  for (unsigned i=0; i<150 && !capturing; ++i) tick();
  assert(capturing && session.pairCount == 0 && !ppgIoFault);
}
int main() {
  fresh(); startWindow();
  for (unsigned i=0; i<1500; ++i) tick();
  assert(session.pairCount==1500 && lostEvents==0);
  for (unsigned i=1; i<1500; ++i) {
    assert(session.pairs[i].red==session.pairs[i-1].red+1);
    assert(session.pairs[i].ir==session.pairs[i-1].ir+1);
  }
  fresh(); startWindow();
  advance(180000); drainFifo();
  assert(capturing && session.pairCount==18 && lostEvents==0);
  advance(400000); drainFifo();
  assert(!capturing && ppgRestartPending && lostEvents==1);
  const auto readsBefore = Wire.reads;
  for (int i=0; i<24; ++i) { advance(1000); drainFifo(); }
  assert(Wire.reads==readsBefore); // Backoff, not hundreds of resets per second.
  advance(1000); drainFifo();
  assert(!ppgRestartPending && !ppgIoFault);
  startWindow();
  assert(strcmp(session.sessionId,"esp32-01-fixed-session")==0);
  for (int i=0; i<1500; ++i) tick();
  assert(session.pairCount==1500);
  fresh(); hw.stickyOverflow=true;
  drainFifo();
  for (int i=0; i<300 && !ppgIoFault; ++i) { advance(1000); drainFifo(); }
  assert(ppgIoFault && ppgRecoveryFailures==3);
  fresh(); Wire.nack=true;
  drainFifo();
  for (int i=0; i<300 && !ppgIoFault; ++i) { advance(1000); drainFifo(); }
  assert(ppgIoFault && ppgRecoveryFailures==3 && lostEvents==1);
  fresh(); commitOK=false;
  for (int i=0; i<150 && !homeCaptureAbort; ++i) tick();
  assert(homeCaptureAbort && !capturing && hw.stopped && session.pairCount==0);
  std::puts("PASS: 1500 contiguous pairs, slow transition, bounded recovery, commit failure");
}
