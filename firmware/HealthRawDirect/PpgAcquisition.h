#pragma once
#include <cmath>
#include <cstdint>
#include <cstring>
#include "FirmwareTypes.h"

// Engineering screening only. The server applies the final pulse/oxygen checks.
namespace PpgAcquisition {
constexpr uint32_t SEARCH_MS = 60000;
constexpr uint32_t STABLE_MS = 3000;
constexpr uint32_t TARGET_LOW = 60000, TARGET_HIGH = 180000, CLIP = 262143;
constexpr uint8_t MIN_LED = 8, MAX_LED = 100;

inline uint8_t adjustedLed(uint8_t current, uint32_t minimum, uint32_t maximum) {
  if (maximum >= TARGET_HIGH && current > MIN_LED)
    return current > MIN_LED+8 ? current-8 : MIN_LED;
  if (minimum < TARGET_LOW && maximum < TARGET_HIGH && minimum > 5000 && current < MAX_LED)
    return current < MAX_LED-4 ? current+4 : MAX_LED;
  return current;
}

inline bool stableRange(uint32_t minimum, uint32_t maximum, uint8_t drive=0) {
  // Target DC is not a pulse-quality gate: a finger may remain below target
  // even at the allowed maximum drive. Let the server assess its actual PPG.
  const uint32_t floor=drive==MAX_LED ? 20000 : TARGET_LOW;
  return minimum >= floor && maximum < TARGET_HIGH && maximum-minimum <= maximum/7;
}

// Keep actual pairs, batch timestamps and temperature alignment when sliding 1 s.
inline void slide(RawSession& raw) {
  constexpr uint16_t drop=SAMPLE_HZ, batches=drop/PAIRS_PER_BATCH;
  std::memmove(raw.pairs,raw.pairs+drop,(SESSION_PAIRS-drop)*sizeof(Pair));
  std::memmove(raw.batchStartUs,raw.batchStartUs+batches,(SESSION_BATCHES-batches)*sizeof(uint32_t));
  std::memmove(raw.batchEndUs,raw.batchEndUs+batches,(SESSION_BATCHES-batches)*sizeof(uint32_t));
  Temperature first=raw.temperatures[0];
  for (uint16_t i=1;i<raw.temperatureCount;++i)
    if (raw.temperatures[i].sampleIndex<=drop) first=raw.temperatures[i];
  first.sampleIndex=0;
  uint16_t count=1;
  for (uint16_t i=0;i<raw.temperatureCount;++i) {
    if (raw.temperatures[i].sampleIndex>drop) {
      Temperature t=raw.temperatures[i]; t.sampleIndex-=drop;
      raw.temperatures[count++]=t;
    }
  }
  raw.temperatures[0]=first; raw.temperatureCount=count;
  raw.pairCount=SESSION_PAIRS-drop;
  raw.createdMs+=1000;
}

inline float screen(const RawSession& raw) {
  constexpr int n=SESSION_PAIRS/4;
  float ir[n],red[n],x[n],y[n];
  for(int i=0;i<n;++i) {
    ir[i]=red[i]=0;
    for(int j=0;j<4;++j) {
      const Pair& p=raw.pairs[4*i+j];
      if (!p.ir || !p.red || p.ir>=CLIP || p.red>=CLIP) return 0;
      ir[i]+=p.ir*.25f; red[i]+=p.red*.25f;
    }
  }
  // Remove slow baseline without modifying raw. Exclude filter edges below.
  for(int i=0;i<n;++i) {
    float a=0,b=0; int count=0;
    for(int j=i-12;j<=i+12;++j) if(j>=0 && j<n) {a+=ir[j];b+=red[j];++count;}
    x[i]=ir[i]-a/count; y[i]=red[i]-b/count;
  }
  float best=0, redSupport=0; int bestLag=0;
  for(int lag=8;lag<=50;++lag) {
    float xy=0,xx=0,zz=0,ry=0,rr=0,ss=0;
    for(int i=25+lag;i<n-25;++i) {
      xy+=x[i]*x[i-lag];xx+=x[i]*x[i];zz+=x[i-lag]*x[i-lag];
      ry+=y[i]*y[i-lag];rr+=y[i]*y[i];ss+=y[i-lag]*y[i-lag];
    }
    float score=xy/std::sqrt(xx*zz+1e-12f);
    if(score>best) {best=score;bestLag=lag;redSupport=ry/std::sqrt(rr*ss+1e-12f);}
  }
  return best>=.5f && redSupport>=.4f ? 1500.f/bestLag : 0;
}
} // namespace PpgAcquisition
