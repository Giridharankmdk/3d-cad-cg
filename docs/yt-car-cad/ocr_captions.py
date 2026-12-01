"""OCR the on-screen caption band of every frame -> local_out/<stem>/captions.txt (deduplicated)."""
import sys, asyncio
from pathlib import Path
from PIL import Image
import winocr
OUT = Path(r"C:\Users\Giridharan\Documents\CAD-3D\docs\yt-car-cad\local_out")
async def main(stems):
    for st in stems:
        d = OUT / st; f = d / "captions.txt"
        if f.exists(): continue
        lines, last = [], ""
        for p in sorted((d / "frames").glob("t*.jpg")):
            im = Image.open(p).crop((330, 880, 1880, 1045))
            r = await winocr.recognize_pil(im, "en")
            txt = " ".join(l.text for l in r.lines).strip()
            if len(txt) > 12 and txt != last:
                lines.append(f"{p.stem} {txt}"); last = txt
        f.write_text("\n".join(lines), encoding="utf-8"); print(st, len(lines), flush=True)
order = [Path(l.strip()).stem for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
asyncio.run(main(order)); print("CAP DONE", flush=True)
