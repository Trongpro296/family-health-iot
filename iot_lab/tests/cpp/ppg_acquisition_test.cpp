#include <cassert>
#include <cmath>
#include "PpgAcquisition.h"
#include "PpgFifo.h"

struct FakeBus {
  uint8_t registers[32]={};
  bool sticky=false, failed=false, unsafe=false, paused=false;
  bool ignoreStop=false,ignoreDrive=false,ignoreResume=false;
  int pops=0,operations=0;
  FakeBus() {registers[9]=3;registers[4]=12;registers[5]=31;registers[6]=8;}
  bool read(uint8_t reg,uint8_t* data,size_t size) {
    ++operations;if(failed) return false;
    if(reg==7 && size==6) {++pops;sticky=false;registers[5]=0;std::memset(data,0,size);return true;}
    for(size_t i=0;i<size;++i) data[i]=registers[reg+i];
    return true;
  }
  bool write(uint8_t reg,const uint8_t* data,size_t size) {
    ++operations;if(failed) return false;
    if((ignoreStop && reg==9 && (data[0]&0x80)) ||
       (ignoreResume && reg==9 && !(data[0]&0x80)) ||
       (ignoreDrive && (reg==12 || reg==13))) return true;
    if(reg==4 && !(registers[9]&0x80)) unsafe=true;
    for(size_t i=0;i<size;++i) if(!(sticky && reg+i==5)) registers[reg+i]=data[i];
    return true;
  }
  void pause() {paused=true;}
};

int main() {
  FakeBus bus;bus.sticky=true;
  assert(PpgFifo::restart(bus,84,88));
  assert(bus.paused && !bus.unsafe && bus.pops==1);
  assert(bus.registers[9]==3 && bus.registers[12]==84 && bus.registers[13]==88);
  PpgFifo::Snapshot snapshot;
  assert(PpgFifo::snapshot(bus,snapshot));
  assert(snapshot.write==0 && snapshot.read==0 && snapshot.overflow==0);
  FakeBus broken;broken.failed=true;
  assert(!PpgFifo::restart(broken,80,80));
  assert(broken.operations==1);
  FakeBus wrongMode;wrongMode.registers[9]=0;
  assert(!PpgFifo::restart(wrongMode,80,80));
  assert(wrongMode.operations==1);
  FakeBus noStop;noStop.ignoreStop=true;
  assert(!PpgFifo::restart(noStop,80,80));
  assert(!noStop.unsafe && noStop.registers[4]==12);
  FakeBus noDrive;noDrive.ignoreDrive=true;
  assert(!PpgFifo::restart(noDrive,80,80));
  FakeBus noResume;noResume.ignoreResume=true;
  assert(!PpgFifo::restart(noResume,80,80));
  assert(noResume.registers[9]&0x80);
  using namespace PpgAcquisition;
  assert(adjustedLed(80,250000,262143)==72);
  assert(adjustedLed(8,250000,262143)==8);
  assert(adjustedLed(80,30000,40000)==84);
  assert(adjustedLed(80,59000,61000)==84);
  assert(adjustedLed(100,30000,40000)==100);
  assert(adjustedLed(60,80000,100000)==60);
  assert(stableRange(80000,85000));
  assert(!stableRange(80000,160000));
  assert(!stableRange(190000,200000));
  assert(stableRange(35000,38000,MAX_LED));
  assert(!stableRange(6000,6500,MAX_LED));
  assert(!stableRange(20000,50000,MAX_LED));
  RawSession raw{};
  raw.pairCount=SESSION_PAIRS; raw.temperatureCount=3;
  raw.temperatures[0]={0,1000,35,28};
  raw.temperatures[1]={50,1500,36,29};
  raw.temperatures[2]={150,2500,37,30};
  for(int i=0;i<SESSION_PAIRS;++i) raw.pairs[i]={uint32_t(i),uint32_t(i+1)};
  for(int i=0;i<SESSION_BATCHES;++i) {raw.batchStartUs[i]=i*500000;raw.batchEndUs[i]=i*500000+490000;}
  slide(raw);
  assert(raw.pairCount==1400 && raw.pairs[0].red==100 && raw.pairs[1399].red==1499);
  assert(raw.batchStartUs[0]==1000000 && raw.batchEndUs[27]==14990000);
  assert(raw.temperatureCount==2 && raw.temperatures[0].sampleIndex==0);
  assert(raw.temperatures[0].readMs==1500 && raw.temperatures[1].sampleIndex==50);
  for(int i=0;i<SESSION_PAIRS;++i) {
    float wave=std::sin(2*3.14159265f*80/60*i/100);
    raw.pairs[i]={uint32_t(90000+1000*wave),uint32_t(100000+1400*wave)};
  }
  assert(screen(raw)>70 && screen(raw)<90);
  raw.pairs[500].ir=262143;
  assert(screen(raw)==0);
  for(auto& pair:raw.pairs) pair={90000,100000};
  assert(screen(raw)==0);
}
