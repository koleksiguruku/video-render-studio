# Sumur Resapan

Proyek pertama Video Render Studio. Video vertikal 16 detik
tentang lubang galian asal-asalan yang cuma jadi kubangan
karena tanah liat rapat.

Render lewat workflow umum **Render Video** di tab Actions,
isi nama proyek `sumur-resapan`. Hasil MP4 ada di Artifacts
pada run tersebut.

Isi folder:

- `src/scene.html` adegan Three.js, karakter 2D billboard
  proporsi dewasa di dunia 3D, master kamera selalu bergerak.
- `src/render.mjs` render 480 frame, lalu rakit dengan ffmpeg.
- `src/buat-sfx.py` SFX sintetis hujan, cangkul, dan riak.
- `public/vo.mp3.b64` voiceover Bahasa Indonesia dalam
  base64, di-decode saat render.
