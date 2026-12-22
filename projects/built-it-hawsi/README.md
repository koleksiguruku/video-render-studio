# Built It Hawsi — mesin gabungan

Contoh pertama penggabungan animated-shorts-kit +
animated-shorts-pipeline ke repo umum ini, dengan builder
Hawsi sebagai karakter resmi. Lihat `../../engine/README.md`
untuk apa yang diambil dan apa yang ditimpa standar Iswah.

Alur: naskah per frasa (`src/naskah.txt`) diselaraskan ke VO
dengan `engine/align_voice.py` (LAYAK 4/5, hasil di
`src/align.json`), satu sumber waktu di `src/plan.js`
(kamera mendarat 0,25 detik sebelum kata kunci), gerbang
checker `src/check.mjs` wajib PASS sebelum render, stills
verifikasi murah, SFX hidup dari kejadian, render Three.js
dunia PBR + cahaya premium, karakter sprite billboard Hawsi
menyatu (kaki menapak, bayangan kontak, gaze ke kamera).

Render lewat workflow umum **Render Video**, input proyek
`built-it-hawsi`. Hasil MP4 ada di Artifacts. Gratis penuh:
nol kredit Flow, nol API berbayar, nol additional token.
Subtitle Bahasa Indonesia dan watermark @hai.hawsi wajib ada.
