"""The "Offices and map" page (websites): one search, the map from province to ward, the old addresses, then the offices by category.
The map and the old addresses are drawn by places.js from assets/map/ (written by gen_places.py). `site` below is build.Site for one language."""
import hashlib
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
e = lambda x: html.escape(str(x), quote=True)
FOLDER = next((p for p in (HERE.parent.parent / "assets" / "map", HERE.parent / "assets" / "map") if p.exists()), None)

# (English, Nepali)
S = {
    "title": ("Government offices and map", "सरकारी कार्यालय र नक्सा"),
    "ph": ("Office, place, ward or old VDC", "कार्यालय, ठाउँ, वडा वा साविक गाविस"),
    "label": ("Search an office, a place, a ward or an old VDC", "कार्यालय, ठाउँ, वडा वा साविक गाविस खोज्नुहोस्"),
    "aria": ("Map of Nepal, from province to ward", "प्रदेशदेखि वडासम्मको नेपालको नक्सा"),
    "tap": ("Tap your province", "आफ्नो प्रदेश थिच्नुहोस्"),
    "old_h": ("Old address, today's ward", "साविक ठेगाना, आजको वडा"),
    "old_p": ("Find where a former VDC or municipality ward is now.", "नागरिकता वा लालपुर्जामा लेखिएको गाविसको वडा अहिले कहाँ पर्छ, हेर्नुहोस्।"),
    "old_d": ("Old district", "साविक जिल्ला"), "old_u": ("VDC or municipality", "गाविस वा नगरपालिका"), "old_w": ("Old ward", "साविक वडा"), "pick": ("Choose", "छान्नुहोस्"),
    "src": ("Local levels and wards: <a href=\"https://github.com/Koshi-Labs/nepal-map-base\" rel=\"noopener\">Nepal map base by Koshi Labs</a>, © <a href=\"https://www.openstreetmap.org/copyright\" rel=\"noopener\">OpenStreetMap contributors</a>, ODbL 1.0. Districts: nepal-geojson (MIT). <a href=\"{lic}\">Licences</a>. A guide, not a survey map.",
            "स्थानीय तह र वडा: <a href=\"https://github.com/Koshi-Labs/nepal-map-base\" rel=\"noopener\">Koshi Labs को Nepal map base</a>, © <a href=\"https://www.openstreetmap.org/copyright\" rel=\"noopener\">OpenStreetMap contributors</a>, ODbL 1.0। जिल्ला: nepal-geojson (MIT)। <a href=\"{lic}\">लाइसेन्स</a>। यो मार्गदर्शनका लागि हो, नापी नक्सा होइन।"),
    "private": ("What you type here stays on your device.", "यहाँ लेखेको कुरा तपाईंकै यन्त्रमा रहन्छ।"),
    "tell_h": ("A link is missing or wrong?", "लिङ्क छुट्यो वा गलत छ?"),
    "tell_b": ("Tell us in a short form", "छोटो फारममा लेख्नुहोस्"), "tell_go": ("Open the form", "फारम खोल्नुहोस्"),
    "tell_s": ("No account is needed. For ideas about the site too.", "खाता चाहिँदैन। साइटबारे सुझाव पनि यहीँ लेख्न सक्नुहुन्छ।"),
    "tell_p": ("What you write goes into a Google Form and is read by GovTech Nepal. Please leave out private details.", "यहाँ लेखेको कुरा Google Form मा जान्छ र गभटेक नेपालले पढ्छ। कृपया निजी विवरण नराख्नुहोस्।"),
    "tell_n": ("Messages on GitHub are public and need a GitHub account. Please do not put private details in them.", "GitHub का सन्देश सार्वजनिक हुन्छन् र GitHub खाता चाहिन्छ। कृपया निजी विवरण नराख्नुहोस्।"),
    "nojs": ("Offices by district", "जिल्लाअनुसार कार्यालय"),
}
# the words places.js uses
J = {
    "back": ("Back", "पछाडि"), "ward": ("Ward {n}", "वडा नं. {n}"), "wards": ("{n} wards", "{n} वडा"), "pick_w": ("Pick a ward", "वडा छान्नुहोस्"),
    "pick_l": ("Pick a local level", "स्थानीय तह छान्नुहोस्"), "all_d": ("All {n} offices in the district", "जिल्लाका सबै {n} कार्यालय"),
    "all_p": ("{n} province offices", "प्रदेशका {n} कार्यालय"), "card": ("Open the card", "कार्ड खोल्नुहोस्"), "on_map": ("See it on the map", "नक्सामा हेर्नुहोस्"),
    "copy": ("Copy link", "लिङ्क कपी गर्नुहोस्"), "copy_a": ("Copy the address", "ठेगाना कपी गर्नुहोस्"),
    "was": ("Old places in this ward", "यस वडामा परेका साविक ठाउँ"), "was_w": ("ward {n}", "वडा {n}"), "was_no": ("No former VDC is matched to this ward.", "यस वडासँग मिलेको साविक गाविस भेटिएन।"),
    "free": ("The pale part has no ward lines in the map data, often because it is a national park.", "हल्का रङको भागमा नक्साको स्रोतले वडाको रेखा दिएको छैन। धेरैजसो त्यो राष्ट्रिय निकुञ्ज हो।"),
    "byans": ("Limpiyadhura, Lipulekh and Kalapani are part of this local level. The map data has no ward lines there.", "लिम्पियाधुरा, लिपुलेक र कालापानी यसै पालिकामा पर्छन्। त्यहाँ नक्साको स्रोतले वडाको रेखा दिएको छैन।"),
    "susta": ("The pale part of Susta has no ward lines in the map data.", "सुस्ताको हल्का रङको भागमा नक्साको स्रोतले वडाको रेखा दिएको छैन।"),
    "places": ("Places", "ठाउँ"), "olds": ("Old VDCs and municipalities", "साविक गाविस र नगरपालिका"), "old_sub": ("Old {k}, {d}", "साविक {k}, {d}"),
    "vdc": ("VDC", "गाविस"), "nap": ("municipality", "नगरपालिका"), "more_o": ("{n} more. Add the district's name.", "अरू {n} वटा छन्। जिल्लाको नाम पनि लेख्नुहोस्।"),
    "y1": ("2011 list", "२०६८ को सूची"), "y2": ("2014 list", "२०७१ को सूची"),
    "today": ("Today", "आजको ठेगाना"), "two": ("This old ward is now in more than one ward.", "यो साविक वडा अहिले एकभन्दा बढी वडामा परेको छ।"),
    "alt": ("Another list says: {t}. Ask the ward office which one is right.", "अर्को सूचीमा {t} छ। कुन ठीक हो, वडा कार्यालयमा सोध्नुहोस्।"),
    "gone": ("The ward number in the old list is not there today. Ask the local office.", "सूचीको वडा नम्बर अहिले छैन। पालिकामा सोध्नुहोस्।"),
    "changed": ("This local level's wards were changed after the list was made, so the number may differ.", "सूची बनेपछि यस पालिकाका वडा फेरिएका छन्, त्यसैले नम्बर फरक हुन सक्छ।"),
    "care": ("From a World Bank team's lists of 2011 and 2014 wards, not a government paper. Later changes may be missing. For official work, ask the ward or local office.",
             "यो विश्व बैंकको टोलीले बनाएको २०६८ र २०७१ का वडाको सूचीबाट हो, सरकारी कागज होइन। पछिका हेरफेर छुटेका हुन सक्छन्। औपचारिक कामका लागि वडा वा पालिका कार्यालयमा सोध्नुहोस्।"),
    "lists": ("The lists", "सूची"), "fail": ("This part did not open. Check your connection and try again.", "यो भाग खुलेन। इन्टरनेट जाँचेर फेरि प्रयास गर्नुहोस्।"), "again": ("Try again", "फेरि प्रयास गर्नुहोस्"),
    "none": ("Not in the list", "सूचीमा छैन"), "wait": ("Opening…", "खुल्दै छ…"),
}


