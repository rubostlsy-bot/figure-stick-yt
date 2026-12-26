# Gabungkan output/frames menjadi output/mini.mp4, lalu periksa hasilnya.
# Pakai: python buat_mp4.py   (butuh ffmpeg dan ffprobe)
import json
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parent
frames = root / "output" / "frames"
video = root / "output" / "mini.mp4"

found = len(list(frames.glob("f_*.png")))
if found != 72:
    raise SystemExit(f"GAGAL: ada {found} gambar, seharusnya 72")

subprocess.run(
    ["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", str(frames / "f_%04d.png"),
     "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
     str(video)],
    check=True, timeout=300,
)

probe = subprocess.run(
    ["ffprobe", "-v", "error", "-count_frames", "-show_entries",
     "stream=codec_name,width,height,r_frame_rate,nb_read_frames:format=duration",
     "-of", "json", str(video)],
    check=True, capture_output=True, text=True, timeout=120,
)
info = json.loads(probe.stdout)
stream = info["streams"][0]
got = (stream["width"], stream["height"], stream["r_frame_rate"], stream["nb_read_frames"])
if got != (720, 1280, "24/1", "72"):
    raise SystemExit(f"GAGAL: {got}")
print("LULUS:", stream["codec_name"], got, "durasi", info["format"]["duration"], "detik")
