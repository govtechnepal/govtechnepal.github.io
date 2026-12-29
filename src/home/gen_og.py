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

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = sys.argv[:1]
import build as B  # noqa: E402
from strings import LEVELS  # noqa: E402
from weasyprint import HTML  # noqa: E402

ROOT = HERE.parent
OUT = ROOT / "assets" / "og"
FONTS = ROOT / "assets" / "fonts"
e = B.e

# Every app shows the one picture in its own way: whole (1.91 to 1), cut to the middle square, or shrunk to the width of a chat.
# So all that matters sits in the middle 630 x 630 with a margin, few words and large letters; the two sides carry only the map.
CSS = f"""
@font-face{{font-family:Mukta;src:url({FONTS}/Mukta-SemiBold.woff2);font-weight:600}}
@font-face{{font-family:Mukta;src:url({FONTS}/Mukta-Bold.woff2);font-weight:700}}
@font-face{{font-family:Khand;src:url({FONTS}/khand-devanagari-700-normal.woff2);font-weight:700}}
@font-face{{font-family:Inter;src:url({FONTS}/inter-latin-wght-normal.woff2);font-weight:100 900}}
@page{{size:1200px 630px;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1200px;height:630px;position:relative;overflow:hidden;background:#003893;color:#fff;font-family:Inter,Mukta,sans-serif}}
html[lang=ne] body{{font-family:Mukta,Inter,sans-serif}}
.map{{position:absolute;left:-70px;top:-78px;width:1340px;height:784px}}
.c{{position:absolute;left:325px;top:0;width:550px;height:618px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}}
.logo{{width:356px;height:82px;margin-bottom:34px}}
h1{{width:550px;font-size:82px;line-height:1.06;font-weight:800;letter-spacing:-2px}}
html[lang=ne] h1{{font-family:Khand,Mukta;font-size:118px;line-height:1.1;font-weight:700;letter-spacing:0}}
h1.m{{font-size:72px}} html[lang=ne] h1.m{{font-size:94px;line-height:1.18}}
.pill{{margin-top:34px;background:#DC143C;border-radius:44px;padding:13px 36px 14px;font-size:44px;line-height:1.2;font-weight:700;white-space:nowrap}}
html[lang=ne] .pill{{font-size:46px;padding:9px 36px 7px;line-height:1.35}}
h1 .d{{font-family:Mukta;font-size:.86em}}
.pill.s{{font-size:38px;padding:14px 32px 15px}} html[lang=ne] .pill.s{{font-size:40px}}
.bar{{position:absolute;left:0;bottom:0;width:1200px;height:12px;background:#DC143C}}
"""

FILL = ("#114BAC", "#1753B6", "#0C44A2")


def map_svg(site):
    pi = {p: i for i, p in enumerate(B.PROVINCES)}
    paths = "".join(f'<path d="{x["d"]}" fill="{FILL[pi[x["prov"]] % 3]}" stroke="#003893" stroke-width="1.6"/>' for x in site.map["districts"])
    return f'<svg class="map" viewBox="0 0 {site.map["w"]} {site.map["h"]}">{paths}</svg>'


