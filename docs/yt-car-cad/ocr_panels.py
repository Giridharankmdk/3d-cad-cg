"""OCR the left panel (FeatureManager tree / PropertyManager) of every frame -> local_out/<stem>/panel_ocr.txt."""
import sys, asyncio
from pathlib import Path
from PIL import Image
import winocr
OUT = Path(r"C:\Users\Giridharan\Documents\CAD-3D\docs\yt-car-cad\local_out")
async def ocr(p):
    im = Image.open(p).crop((0, 160, 330, 1040)); im = im.resize((im.width*2, im.height*2))
    r = await winocr.recognize_pil(im, "en")
    return [l.text for l in r.lines]
async def main(stems):
    for st in stems:
        d = OUT / st; f = d / "panel_ocr.txt"
        if f.exists(): print(st, "exists", flush=True); continue
        lines = []
        for p in sorted((d / "frames").glob("t*.jpg")):
            lines.append(f"=== {p.stem}\n" + " | ".join(await ocr(p)))
        f.write_text("\n".join(lines), encoding="utf-8"); print(st, len(lines), "frames OCR'd", flush=True)
order = [Path(l.strip()).stem for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
asyncio.run(main(order))
print("OCR DONE", flush=True)
