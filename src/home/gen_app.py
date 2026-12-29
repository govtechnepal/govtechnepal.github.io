"""Pictures of the installed app, drawn from the logo's parts in app.py and the site's symbols. Run it again after a change there:
    python3 src/home/gen_app.py            needs CairoSVG and Pillow; the site builds without them
Writes assets/start/<width>x<height>.png, the start screens of iPhones (upright, light: the first
frame of the opening, hills in colour and the rest pale), and assets/start/s-<name>.png, the icons of the
app's shortcuts on Android. A phone whose size is not listed shows a plain white start screen. Raise STARTV in app.js after a change."""
import io
import re
import sys
from pathlib import Path

import app as APP
import cairosvg
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / "assets" / "start"
# width x height in the phone's own pixels, and the scale
PHONES = [(1320, 2868, 3), (1206, 2622, 3), (1290, 2796, 3), (1179, 2556, 3), (1170, 2532, 3), (1284, 2778, 3), (1260, 2736, 3), (1125, 2436, 3), (1242, 2688, 3), (828, 1792, 2), (1242, 2208, 3), (750, 1334, 2)]
SHORTCUTS = {"services": "card", "forms": "doc", "websites": "federal", "map": "province"}  # Android shows the first three or four


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    listed = set(re.search(r"var START = '([^']+)'", (ROOT / "app.js").read_text(encoding="utf-8")).group(1).split())
    assert listed == {f"{w}x{h}" for w, h, _ in PHONES}, "the list START in app.js and PHONES here must be the same"
    pale = '<g opacity=".14">' + APP.RING.format(c="r") + APP.SUN.format(c="s") + "</g>"
    mark = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{APP.BOX}">{APP.CLIP}{pale}{APP.HILLS.format(c="h")}</svg>'
            .replace('class="r"', 'fill="none" stroke="#003893" stroke-width="13.5"').replace('class="s"', 'fill="#DC143C"').replace('class="h"', 'fill="#003893"')).encode()
    for w, h, k in PHONES:
        m = 104 * k
        im = Image.new("RGB", (w, h), "#FFFFFF")
        art = Image.open(io.BytesIO(cairosvg.svg2png(mark, output_width=m, output_height=m))).convert("RGBA")
        im.paste(art, ((w - m) // 2, (h - m) // 2), art)
        im.quantize(96).save(OUT / f"{w}x{h}.png", optimize=True)
    src = (HERE / "build.py").read_text(encoding="utf-8")
    for name, sym in SHORTCUTS.items():
        body = re.search(rf'^    "{sym}": \'(.*)\',?$', src, re.M).group(1)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><circle cx="24" cy="24" r="24" fill="#EEF2FA"/>'
               f'<g transform="translate(12 12)" fill="none" stroke="#003893" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>')
        cairosvg.svg2png(svg.encode(), write_to=str(OUT / f"s-{name}.png"), output_width=192, output_height=192)
    print(len(PHONES), "start screens,", len(SHORTCUTS), "shortcut icons")


if __name__ == "__main__":
    sys.exit(main())
