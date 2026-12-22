#!/usr/bin/env python3
"""Selaraskan naskah ke voiceover: waktu mulai/akhir tiap kata (akurasi ~0.05-0.1 s), tanpa pengenal ucapan.

Pakai:  python3 align_voice.py voice.mp3 naskah.txt align.json
naskah.txt : satu FRASA per baris (potong di titik/koma/titik dua; tanda baca dipertahankan).
Metode (terbukti di proyek Ronda Malam Jumat: 29/33 frasa cocok jumlah suku kata, vs 6/33 dengan cara lama):
  1. deteksi jeda (energi suara) -> segmen bicara
  2. DP: tiap frasa mengambil 1-4 segmen berurutan; biaya = laju bicara tidak wajar + selisih (suku kata naskah vs puncak energi terdengar)
  3. di dalam frasa, puncak suku kata dipetakan ke kata (persis bila jumlahnya sama, selain itu proporsional)
Keluaran: {"words":[[kata,mulai,akhir],...], "phrase_start":[...], "D":durasi, "pauses":[[a,b],...], "report":{...}}
"""
import sys, re, json, math, subprocess
import numpy as np
from scipy import signal

SR = 16000
def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32)

def syl(w):                           # suku kata bahasa Indonesia: tiap vokal, kecuali diftong ai/au/oi
    w = re.sub(r'[^a-z]', '', w.lower())
    # adaptasi LESSONS pipeline: diftong + pasangan vokal ia/ua/io/ui/ue = 1 suku kata
    v = len(re.findall(r'[aiueo]', w)) - len(re.findall(r'(ai|au|oi|ia|ua|io|ui|ue)', w))
    return max(1, v)

def main(voice, script, out):
    x = load(voice); D = len(x) / SR
    phr = [l.strip() for l in open(script, encoding='utf-8') if l.strip()]
    H = int(SR * 0.01); n = len(x) // H
    env = np.sqrt(np.mean(x[:n*H].reshape(n, H) ** 2, axis=1)); db = 20 * np.log10(env + 1e-6)
    thr = max(np.percentile(db, 15) + 6, db.max() - 38); sp = db > thr
    pauses = []; i = 0
    while i < n:
        if not sp[i]:
            j = i
            while j < n and not sp[j]: j += 1
            if (j - i) * 0.01 >= 0.14 and i > 0 and j < n: pauses.append((i * 0.01, j * 0.01))
            i = j
        else: i += 1
    first = int(np.argmax(sp)) * 0.01; last = (n - int(np.argmax(sp[::-1]))) * 0.01
    segs = []; prev = first
    for a, b in pauses: segs.append((prev, a)); prev = b
    segs.append((prev, last)); NS, NP = len(segs), len(phr)
    y = signal.sosfilt(signal.butter(3, [250, 3200], 'band', fs=SR, output='sos'), x)
    h5 = int(SR * 0.005); m5 = len(y) // h5
    e5 = np.sqrt(np.mean(y[:m5*h5].reshape(m5, h5) ** 2, axis=1)); e5 = np.convolve(e5, np.hanning(9) / np.hanning(9).sum(), 'same'); d5 = 20 * np.log10(e5 + 1e-7)
    def peaks(a, b):
        i0, i1 = int(a / 0.005), int(b / 0.005) + 1; d = d5[i0:i1]
        if len(d) < 15: return np.array([])
        pk, _ = signal.find_peaks(signal.savgol_filter(d, 11, 2), distance=int(0.075 / 0.005), prominence=2.0); return pk * 0.005 + a
    SP = [peaks(a, b) for a, b in segs]
    Sy = [sum(syl(w) for w in p.split()) for p in phr]
    R0 = 4.6
    def cost(k, i, j):
        dur = sum(segs[m][1] - segs[m][0] for m in range(i, j + 1)); N = sum(len(SP[m]) for m in range(i, j + 1))
        return ((math.log((Sy[k] / dur) / R0)) / 0.28) ** 2 + 0.5 * abs(N - Sy[k]) + 0.8 * (j - i)
    INF = 1e18; best = [[INF] * (NS + 1) for _ in range(NP + 1)]; bk = [[None] * (NS + 1) for _ in range(NP + 1)]; best[0][0] = 0
    for k in range(NP):
        for i in range(NS + 1):
            if best[k][i] >= INF: continue
            for j in range(i, min(NS, i + 4)):
                c = best[k][i] + cost(k, i, j)
                if c < best[k+1][j+1]: best[k+1][j+1] = c; bk[k+1][j+1] = i
    if best[NP][NS] >= INF: sys.exit(f'GAGAL: {NP} frasa tidak bisa dipetakan ke {NS} segmen bicara. Pecah/gabung baris naskah agar mendekati jumlah jeda.')
    groups = []; j = NS
    for k in range(NP, 0, -1): i = bk[k][j]; groups.append((i, j - 1)); j = i
    groups = groups[::-1]
    words = []; ok = 0; rep = []
    for k, (i, j) in enumerate(groups):
        ws = phr[k].split(); sy = [syl(w) for w in ws]; S = sum(sy)
        pk = np.concatenate([SP[m] for m in range(i, j + 1)]) if any(len(SP[m]) for m in range(i, j + 1)) else np.array([])
        spans = [segs[m] for m in range(i, j + 1)]; tot = sum(b - a for a, b in spans); a0 = segs[i][0]
        def at(u):
            t = u * tot
            for a, b in spans:
                if t <= b - a: return a + t
                t -= b - a
            return spans[-1][1]
        if len(pk) == S: sylt = list(pk)
        elif len(pk) > S: sylt = [pk[q] for q in np.round(np.linspace(0, len(pk) - 1, S)).astype(int)]
        else: sylt = [at((q + 0.5) / S) for q in range(S)]
        c = 0
        for w, s in zip(ws, sy):
            t0 = max(a0, sylt[c] - 0.07) if len(pk) else at(c / S); words.append([w, round(t0, 2), 0]); c += s
        ok += abs(len(pk) - S) <= 1; rep.append([k, S, len(pk), round(Sy[k] / tot, 1)])
    for q in range(len(words)):
        nxt = words[q+1][1] if q + 1 < len(words) else last
        words[q][2] = round(max(words[q][1] + 0.08, min(nxt - 0.03, words[q][1] + 0.6)), 2)
    pstart = [round(segs[g[0]][0], 2) for g in groups]
    json.dump({'words': words, 'phrase_start': pstart, 'D': round(D, 2), 'pauses': [[round(a, 2), round(b, 2)] for a, b in pauses],
               'report': {'frasa': NP, 'segmen': NS, 'cocok_suku_kata_pm1': int(ok), 'laju_min': min(r[3] for r in rep), 'laju_maks': max(r[3] for r in rep), 'detail': rep}}, open(out, 'w'), ensure_ascii=False)
    print(f'frasa {NP}, segmen bicara {NS}; jumlah puncak cocok suku kata (+-1): {ok}/{NP}  -> ' + ('LAYAK' if ok >= 0.8 * NP else 'PERIKSA NASKAH/PEMOTONGAN BARIS'))
    print(f'laju bicara {min(r[3] for r in rep)}-{max(r[3] for r in rep)} suku/detik; tulis {out}')

if __name__ == '__main__':
    if len(sys.argv) != 4: sys.exit(__doc__)
    main(*sys.argv[1:])
