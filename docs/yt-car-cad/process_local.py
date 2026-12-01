"""Transcribe local tutorial videos and pull frames, for mining CAD methods into the skill.

Usage:  py docs/yt-car-cad/process_local.py [video ...]      (default: every video in local_videos/)
Output per video in local_out/<stem>/:
  transcript.txt   timestamped Whisper transcript (GPU large-v3-turbo; CPU fallback)
  frames/          one frame at each scene change (min gap SCENE_GAP s) plus at least one every EVERY s,
                   named t<mm>m<ss>s.jpg
Skips work already done, so it's safe to re-run.
"""
import glob
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VID_DIR, OUT_DIR = HERE / "local_videos", HERE / "local_out"
EVERY, SCENE_GAP = 20, 4          # seconds
EXTS = {".mp4", ".mkv", ".webm", ".mov", ".avi", ".m4v"}

# make the pip-installed CUDA DLLs (cuBLAS / cuDNN) visible to ctranslate2 on Windows
for p in sys.path:
    for d in glob.glob(os.path.join(p, "nvidia", "*", "bin")):
        os.add_dll_directory(d)
        os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]

import imageio_ffmpeg  # noqa: E402
from faster_whisper import WhisperModel  # noqa: E402

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def ts(s):
    return f"{int(s) // 3600:d}:{int(s) % 3600 // 60:02d}:{int(s) % 60:02d}"


def load_model():
    try:
        return WhisperModel("large-v3-turbo", device="cuda", compute_type="float16"), "cuda"
    except Exception as ex:
        print("GPU unavailable, using CPU:", ex)
        return WhisperModel("medium", device="cpu", compute_type="int8"), "cpu"


def transcribe(model, video, out):
    f = out / "transcript.txt"
    if f.exists():
        return "exists"
    segs, info = model.transcribe(str(video), vad_filter=True, beam_size=5,
                                  initial_prompt="SolidWorks surface modeling tutorial: sketch, spline, loft, "
                                                 "boundary surface, fill surface, trim, knit, thicken, "
                                                 "split line, projected curve, offset surface, fillet.")
    lines = [f"[{ts(s.start)}] {s.text.strip()}" for s in segs]
    f.write_text(f"# {video.name}  lang={info.language} ({info.language_probability:.2f})  "
                 f"duration={ts(info.duration)}\n\n" + "\n".join(lines), encoding="utf-8")
    return f"{len(lines)} segments"


def frames(video, out):
    fd = out / "frames"
    if fd.exists() and any(fd.iterdir()):
        return "exists"
    fd.mkdir(parents=True, exist_ok=True)
    tmp = fd / "f_%05d.jpg"
    # keep a frame at a scene change (>= SCENE_GAP s since the last kept) or every EVERY s regardless
    sel = (f"select='isnan(prev_selected_t)+gte(t-prev_selected_t\\,{EVERY})"
           f"+gt(scene\\,0.08)*gte(t-prev_selected_t\\,{SCENE_GAP})',showinfo")
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", str(video), "-vf", sel, "-fps_mode", "vfr", "-q:v", "3",
                        str(tmp)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    times = [float(l.split("pts_time:")[1].split()[0]) for l in r.stderr.splitlines() if "pts_time:" in l]
    files = sorted(fd.glob("f_*.jpg"))
    for p, t in zip(files, times):
        p.rename(fd / f"t{int(t) // 60:03d}m{int(t) % 60:02d}s.jpg")
    return f"{len(files)} frames"


def main():
    vids = [Path(a) for a in sys.argv[1:]] or sorted(p for p in VID_DIR.iterdir() if p.suffix.lower() in EXTS)
    if not vids:
        print("no videos in", VID_DIR)
        return
    model, dev = load_model()
    print("whisper on", dev)
    for v in vids:
        out = OUT_DIR / v.stem
        out.mkdir(parents=True, exist_ok=True)
        print(v.name, "| transcript:", transcribe(model, v, out), "| frames:", frames(v, out), flush=True)


if __name__ == "__main__":
    main()
