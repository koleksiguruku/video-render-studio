# Engine Bersama — Video Render Studio

Penggabungan ramping animated-shorts-kit + animated-shorts-pipeline
(kiriman Iswah, 22 Desember 2026; tidak ada berkas lisensi di dalam
zip, dipakai atas kiriman pemilik repo) ke repo umum ini. Mesin
Remotion utuh kit TIDAK ditelan mentah-mentah: karakternya tidak
cocok untuk built it dan rendernya berat. Yang diambil adalah
prinsip terbuktinya, ditulis ulang sebagai modul kecil Three.js:

- `world-pbr.js` — dunia 3D semi-realistis PBR (tabel rough/metal
  WORLD_PBR pipeline), tekstur prosedural butiran, peta lingkungan
  langit PMREM, cahaya premium Lite (bayangan matahari menutup
  seluruh bingkai, ACES, tanpa glow susu).
- `camera-grammar.js` — kamera grammar kit: gerakan mendarat
  0–0,35 detik sebelum kata kunci (`on(kata)`), ease puncak
  kecepatan ±40%, kamera tidak pernah diam (creep), push-in
  bawaan, pull-back untuk reveal, arc/pan pindah subjek.
- `checker.mjs` — gerbang framing/logika kit versi ramping:
  subjek tidak kepotong tepi, kaki di tanah (FLOOR), kamera tidak
  di dalam geometri, subjek terlihat tiap shot, gerakan kamera
  mendarat di jendela ideal. Render dilarang bila gerbang keras
  gagal.
- `align_voice.py` — penyelarasan naskah per frasa ke VO pipeline,
  dengan perbaikan suku kata dari LESSONS.md. Wajib LAYAK
  (>= 80% frasa cocok) sebelum timeline dibuat.

Standar Iswah menimpa preferensi bawaan pipeline: subtitle Bahasa
Indonesia WAJIB ada (pipeline aslinya tanpa subtitle), watermark
@hai.hawsi varian B atas-tengah satu tempat, master kamera selalu
bergerak pindah adegan 1–3 detik, tiap kalimat ada adegannya,
karakter resmi builder Hawsi proporsi dewasa (bukan 20 karakter
bawaan kit).

Proyek memakai engine lewat impor relatif dari folder proyek,
mis. `../../engine/world-pbr.js`, dan workflow umum Render Video
tetap satu untuk semua proyek.