def version():
    h = hashlib.sha256()
    for f in sorted(FOLDER.glob("*.json")):
        h.update(f.read_bytes())
    return h.hexdigest()[:8]


def form_url():
    """The suggestion form's address for visitors (src/home/data/suggest.json). None while there is no form: then nothing about it is shown. An edit link stops the build."""
    u = json.loads(next(p for p in (HERE / "data" / "suggest.json", HERE.parent / "data" / "suggest.json") if p.exists()).read_text(encoding="utf-8")).get("form_url")
    if u: assert u.startswith("https://docs.google.com/forms/d/e/") and u.endswith("/viewform"), "suggest.json: use the visitors' link, not the edit link"
    return u


def tell(site, icon):
    u, t = form_url(), (lambda k: S[k][site.L])
    return (f'<section class="pl-tell" data-rest><div><h2>{t("tell_h")}</h2><p>{t("tell_s")} {t("tell_p")}</p></div>'
            f'<a class="btn line" href="{e(u)}" rel="noopener" target="_blank">{icon("chat")}{t("tell_b")}</a></section>') if u else ""


def way(site, icon):   # the first box on the contact page
    u, t = form_url(), (lambda k: S[k][site.L])
    return (f'<li><a class="way" href="{e(u)}" rel="noopener" target="_blank"><span class="ico">{icon("chat")}</span><span><b>{t("tell_b")}</b>'
            f'<span class="d">{t("tell_s")} {t("tell_p")}</span><span class="go">{t("tell_go")} {icon("arrow")}</span></span></a></li>') if u else ""


