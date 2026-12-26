# FIGURE STICK YT

Sistem produksi video pendek animasi kisah nyata bergaya stick figure.
Aturan proyek: [PROJECT_CONSTITUTION.md](PROJECT_CONSTITUTION.md)

## Status

Mini pipeline: animasi 3 detik (Blender) menjadi MP4 720×1280, 24 FPS (FFmpeg). Belum ada suara, caption, atau cerita.

    .venv/bin/python render.py      # 72 gambar ke output/frames
    .venv/bin/python buat_mp4.py    # output/mini.mp4 dan pemeriksaan

Butuh Python 3.13, bpy 5.3.1, ffmpeg, dan ffprobe (diuji dengan 6.1.1).

Hasil uji 27 Desember 2026 (Linux, 2 CPU, tanpa GPU, Cycles 16 sampel, satu karakter): render 72 gambar 1111 detik, pemeriksaan MP4 lulus.

## Uji Blender

Butuh Python 3.13.

    python3 -m venv .venv
    .venv/bin/pip install bpy==5.3.1
    .venv/bin/python uji_blender.py

Hasil: file `uji_blender.png` (bola merah, latar hitam, 720×1280).

Hasil uji 27 Desember 2026 (Linux, 2 CPU, tanpa GPU, Cycles 16 sampel): berhasil, sekitar 11 detik untuk satu gambar.

## Keputusan

- MVP memakai portrait 720×1280. Konstitusi masih perlu diperbarui untuk ini dan untuk urutan tahap baru.
- Lisensi repository belum diputuskan.
