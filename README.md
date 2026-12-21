# Video Render Studio

Studio render video animasi vertikal lewat GitHub Actions.
Repositori ini umum, tidak terikat satu topik. Setiap proyek
berada di foldernya sendiri di dalam `projects/`, sehingga
proyek berikutnya tinggal menambah folder baru.

## Struktur

```text
projects/
  <nama-proyek>/
    README.md        ringkasan proyek dan cara render
    package.json     dependensi render proyek itu
    src/             kode animasi
    public/          voiceover dan aset audio
.github/workflows/
  render.yml         workflow render umum, memilih proyek
docs/
  STANDAR.md         standar video yang dipakai semua proyek
```

## Cara render

1. Buka tab **Actions** di GitHub.
2. Pilih workflow **Render Video**.
3. Ketuk **Run workflow**, isi nama folder proyek
   (misalnya `sumur-resapan`), lalu jalankan.
4. Setelah selesai, unduh MP4 dari **Releases > Assets**
   atau dari Artifacts pada run tersebut.

## Standar umum

- Vertikal 1080x1920, 30 fps, MP4 H.264 + AAC.
- Bahasa Indonesia, subtitle dari timing voiceover asli.
- Kamera selalu bergerak, pindah adegan 1-3 detik,
  setiap kalimat ada adegannya.
- Satu contoh dulu, disetujui pemilik, baru seri atau batch.