# page: title in English and Nepali, then the one line on red; {n} is the page's own count, {o} the offices, {l} the local levels
TEXT = {
    "home": ("Find any government office", "सरकारी कार्यालय|खोज्नुहोस्", "{o} offices", "{o} कार्यालय"),
    "services": ("Government|services,|step by step", "सरकारी सेवा,|चरण चरणमा", "Passport, licence, PAN", "राहदानी, लाइसेन्स, PAN"),
    "forms": ("Fill in and print official forms", "निवेदन फाराम|यहीँ भर्नुहोस्", "{n} forms", "{n} फाराम"),
    "systems": ("The government's own systems", "सरकारका आफ्नै|प्रणाली", "{n} official systems", "{n} आधिकारिक प्रणाली"),
    "notices": ("Public notices", "सार्वजनिक|सूचना", "Last days and new rules", "अन्तिम मिति र नयाँ नियम"),
    "holidays": ("Public holidays 2083", "सार्वजनिक बिदा|२०८३", "The next holiday", "अर्को बिदा कहिले?"),
    "directory": ("Government directory of Nepal", "नेपालको सरकारी|निर्देशिका", "{l} local levels", "{l} स्थानीय तह"),
    "websites": ("Government websites", "सरकारी वेबसाइट|र सम्पर्क", "{o} offices", "{o} कार्यालय"),
    "map": ("Find offices on the map", "नक्सामा कार्यालय|खोज्नुहोस्", "77 districts", "७७ जिल्ला"),
    "organisations": ("Who runs government tech", "प्रविधि हेर्ने|सरकारी निकाय", "{n} bodies", "{n} निकाय"),
    "initiatives": ("Digital initiatives", "डिजिटल पहल र परियोजना", "{n} initiatives", "{n} पहल"),
    "policies": ("Tech policies and laws", "प्रविधि नीति|र कानून", "{n} in one list", "एकै सूचीमा {n}"),
    "highlighted": ("Highlighted by the government", "सरकारले अघि|सारेका परियोजना", "{n} projects", "{n} परियोजना"),
    "budget": ("Tech budget 2083/84", "प्रविधिमा बजेट २०८३/८४", "{n} budget lines", "{n} बजेट बुँदा"),
    "data": ("Public data|of Nepal", "सार्वजनिक तथ्याङ्क", "{n} topics, with sources", "{n} विषय, स्रोतसहित"),
    "postal": ("Postal codes of Nepal", "नेपालका हुलाक कोड", "{n} post offices", "{n} हुलाक कार्यालय"),
    "open-source": ("Open GovTech projects", "ओपन गभटेक परियोजना", "{n} projects", "{n} परियोजना"),
    "get-involved": ("Get involved", "सहभागी हुनुहोस्", "Community project", "सामुदायिक परियोजना"),
    "about": ("About GovTech Nepal", "गभटेक नेपालको|बारेमा", "Community project", "सामुदायिक परियोजना"),
    "impact": ("Impact so far", "हालसम्मको प्रभाव", "{o} offices", "{o} कार्यालय"),
    "contact": ("Contact and feedback", "सम्पर्क र प्रतिक्रिया", "Tell us what is missing", "के छुट्यो भन्नुहोस्"),
    "how-search-works": ("How search works", "खोज कसरी चल्छ", "No AI, on your phone", "एआई होइन, तपाईंकै फोनमा"),
    "brand": ("Our brand", "हाम्रो ब्रान्ड", "Logos and colours", "लोगो र रङ"),
}


def page(site, title, pill):
    big = max(len(w) for w in re.split(r"[ |]", title)) <= 11 and len(title) <= 27 if site.lang == "en" else max(len(w) for w in title.split("|")) <= 12
    title = re.sub(r"([०-९/]{2,})", r'<span class="d">\1</span>', e(title)).replace("|", "<br>")  # Khand draws these digits in another shape
    return f"""<!DOCTYPE html><html lang="{site.lang}"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
{map_svg(site)}<div class="c"><img class="logo" src="{ROOT}/assets/logo-wide-reversed.svg" alt=""><h1 class="{'' if big else 'm'}">{title}</h1><div class="pill{" s" if len(pill) > 21 else ""}">{e(pill)}</div></div><div class="bar"></div></body></html>"""


def docs(site):
    L = site.L
    num = lambda n: site.num(f"{n:,}")
    c = site.meta["counts"]
    ids = B.PAGE_IDS + [p for p in ("forms", "systems", "holidays", "notices") if p not in B.PAGE_IDS]
    assert set(ids) == set(TEXT), set(ids) ^ set(TEXT)
    out = {}
    for pid in ids:
        t = TEXT[pid]
        out[pid] = page(site, t[L], t[2 + L].format(n=num(site.counts.get(pid) or 0), o=num(site.meta["total"]), l=num(c["local"]["total"])))
    for k in LEVELS:
        out["cat-" + k] = page(site, ("Office contact card", "कार्यालयको सम्पर्क कार्ड")[L], LEVELS[k][L])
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
