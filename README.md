# FIGURE STICK YT

Sistem produksi video pendek animasi kisah nyata bergaya stick figure.
Aturan proyek: [PROJECT_CONSTITUTION.md](PROJECT_CONSTITUTION.md)

## Status

Tahap 2: Repository Foundation. **Belum ada pipeline dan belum ada video.**

## Uji Blender

Butuh Python 3.13.

    python3 -m venv .venv
    .venv/bin/pip install bpy==5.3.1
    .venv/bin/python uji_blender.py

Hasil: file `uji_blender.png` (bola merah, latar hitam, 720×1280).

Hasil uji 27 Desember 2026 (Linux, 2 CPU, tanpa GPU, Cycles 16 sampel): berhasil, sekitar 11 detik untuk satu gambar.

## Belum diputuskan

- Orientasi video: tegak 720×1280 atau mendatar 1280×720.
- Lisensi repository.
