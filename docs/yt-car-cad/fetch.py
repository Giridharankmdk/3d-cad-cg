"""Collect metadata + spoken transcripts for YouTube videos/playlists.

Usage:  py docs/yt-car-cad/fetch.py [--out DIR] URL [URL ...]
        (no URLs: the original car-CAD set into this folder)
Writes DIR/videos.json (merged with any existing entries, keyed by id) and DIR/transcripts/<id>.txt.
Videos that already have a transcript are skipped. Run with plain `py` (not `py -I`, which hides the
user-installed yt_dlp / youtube_transcript_api packages).
"""
import json
import sys
from pathlib import Path

import yt_dlp
from youtube_transcript_api import YouTubeTranscriptApi

args = sys.argv[1:]
OUT = Path(__file__).resolve().parent
if args[:1] == ["--out"]:
    OUT, args = Path(args[1]).resolve(), args[2:]
TR = OUT / "transcripts"
TR.mkdir(parents=True, exist_ok=True)
URLS = args or [
    "https://www.youtube.com/watch?v=vthQxhjcmwA",
    "https://www.youtube.com/watch?v=tbZM5hW2uDI",
    "https://www.youtube.com/playlist?list=PLjf_xn-4I1-cldINF_a5C1vM6sokjvZ5p",
]

old = {}
if (OUT / "videos.json").exists():
    old = {v["id"]: v for v in json.loads((OUT / "videos.json").read_text(encoding="utf-8"))}
videos = []
with yt_dlp.YoutubeDL({"quiet": True, "skip_download": True, "extract_flat": "in_playlist"}) as y:
    for u in URLS:
        info = y.extract_info(u, download=False)
        entries = info.get("entries") or [info]
        for i, e in enumerate(entries, 1):
            videos.append({"id": e["id"], "title": e.get("title"), "source": info.get("title") if "entries" in info else "single",
                           "index": i, "duration": e.get("duration")})

# full metadata (description, chapters) per video
with yt_dlp.YoutubeDL({"quiet": True, "skip_download": True}) as y:
    for v in videos:
        try:
            d = y.extract_info(f"https://www.youtube.com/watch?v={v['id']}", download=False)
            v.update(title=d.get("title"), channel=d.get("channel"), duration=d.get("duration"),
                     description=d.get("description"), chapters=d.get("chapters"))
        except Exception as ex:
            v["meta_error"] = str(ex)[:200]

api = YouTubeTranscriptApi()
for v in videos:
    if (TR / f"{v['id']}.txt").exists() and "transcript_words" in old.get(v["id"], {}):
        v.update({k: old[v["id"]][k] for k in ("transcript_lang", "transcript_generated", "transcript_words")})
        continue
    try:
        tl = api.list(v["id"])
        try:
            t = tl.find_transcript(["en", "en-US", "en-GB"])
        except Exception:
            t = next(iter(tl)).translate("en") if next(iter(tl)).is_translatable else next(iter(tl))
        segs = t.fetch()
        v["transcript_lang"] = t.language_code
        v["transcript_generated"] = t.is_generated
        lines = [f"[{int(s.start)//60:02d}:{int(s.start)%60:02d}] {s.text}" for s in segs]
        (TR / f"{v['id']}.txt").write_text(
            f"# {v['title']}\n# channel: {v.get('channel')}  id: {v['id']}  lang: {t.language_code}"
            f" auto: {t.is_generated}\n\n" + "\n".join(lines), encoding="utf-8")
        v["transcript_words"] = sum(len(s.text.split()) for s in segs)
    except Exception as ex:
        v["transcript_error"] = f"{type(ex).__name__}: {str(ex)[:200]}"
    print(v["id"], v.get("transcript_words", v.get("transcript_error")), "|", v["title"], file=sys.stderr)

old.update({v["id"]: v for v in videos})
videos = list(old.values())
(OUT / "videos.json").write_text(json.dumps(videos, indent=1, ensure_ascii=False), encoding="utf-8")
print(len(videos), "videos;", sum("transcript_words" in v for v in videos), "transcripts")
