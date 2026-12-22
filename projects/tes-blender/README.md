# Tes Blender

Tes render Blender sungguhan di GitHub Actions, 5 detik,
vertikal. Adegan diorama cutaway sumur resapan dibuat
prosedural di `src/scene.py`, kamera orbit sambil push-in
mengikuti master kamera, render Eevee 720x1280 lalu
di-upscale ke 1080x1920.

Render lewat workflow umum **Render Video**, isi nama
proyek `tes-blender`. Hasil MP4 ada di Artifacts.
