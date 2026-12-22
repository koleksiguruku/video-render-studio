#!/usr/bin/env python3
"""SFX hidup dari kejadian (pipeline): cangkul, hujan, percik, burung. Deterministik, gratis."""
import math, random, struct, wave, pathlib
SR = 44100; DUR = 16.0; N = int(SR * DUR)
random.seed(7)
out = [0.0] * N
# burung pagi 0-6 dtk
for start in [0.5, 2.0, 3.8, 5.2]:
    for i in range(int(SR * 0.32)):
        t = i / SR; idx = int(start * SR) + i
        out[idx] += 0.014 * math.sin(2 * math.pi * (2400 + 650 * math.sin(t * 40)) * t) * math.sin(math.pi * t / 0.32)
# cangkul menggali 4,3-6,4 dtk (shot gali)
for k in range(5):
    start = 4.3 + k * 0.48
    for i in range(int(SR * 0.22)):
        t = i / SR; idx = int(start * SR) + i
        out[idx] += 0.20 * math.sin(2 * math.pi * 85 * t) * math.exp(-t * 22)
        out[idx] += 0.05 * (random.random() * 2 - 1) * math.exp(-t * 30)
# hujan 6,7-9,5 dtk
noise = [random.random() * 2 - 1 for _ in range(N)]; acc = 0.0
for i in range(N):
    t = i / SR; acc += 0.18 * (noise[i] - acc)
    env = min(1, (t - 6.7) / 0.7) * min(1, (9.5 - t) / 0.7) if 6.7 < t < 9.5 else 0.0
    out[i] += acc * 0.10 * max(0.0, env)
# plip kubangan 7-13,8 dtk
for k in range(14):
    start = 7.0 + k * 0.48 + random.random() * 0.15
    for i in range(int(SR * 0.12)):
        t = i / SR; idx = int(start * SR) + i
        if idx < N: out[idx] += 0.04 * math.sin(2 * math.pi * (900 - 2400 * t) * t) * math.exp(-t * 35)
peak = max(abs(v) for v in out) or 1; scale = 0.85 / peak
path = pathlib.Path(__file__).parent.parent / 'out' / 'sfx.wav'
path.parent.mkdir(parents=True, exist_ok=True)
with wave.open(str(path), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, v * scale)) * 32767)) for v in out))
print(path)
