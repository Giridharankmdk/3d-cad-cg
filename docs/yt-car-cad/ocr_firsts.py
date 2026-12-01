"""Per video: every distinct OCR'd panel line with the time it first appears -> local_out/<stem>/panel_firsts.txt"""
import re, sys
from pathlib import Path
OUT = Path(r"C:\Users\Giridharan\Documents\CAD-3D\docs\yt-car-cad\local_out")
BASE = set()  # lines seen in the default UI, filtered out
NOISE = re.compile(r"^[\W\d_.,:;°'\"OolIi-]{0,12}(mm|deg)?$|^.{0,2}$")
order = [Path(l.strip()).stem for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
common = {}
for st in order:
    f = OUT / st / "panel_ocr.txt"
    if not f.exists(): continue
    seen, out = set(), []
    t = None
    for line in f.read_text(encoding="utf-8").splitlines():
        if line.startswith("=== "): t = line[5:]; continue
        for tok in line.split(" | "):
            k = re.sub(r"\s+", " ", tok.strip())
            if NOISE.match(k) or k.lower() in seen: continue
            seen.add(k.lower()); out.append(f"{t} {k}")
            common[k.lower()] = common.get(k.lower(), 0) + 1
    (OUT / st / "panel_firsts.txt").write_text("\n".join(out), encoding="utf-8")
    print(st, len(out))