def note(site):   # under the boxes of the contact page
    return S["tell_n"][site.L] if form_url() else site.s("ct_note")


def view(site, icon, asset_v, cats, tail):
    """The whole page. `cats`: the offices by category, `tail`: the figures and notes that stand under them, both from build.py."""
    L, s = site.L, site.s
    t = lambda k: S[k][L]
    cats = cats.replace(' focusable="false"', '')   # only old browsers used it, and it is on some ten thousand icons: Google reads the first 2 MB of a page
    old = json.loads((FOLDER / "old.json").read_text(encoding="utf-8"))
    ds = sorted(old["d"], key=lambda d: d[1 + L])
    opts = f'<option value="">{t("pick")}</option>' + "".join(f'<option value="{d[0]}">{e(d[1 + L])}</option>' for d in ds)
    sel = lambda k, name, inner, off="": f'<label class="pl-f"><span>{t(name)}</span><span class="sel"><select data-pl-{k}{off}>{inner}</select>{icon("chev", "i chev")}</span></label>'
    words = e(json.dumps({k: v[L] for k, v in J.items()}, ensure_ascii=False))
    head = (f'<div class="wrap pl-top"><p class="crumbs"><a href="{site.link("home", cur="websites")}">{icon("home")}{s("nav_home")}</a><span aria-hidden="true">/</span><span>{s("nav_dir")}</span></p>'
            f'<h1 class="mp-h">{t("title")}&nbsp;<span class="count">{site.num(site.counts["websites"])}</span></h1>'
            f'<div class="filter"><label class="sr" for="f-websites">{t("label")}</label>{icon("search")}'
            f'<input id="f-websites" type="search" data-filter autocomplete="off" spellcheck="false" placeholder="{t("ph")}"></div>'
            f'<p class="f-line" data-fline hidden></p></div>')
    body = (f'<div class="wrap pb"><div class="pl-hits" data-pl-hits hidden></div>'
            f'<section class="pl" id="map" data-pl data-rest data-v="{version()}" data-words="{words}" aria-label="{t("aria")}">'
            f'<div class="pl-m"><div class="pl-bar" data-pl-bar><b>{s("pl_nepal")}</b></div><div class="pl-fig" data-pl-fig>{site.map_svg(dots=False)}</div></div>'
            f'<div class="pl-s" data-pl-side aria-live="polite"><h2 class="pl-h">{t("tap")}</h2></div></section>'
            f'<noscript><p><a class="btn line" href="{site.site}districts">{t("nojs")}</a></p></noscript>'
            f'<section class="pl-old" id="old" data-pl-old data-rest><div><h2>{t("old_h")}</h2><p>{t("old_p")}</p></div>'
            f'<div class="pl-fs">{sel("d", "old_d", opts)}{sel("u", "old_u", "", " disabled")}{sel("w", "old_w", "", " disabled")}</div>'
            f'<div class="pl-now" data-pl-now aria-live="polite" hidden></div></section>'
            f'{cats}{tell(site, icon)}<p class="map-note" data-rest>{t("src").replace("{lic}", site.base + "assets/map/LICENSES.txt")} {t("private")}</p>{tail}{site.more("websites")}</div>')
    return site.view("websites", head + body) + f'<script src="{site.base}places.js?v={asset_v("places.js")}" defer></script>'
