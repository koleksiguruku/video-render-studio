#!/usr/bin/env python3
"""SFX/ambience sintetis sendiri: hujan, cangkul, riak. Deterministik."""
import math, random, struct, wave, pathlib
SR=44100; DUR=16.0; N=int(SR*DUR)
random.seed(42)
out=[0.0]*N
# ambience burung pagi lembut (kicau sinus pendek) 0-6 dtk
for start in [0.6,2.2,4.1,5.3]:
    for i in range(int(SR*0.35)):
        t=i/SR; idx=int(start*SR)+i
        f=2400+700*math.sin(t*40)
        out[idx]+=0.015*math.sin(2*math.pi*f*t)*math.sin(math.pi*t/0.35)
# bunyi cangkul menggali 1,2-3,5 dtk: thud rendah
for k in range(5):
    start=1.2+k*0.55
    for i in range(int(SR*0.22)):
        t=i/SR; idx=int(start*SR)+i
        out[idx]+=0.20*math.sin(2*math.pi*85*t)*math.exp(-t*22)
        out[idx]+=0.05*(random.random()*2-1)*math.exp(-t*30)
# hujan 6,2-14,5 dtk: noise terfilter sederhana (rata-rata bergerak)
noise=[random.random()*2-1 for _ in range(N)]
acc=0.0
for i in range(N):
    t=i/SR; acc+=0.18*(noise[i]-acc)
    env=0.0
    if 6.2<t<14.5: env=min(1,(t-6.2)/0.8)*min(1,(14.5-t)/0.8)
    out[i]+=acc*0.10*env
# plip air di kubangan 7-14 dtk
for k in range(14):
    start=7.0+k*0.5+random.random()*0.2
    for i in range(int(SR*0.12)):
        t=i/SR; idx=int(start*SR)+i
        if idx<N: out[idx]+=0.045*math.sin(2*math.pi*(900-2500*t)*t)*math.exp(-t*35)
peak=max(abs(v) for v in out) or 1
scale=0.85/peak
path=pathlib.Path(__file__).parent/'sfx.wav'
with wave.open(str(path),'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(b''.join(struct.pack('<h',int(max(-1,min(1,v*scale))*32767)) for v in out))
print(path)
