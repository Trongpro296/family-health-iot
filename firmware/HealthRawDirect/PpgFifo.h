#pragma once
#include <cstdint>
#include <cstddef>

// Bus adapter owns the shared I2C mutex. Never reset pointers while sampling.
namespace PpgFifo {
struct Snapshot { uint8_t write=0,overflow=0,read=0; };
template<class Bus> bool snapshot(Bus& bus,Snapshot& state) {
  uint8_t bytes[3];
  if(!bus.read(0x04,bytes,3)) return false;
  state={uint8_t(bytes[0]&31),uint8_t(bytes[1]&31),uint8_t(bytes[2]&31)};
  return true;
}
template<class Bus> bool restart(Bus& bus,uint8_t red,uint8_t ir) {
  uint8_t mode=0;
  if(!bus.read(0x09,&mode,1) || (mode&7)!=3 || (mode&0x40)) return false;
  uint8_t stopped=mode|0x80;
  if(!bus.write(0x09,&stopped,1)) return false;
  bus.pause(); // let a conversion already in flight finish before pointer reset
  uint8_t confirmed=0;
  if(!bus.read(0x09,&confirmed,1) || confirmed!=stopped) return false;
  if(!bus.write(0x0C,&red,1) || !bus.write(0x0D,&ir,1)) return false;
  uint8_t drives[2];
  if(!bus.read(0x0C,drives,2) || drives[0]!=red || drives[1]!=ir) return false;
  const uint8_t zeros[3]={0,0,0};
  if(!bus.write(0x04,zeros,3)) return false;
  Snapshot state;
  if(!snapshot(bus,state)) return false;
  if(state.write || state.read || state.overflow) {
    // Some devices retain overflow until a full sample is popped. Discard it
    // while stopped, clear again, and verify; it never enters the raw buffer.
    uint8_t discarded[6];
    if(!bus.read(0x07,discarded,6) || !bus.write(0x04,zeros,3) || !snapshot(bus,state)) return false;
    if(state.write || state.read || state.overflow) return false;
  }
  uint8_t running=mode&~0x80;
  return bus.write(0x09,&running,1) && bus.read(0x09,&confirmed,1) && confirmed==running;
}
} // namespace PpgFifo
