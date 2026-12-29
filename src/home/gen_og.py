#!/usr/bin/env python3
"""Share preview pictures (1200 x 630) for every page and every office category, in English and Nepali.

  python3 scripts/gen_og.py        # writes assets/og/<page>-<lang>.png and assets/og/cat-<category>-<lang>.png

The figures on the pictures are read from the same data as the pages, so run this after the data changes.
Needs WeasyPrint and pdftoppm. The site itself builds without them: the pictures are plain files in assets/og/.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = sys.argv[:1]
import build as B  # noqa: E402
from strings import LEVELS, PLAIN, STR  # noqa: E402
from weasyprint import HTML  # noqa: E402

ROOT = HERE.parent
OUT = ROOT / "assets" / "og"
FONTS = ROOT / "assets" / "fonts"
e = B.e

CSS = f"""
@font-face{{font-family:Mukta;src:url({FONTS}/Mukta-Regular.woff2);font-weight:400}}
@font-face{{font-family:Mukta;src:url({FONTS}/Mukta-SemiBold.woff2);font-weight:600}}
@font-face{{font-family:Mukta;src:url({FONTS}/Mukta-Bold.woff2);font-weight:700}}
@font-face{{font-family:Inter;src:url({FONTS}/inter-latin-wght-normal.woff2);font-weight:100 900}}
@page{{size:1200px 630px;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1200px;height:630px;position:relative;overflow:hidden;background:#F4F7FD;color:#0B1530;font-family:Inter,Mukta,sans-serif}}
html[lang=ne] body{{font-family:Mukta,Inter,sans-serif}}
.bg{{position:absolute;left:0;top:0;width:1200px;height:630px}}
.logo{{position:absolute;left:64px;top:52px;height:54px}}
.site{{position:absolute;right:64px;top:66px;font-size:24px;font-weight:600;color:#4A5468}}
.t{{position:absolute;left:64px;top:158px;width:640px}}
.t.full{{width:1010px}}
.k{{font-size:26px;font-weight:700;color:#DC143C}}
h1{{font-size:62px;line-height:1.1;font-weight:800;color:#003893;margin-top:10px;letter-spacing:-.5px}}
html[lang=ne] h1{{font-size:60px;line-height:1.28;font-weight:700;letter-spacing:0}}
h1.long{{font-size:50px}}
html[lang=ne] h1.long{{font-size:48px}}
.p{{font-size:27px;line-height:1.38;color:#27324B;margin-top:16px}}
html[lang=ne] .p{{font-size:28px;line-height:1.5}}
.chips{{position:absolute;left:64px;bottom:96px;width:1080px}}
.chip{{display:inline-block;background:#fff;border:2px solid #C6D8F8;border-radius:18px;padding:8px 20px 10px;margin-right:12px}}
.chip b{{font-family:Mukta,Inter,sans-serif;font-size:40px;font-weight:700;color:#003893;line-height:1}}
.chip span{{font-size:22px;color:#4A5468;font-weight:600;margin-left:8px}}
.map{{position:absolute;right:36px;top:150px;width:470px}}
.tile{{position:absolute;right:96px;top:176px;width:260px;height:260px;border-radius:56px;background:#fff;border:2px solid #C6D8F8}}
.tile svg{{position:absolute;left:55px;top:55px;width:150px;height:150px;color:#003893}}
.bar{{position:absolute;left:0;bottom:0;width:1200px;height:14px;background:#003893}}
.bar i{{position:absolute;right:0;top:0;width:420px;height:14px;background:#DC143C}}
.foot{{position:absolute;left:64px;bottom:36px;font-size:22px;font-weight:600;color:#4A5468}}
.foot.r{{left:auto;right:64px}}
"""


def marks():
    """The Dialogue G of GovTech Nepal, pale, four in a row between the two lines at the bottom."""
    css = (ROOT / "home.css").read_text(encoding="utf-8")
    svg = unquote(re.search(r':root\{--mark:url\("data:image/svg\+xml,([^"]+)"', css).group(1))
    inner = svg[svg.index(">") + 1:svg.rindex("</svg>")]
    return '<svg class="bg" viewBox="0 0 1200 630">' + "".join(
        f'<g transform="translate({x} 559) scale(.354) translate(-2 -2)">{inner}</g>' for x in (560, 640, 720, 800)) + "</svg>"


def map_svg(site, cat=None):
    m = site.map
    pi = {p: i for i, p in enumerate(B.PROVINCES)}
    paths = "".join(f'<path d="{x["d"]}" fill="{site.PV_FILL[pi[x["prov"]]]}" stroke="#fff" stroke-width="1.6"/>' for x in m["districts"])
    dots = "".join(f'<circle cx="{x["cx"]}" cy="{x["cy"]}" r="4.5" fill="#DC143C"/>' for x in m["districts"])
    return f'<svg class="map" viewBox="0 0 {m["w"]} {m["h"]}">{paths}{dots}</svg>'


def tile(name):
    return (f'<div class="tile"><svg viewBox="0 0 24 24" fill="none" stroke="#003893" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{B.SYM[name]}</svg></div>')


def chip(n, label):
    return f'<span class="chip"><b>{e(n)}</b><span>{e(label)}</span></span>'


def page(site, kicker, title, para, chips, art, full=False):
    long = len(title) > (26 if site.lang == "en" else 30)
    return f"""<!DOCTYPE html><html lang="{site.lang}"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
{marks()}<img class="logo" src="{ROOT}/assets/logo-wide-colour.svg" alt=""><div class="site">govtechnepal.com</div>
<div class="t{' full' if full else ''}"><div class="k">{e(kicker)}</div><h1 class="{'long' if long else ''}">{e(title)}</h1><div class="p">{e(para)}</div></div>
{art}<div class="chips">{"".join(chips)}</div>
<div class="foot">{e(site.s("foot_tag"))}</div><div class="foot r">GovTech Nepal · Gati</div>
<div class="bar"><i></i></div></body></html>"""


TEXT = {
    "home_t": ("Find any government office in Nepal", "नेपालको जुनसुकै सरकारी कार्यालय खोज्नुहोस्"),
    "home_p": ("Phone, email, website, spokesperson and grievance contacts, by province, district and local level.",
               "फोन, इमेल, वेबसाइट, प्रवक्ता र गुनासो सम्पर्क, प्रदेश, जिल्ला र स्थानीय तहअनुसार।"),
    "kick": ("Open directory", "सार्वजनिक निर्देशिका"),
    "home_p2": ("Office contacts, most-asked services and public data, in English and Nepali.",
                "कार्यालयका सम्पर्क, धेरै सोधिने सेवा र सार्वजनिक तथ्याङ्क, नेपाली र अङ्ग्रेजीमा।"),
    "offices": ("offices", "कार्यालय"), "locals": ("local levels", "स्थानीय तह"), "dists": ("districts", "जिल्ला"),
    "card_t": ("Government office contact cards", "सरकारी कार्यालयका सम्पर्क कार्ड"),
    "card_p": ("Name, location, phone, email, website, spokesperson, information officer and grievance contact, ready to share.",
               "नाम, स्थान, फोन, इमेल, वेबसाइट, प्रवक्ता, सूचना अधिकारी र गुनासो सम्पर्क, सेयर गर्न तयार।"),
}


def docs(site):
    L, s, num = site.L, site.s, site.num
    c = site.meta["counts"]
    T = lambda k: TEXT[k][L]
    big = [chip(num(site.meta["total"]), T("offices")), chip(num(c["local"]["total"]), T("locals")), chip(num(77), T("dists"))]
    out = {"home": page(site, T("kick"), T("home_t"), T("home_p2"), big, map_svg(site))}
    for pid in B.PAGE_IDS:
        if pid == "home":
            continue
        _, ic, _, label, short = B.MEN[pid]
        title = site.title(pid).split(" · ")[0]
        para = site.pdesc(pid) if pid in PLAIN or pid in ("get-involved", "directory") else B.COL[pid][4][L]
        if pid == "websites":
            out[pid] = page(site, T("kick"), title, T("home_p"), big, map_svg(site))
            continue
        chips = [chip(num(site.counts[pid]), short[L])] if site.counts.get(pid) else []
        if pid in ("directory", "about", "impact"):
            chips = big
        out[pid] = page(site, T("kick"), title, para, chips, tile(ic))
    for k in LEVELS:
        out["cat-" + k] = page(site, LEVELS[k][L], T("card_t"), T("card_p"), [chip(num(c[k]["total"]), LEVELS[k][L])], tile(k))
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    en, ne = B.Site("en", "ne/index.html"), B.Site("ne", "../index.html")
    n = 0
    with tempfile.TemporaryDirectory() as tmp:
        for site in (en, ne):
            for name, doc in docs(site).items():
                assert "\u2014" not in doc
                pdf = Path(tmp) / "og.pdf"
                HTML(string=doc, base_url=str(ROOT) + "/").write_pdf(str(pdf))
                subprocess.run(["pdftoppm", "-png", "-r", "96", "-singlefile", str(pdf), str(OUT / f"{name}-{site.lang}")], check=True)
                n += 1
    print("wrote", n, "pictures to", OUT)


if __name__ == "__main__":
    main()
