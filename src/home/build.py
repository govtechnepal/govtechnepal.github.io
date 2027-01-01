#!/usr/bin/env python3
"""Build the GovTech Nepal directory site in English and Nepali: a home page and eight section pages.

  python3 scripts/gen_data.py        # writes data/entries.json, budget.json, impact.json
  python3 scripts/build.py [--multi] [--live] [--out DIR] [--directory-json PATH]
                           [--en-url URL] [--ne-url URL] [--site URL]

Two outputs from the same pages:
  default   one file per language (index.html, ne/index.html). Every page is a view inside it and the
            menu switches views by the address hash (#websites, #budget ...). Used for the private preview.
  --multi   one file per page and language (index.html, websites.html ... and the same under ne/).
            Used for the real site.
--live leaves out the "design preview" bar and adds the canonical and sharing tags.
--en-url / --ne-url set where the language switch points in the one-file build.
--site is the address of the existing GovTech Nepal site for the About, Brand and Contribution guide links
(default: the public address; use ./ when the pages sit inside that site).

Office counts and lists are read from the Nepal Government Directory data at build time, so they follow it.
"""
import html, json, re, sys, urllib.parse
from pathlib import Path
from urllib.parse import urlparse, quote

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from strings import STR, LEVELS, TAGS, COLS, WAYS, PROVINCES, PROVINCE_NE, GROUPS, GROUP_ORDER, CAT_BLURB, MENU, BIG, PLAIN, STAGES, PDESC, FAQ, PGROUPS  # noqa: E402
from strings import SVC_GROUPS, SVC_TILE  # noqa: E402
import app as APP  # noqa: E402
import ask_kb  # noqa: E402
import systems as SY  # noqa: E402
import policy_map as PM  # noqa: E402
import places as PL  # noqa: E402
import holidays as HL  # noqa: E402
import notices as NT  # noqa: E402
import offices as OF  # noqa: E402
from art import ART, HERO  # noqa: E402

sys.path.append(str(HERE.parent))
import tree as TR  # noqa: E402  (which office works under which: src/tree.py)

ROOT = HERE.parent
DATA = HERE / "data" if (HERE / "data").exists() else ROOT / "data"
LIVE = "--live" in sys.argv
MULTI = "--multi" in sys.argv
DIRECTORY_URL = "https://nirajbhusal.github.io/GovTech/directory/"
ISSUES = "https://github.com/nirajbhusal/GovTech/issues/new"
REPO = "https://github.com/nirajbhusal/GovTech"
CANON = "https://govtechnepal.com/"  # the site's address: the custom domain on GitHub Pages; govtechnepal.github.io forwards to it
LOCAL_LEVELS = 753


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


OUT = Path(arg("--out", str(ROOT)))


def asset_v(name):
    """Short tag of a style or script file, so a changed file gets a new address on the live site."""
    import hashlib
    f = OUT / name if (OUT / name).exists() else ROOT / name
    return hashlib.sha1(f.read_bytes()).hexdigest()[:8]


COUNT = json.loads((DATA / "count.json").read_text(encoding="utf-8")) if (DATA / "count.json").exists() else {}  # the anonymous counts; an empty "worker" switches them off, with their text


def count_js():
    """count.js, the anonymous counts: a file of its own, which the browser extension does not take."""
    t = (HERE / "count.template.js").read_text(encoding="utf-8").replace("{{WORKER}}", COUNT["worker"]).replace("{{BEACON}}", COUNT.get("beacon", ""))
    (OUT / "count.js").write_text(t, encoding="utf-8")
    APP.COUNT = "?v=" + asset_v("count.js")


SITE_ARG = arg("--site", "https://govtechnepal.com/")
ST_ICON = {"live": "check", "listed": "list", "unconfirmed": "alert"}
_dj = DATA / "directory.json"
DIR_JSON = Path(arg("--directory-json", str(_dj) if _dj.exists() else "/mnt/project-files/designs/nepal-government-directory/data/directory.json"))
e = lambda s: html.escape(str(s or ""), quote=True)
NE_DIG = str.maketrans("0123456789", "०१२३४५६७८९")
MON_EN = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
MON_NE = "जनवरी फेब्रुअरी मार्च अप्रिल मे जुन जुलाई अगस्ट सेप्टेम्बर अक्टोबर नोभेम्बर डिसेम्बर".split()
# the numbers of the home page and About us, in order: eight, so that four or two in a row leave no empty place; each is counted from the data
GLANCE = ("websites", "services", "forms", "systems", "policies", "initiatives", "budget", "open-source")
PAGE_IDS = [m[0] for m in MENU if MULTI or m[0] not in ("forms", "systems", "holidays", "notices")]  # the one-file preview leaves the forms to the site itself: they need their own files
ART.setdefault("directory", ART["websites"])
for _p in PLAIN:
    ART.setdefault(_p, ART["get-involved"])
COL = {c[0]: c for c in COLS}
# office ids that were merged into another record (the directory's data/changes.json): old id -> the id that is kept
MOVED = {"o-deoc": "o-ocor", "o-ctrc": "o-ocor", "d-iscsirdibs": "d-iscsirdibas-moha", "d-offices-moha": "d-iscgotikhel", "d-daobaglung-moha": "d-iscburtiwang"}
# offices that closed or were merged into a body with no record here: their old address opens the list they stood in
CLOSED = {"o-nitdb": "cat-office", "o-sf-nepalconsulate": "cat-office", "o-za-nepalembassy": "cat-office"}
MEN = {m[0]: m for m in MENU}
CARD_ART = {"Rasuwa Flood Bulletin": "flood", "Gati": "gati", "Bijak": "bijak", "NepType": "neptype"}
# district names that some offices carry in Nepali in the directory data
DIST_ALIAS = {"कास्की": "Kaski", "कैलाली": "Kailali", "दाङ": "Dang", "पर्सा": "Parsa", "बाँके": "Banke", "बारा": "Bara",
              "मोरंग": "Morang", "रुपन्देही": "Rupandehi", "सुनसरी": "Sunsari",
              "Nawalpur": "Nawalparasi (Bardaghat Susta East)", "Parasi": "Nawalparasi (Bardaghat Susta West)"}
DIST_SHORT = {"Nawalparasi (Bardaghat Susta East)": "Nawalparasi East", "Nawalparasi (Bardaghat Susta West)": "Nawalparasi West"}


def dslug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


GENERIC_EN = ("Rural municipality in ", "Municipality in ")  # the directory's stand-in English names for local levels


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def issue(title, lines):
    return ISSUES + "?" + urllib.parse.urlencode({"title": title, "body": "\n".join(lines)})


POSTAL_KIND = {"po": ("Post Office", "हुलाक कार्यालय"), "dpo": ("District Post Office", "जिल्ला हुलाक कार्यालय"),
               "dir": ("Postal Directorate", "हुलाक निर्देशनालय"), "gpo": ("General Post Office", "गोश्वारा हुलाक कार्यालय")}
POSTAL_TYPE = {"rm": ("Rural Municipality", "गाउँपालिका"), "m": ("Municipality", "नगरपालिका"), "sm": ("Sub-Metropolitan City", "उपमहानगरपालिका"),
               "mm": ("Metropolitan City", "महानगरपालिका")}


def icon(name, cls="i"):
    return f'<svg class="{cls}" aria-hidden="true" focusable="false"><use href="#i-{name}"/></svg>'


SYM = {
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="m4 7.5 8 6 8-6"/>',
    "chat": '<path d="M5 5h14a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-7l-4.5 3.5V17H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2z"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M2.5 12h2M19.5 12h2M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4"/>',
    "moon": '<path d="M20 14.5A8 8 0 0 1 9.5 4 8 8 0 1 0 20 14.5z"/>',
    "ext": '<path d="M14 5h5v5"/><path d="M19 5l-8 8"/><path d="M18 14v4a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h4"/>',
    "check": '<circle cx="12" cy="12" r="8.5"/><path d="M8.5 12.2l2.4 2.4 4.6-4.9"/>',
    "info": '<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5"/><path d="M12 7.8v.2"/>',
    "arrow": '<path d="M5 12h14"/><path d="M13 6l6 6-6 6"/>',
    "home": '<path d="M4 11.5 12 4l8 7.5"/><path d="M6 10v9.5h12V10"/><path d="M10 19.5v-5h4v5"/>',
    "grid": '<rect x="4" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.5"/>',
    "users": '<circle cx="9" cy="8.5" r="3.2"/><path d="M3 19.5a6 6 0 0 1 12 0"/><path d="M16 5.6a3.2 3.2 0 0 1 0 5.8"/><path d="M17.5 14.2a6 6 0 0 1 3.5 5.3"/>',
    "close": '<path d="M6 6l12 12M18 6 6 18"/>',
    "federal": '<path d="M3 9.5 12 4l9 5.5"/><path d="M5 10v8M9.5 10v8M14.5 10v8M19 10v8"/><path d="M3 20.5h18"/>',
    "commission": '<path d="M12 3v18M7 21h10"/><path d="M5 7h14"/><path d="M5 7l-3 7a3.2 3.2 0 0 0 6 0z"/><path d="M19 7l-3 7a3.2 3.2 0 0 0 6 0z"/>',
    "office": '<path d="M3 20.5h18"/><path d="M6 20.5V5.5a1 1 0 0 1 1-1h7a1 1 0 0 1 1 1v15"/><path d="M15 10.5h2.5a1 1 0 0 1 1 1v9"/><path d="M9 8.5h3M9 12h3M9 15.5h3"/>',
    "authority": '<path d="M12 3l7.5 3v5.5c0 4.5-3.2 8-7.5 9.5-4.3-1.5-7.5-5-7.5-9.5V6z"/><path d="M9 12l2.2 2.2L15 10"/>',
    "province": '<path d="M9 4 3 6.5v13.5l6-2.5 6 2.5 6-2.5V4l-6 2.5z"/><path d="M9 4v13.5M15 6.5V20"/>',
    "district": '<path d="M12 21s-6.5-5.8-6.5-11a6.5 6.5 0 0 1 13 0c0 5.2-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.4"/>',
    "local": '<path d="M3 20.5h18"/><path d="M5 20.5V9l5-3v14.5"/><path d="M10 20.5V4l9 4v12.5"/><path d="M13.5 9.5h2M13.5 13h2M13.5 16.5h2"/>',
    "org": '<rect x="7" y="7" width="10" height="10" rx="2"/><path d="M10 3.5v3.5M14 3.5v3.5M10 17v3.5M14 17v3.5M3.5 10h3.5M3.5 14h3.5M17 10h3.5M17 14h3.5"/><path d="M10.5 12h3"/>',
    "init": '<rect x="6" y="3" width="12" height="18" rx="2.5"/><path d="M10.5 17.5h3"/><path d="M9.5 9.5l1.8 1.8 3.2-3.4"/>',
    "policy": '<path d="M7 3h8l4 4v13a1 1 0 0 1-1 1H7a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z"/><path d="M15 3v4h4"/><path d="M9 12h6M9 15.5h6M9 8.5h3"/>',
    "star": '<path d="M12 3.5l2.6 5.3 5.9.9-4.2 4.1 1 5.8-5.3-2.8-5.3 2.8 1-5.8L3.5 9.7l5.9-.9z"/>',
    "budget": '<rect x="3" y="6.5" width="18" height="11" rx="2"/><circle cx="12" cy="12" r="2.6"/><path d="M6.5 9.6v.2M17.5 14.2v.2"/>',
    "server": '<rect x="4" y="4" width="16" height="6.5" rx="2"/><rect x="4" y="13.5" width="16" height="6.5" rx="2"/><path d="M7.5 7.25v.01M7.5 16.75v.01M11.5 7.25h5M11.5 16.75h5"/>',
    "code": '<path d="M8.5 7.5 4 12l4.5 4.5M15.5 7.5 20 12l-4.5 4.5"/><path d="M13.5 5.5l-3 13"/>',
    "wrench": '<path d="M14.5 6.5a4 4 0 0 0 5 5l-8 8a2.1 2.1 0 0 1-3-3z"/><path d="M14.5 6.5 17 4"/>',
    "phone": '<path d="M6.5 3.5h3l1.5 4-2 1.5a11 11 0 0 0 6 6l1.5-2 4 1.5v3a2 2 0 0 1-2 2A15.5 15.5 0 0 1 4.5 5.5a2 2 0 0 1 2-2z"/>',
    "chev": '<path d="M6 9.5l6 6 6-6"/>',
    "notice": '<path d="M4 10v4h3.2l8.3 4.2V5.8L7.2 10z"/><path d="M18.6 9.4a3.6 3.6 0 0 1 0 5.2"/><path d="M8.2 14.4l1 5h2.3l-.7-3.7"/>',
    "cal": '<rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/><path d="M8 14h.01M12 14h.01M16 14h.01M8 17h.01M12 17h.01"/>',
    "list": '<path d="M9 7h10M9 12h10M9 17h10"/><path d="M5 7v.01M5 12v.01M5 17v.01"/>',
    "tick": '<path stroke-width="3" d="M7 12.4l3.4 3.4 6.8-7.4"/>',
    "alert": '<path d="M12 4 3.5 19h17z"/><path d="M12 10v4.5M12 16.8v.2"/>',
    "user": '<circle cx="12" cy="8.5" r="3.5"/><path d="M5 20a7 7 0 0 1 14 0"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    "doc": '<path d="M7 3h8l4 4v13a1 1 0 0 1-1 1H7a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z"/><path d="M15 3v4h4"/><path d="M12 10.5v6M9.5 14l2.5 2.5 2.5-2.5"/>',
    "copy": '<rect x="8" y="8" width="11" height="12" rx="2"/><path d="M5 16V6a2 2 0 0 1 2-2h8"/>',
    "share": '<circle cx="6.5" cy="12" r="2.5"/><circle cx="17.5" cy="6" r="2.5"/><circle cx="17.5" cy="18" r="2.5"/><path d="M8.7 10.8l6.6-3.6M8.7 13.2l6.6 3.6"/>',
    "link": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    "globe": '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17"/><path d="M12 3.5c2.6 2.4 3.8 5.2 3.8 8.5s-1.2 6.1-3.8 8.5c-2.6-2.4-3.8-5.2-3.8-8.5S9.4 5.9 12 3.5z"/>',
    "back": '<path d="M19 12H5"/><path d="M11 6l-6 6 6 6"/>',
    "download": '<path d="M12 4v11"/><path d="M7.5 11l4.5 4.5 4.5-4.5"/><path d="M5 19.5h14"/>',
    "card": '<rect x="3" y="5" width="18" height="14" rx="2.5"/><circle cx="8.5" cy="11" r="2"/><path d="M5.8 16a3 3 0 0 1 5.4 0"/><path d="M14 10h4M14 13.5h3"/>',
    "filter": '<path d="M4 6.5h16M7 12h10M10 17.5h4"/>',
    "chart": '<path d="M4 20.5h16"/><path d="M7 17v-5"/><path d="M12 17V6"/><path d="M17 17v-8"/>',
    "swatch": '<path d="M12 3.5c3.2 3.6 5.6 6.4 5.6 9.4a5.6 5.6 0 0 1-11.2 0c0-3 2.4-5.800 5.600-9.400z"/><path d="M9.300 13.500a2.700 2.700 0 0 0 2.700 2.700"/>',
}

SUGGEST = {
    "websites": ("Directory: correction or new office", ["Office name:", "Official website:", "What should change (with the page on the office's own site that shows it):"]),
    "organisations": ("Add a tech organisation", ["Name of the government body (Nepali and English):", "Official website:", "Its role in technology, and the official page that says so:"]),
    "initiatives": ("Add a tech initiative or project", ["Name of the service, platform or system:", "Government office that runs it:", "Official page:", "What it does, in one sentence:"]),
    "policies": ("Add a tech policy or law", ["Title (Nepali and English):", "Type (act, policy, rule, directive):", "Year:", "Official page or PDF:"]),
    "highlighted": ("Add a government-highlighted tech project", ["Project name:", "Where the government highlighted it (event, document, date):", "Official page that shows it:"]),
    "budget": ("Add a tech budget line", ["Fiscal year:", "Amount and what it is for:", "Paragraph or page in the Budget Speech or Red Book:", "Official document link:"]),
    "open-source": ("Submit an open source project for Nepal", ["Project name:", "Repository:", "Licence:", "Who it serves in Nepal:", "Live link, if any:"]),
}


def sprite():
    out = ['<svg xmlns="http://www.w3.org/2000/svg" style="position:absolute;width:0;height:0;overflow:hidden" aria-hidden="true">']
    for k, v in SYM.items():
        out.append(f'<symbol id="i-{k}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{v}</symbol>')
    out.append("</svg>")
    return "".join(out)


PV_AT = {'Koshi': (882, 455), 'Madhesh': (668, 491), 'Bagmati': (657, 386), 'Gandaki': (490, 294), 'Lumbini': (348, 351), 'Karnali': (284, 172), 'Sudurpashchim': (117, 156)}  # where each province's name stands on the map


TAGBOX = '<div class="tags" data-tags></div>'


class Site:
    """Everything for one language."""

    def __init__(self, lang, other_url):
        self.lang = lang
        self.L = 0 if lang == "en" else 1
        self.other = "ne" if lang == "en" else "en"
        self.other_url = other_url
        self.base = "" if lang == "en" else "../"
        self.site = SITE_ARG if SITE_ARG.startswith("./") else SITE_ARG + ("" if lang == "en" else "ne/")
        self.tech = {}
        self.entries, self.budget, self.impact = load("entries.json"), load("budget.json"), load("impact.json")
        self.d = json.loads(DIR_JSON.read_text(encoding="utf-8"))
        self.meta = self.d["meta"]
        self.by = {}
        for x in self.entries["entries"]:
            self.by.setdefault(x["c"], []).append(x)
        self.counts = {"websites": self.meta["total"], "budget": sum(len(y.get("items", [])) for y in self.budget.get("years", []))}
        for cid in COL:
            self.counts.setdefault(cid, len(self.by.get(cid, [])))
        self.counts["initiatives"] += len(self.by["highlighted"])   # the projects the government highlighted stand in focus on that page
        rec = {o["id"]: o for o in self.d["offices"]}
        for x in self.by["organisations"]:   # a category of the offices page: the text goes on the office's card, so nobody is listed twice
            o = self.tech[x["office"]] = rec[x["office"]]
            o["about"] = {"en": x["summary"], "ne": x.get("summary_ne") or x["summary"], "src": [x["src"], x.get("src_ne") or x["src"], x["src_url"]], "on": x["read_on"],
                          "links": [[f["v"], f.get("v_ne") or f["v"], f["href"]] for f in x["facts"] if f["k"] in ("contact", "pages", "system")]}
            o["keywords"] = " ".join(dict.fromkeys((str(o.get("keywords") or "") + " " + x.get("keywords", "") + " " + re.sub(r"[^()]*\(([^)]*)\)|.*", r"\1", x["name"]) + " tech organisation organisations technology body प्रविधि निकाय").split()))
        reg = DATA / "policies.json"
        self.reg = json.loads(reg.read_text(encoding="utf-8"))["entries"] if reg.exists() else []
        self.counts["policies"] += len(self.reg)
        _sv = json.loads((DATA / "services.json").read_text(encoding="utf-8"))
        self.services, self.svc_read, self.svc_note = _sv["services"], _sv["read_on"], _sv["note"]
        _op = json.loads((DATA / "options.json").read_text(encoding="utf-8"))  # the kinds of each service, with price and time
        self.options, self.opt_read = _op["services"], _op["read_on"]
        assert set(self.options) <= {x["id"] for x in self.services}
        self.opt_forms = {f["id"]: f["title"] for f in json.loads((DATA / "forms" / "forms.json").read_text(encoding="utf-8"))["forms"]}
        self.counts["services"] = len(SVC_TILE)  # what the Services page shows: the service cards, the look-ups and the postal codes
        self.stats = json.loads((DATA / "stats.json").read_text(encoding="utf-8"))
        self.counts["data"] = len(self.stats["sets"])
        self.postal = json.loads((DATA / "postal.json").read_text(encoding="utf-8"))
        self.counts["postal"] = len(self.postal["rows"])
        self.forms = [f for f in json.loads((DATA / "forms" / "forms.json").read_text(encoding="utf-8"))["forms"] if f["status"] == "ready"]
        self.counts["forms"] = len(self.forms)
        self.counts["systems"] = len(SY.SYS)
        self.postal_towns = json.loads((DATA / "postal_towns.json").read_text(encoding="utf-8"))
        self.index = []
        self.host_logo = {}   # the site of an office and its logo
        for o in self.d["offices"]:
            if o.get("website") and OF.LOGO.get(o["id"]):
                self.host_logo.setdefault(urlparse(o["website"]).netloc.replace("www.", ""), OF.LOGO[o["id"]])
        self.map = load("map.json")
        self.map_names = {x["name"] for x in self.map["districts"]}
        self.dmap = {x["name"]: x for x in self.map["districts"]}
        self.comp = {}
        assert len(self.map_names) == 77
        # numbers the text quotes, all read from the directory data
        c = self.meta["counts"]
        offices = self.d["offices"]
        with_min = {o.get("province") for o in offices if o.get("group") == "Provincial ministry"}
        self.no_min = [p for p in PROVINCES if p not in with_min]
        names = [PROVINCE_NE[p] if lang == "ne" else p for p in self.no_min]
        joined = (", ".join(names[:-1]) + (" र " if lang == "ne" else " and ") + names[-1]) if len(names) > 1 else "".join(names)
        GROUPS.update({k: tuple(v) for k, v in (self.meta.get("groups") or {}).items() if k not in GROUPS})  # names of newer groups come with the data
        self.ticks = sum(OF.ticked(o) for o in self.d["offices"])
        self.f = {"total": self.num(self.meta["total"]), "n": self.num(self.meta["total"]), "live": self.num(sum(v["live"] for v in c.values())),
                  "listed": self.num(sum(v["listed"] for v in c.values())), "unc": self.num(sum(v["unconfirmed"] for v in c.values())),
                  "local": self.num(c["local"]["total"]), "all_local": self.num(LOCAL_LEVELS),
                  "dept": self.num(sum(1 for o in offices if o.get("group") == "Department and service")),
                  "date": self.date(self.meta["read_on"]), "names": joined,
                  "cats": self.num(sum(1 for k in LEVELS if c.get(k, {}).get("total")) + 1), "offices": self.num(c.get("office", {}).get("total", 0)),
                  "off_live": self.num(c.get("office", {}).get("live", 0)), "off_listed": self.num(c.get("office", {}).get("listed", 0)),
                  "local_contact": self.num(sum(1 for o in offices if o["cat"] == "local" and (o.get("phones") or o.get("emails")))),
                  "local_noweb": self.num(sum(1 for o in offices if o["cat"] == "local" and not o.get("website")))}
        self.local_all = c["local"]["total"] >= LOCAL_LEVELS
        self.f["local_note"] = STR["ln_all" if self.local_all else "ln_some"][self.L].format(**self.f)
        # "Linked by the Ministry of Finance" -> the ministry's own name, in the page's language where the data has it
        ne_name = {o["name_en"]: o["name_ne"] for o in offices if o["cat"] == "federal" and o.get("name_ne")}
        ne_name.update({"Supreme Court": "सर्वोच्च अदालत", "Office of Prime Minister and Council of Ministers": "प्रधानमन्त्री तथा मन्त्रिपरिषद्को कार्यालय"})

        def linked(g):
            """The heading an office group goes under: its ministry, whether the data says "under" or "linked by"."""
            if g.startswith("Nepal's missions abroad"):
                return STR["off_missions"][self.L]
            body = g
            for pre in ("Under the ", "Linked by the "):
                if g.startswith(pre):
                    body = g[len(pre):]
            return ne_name.get(body, body) if lang == "ne" else body
        self.linked = linked
        self.stat_n = [self.meta["total"], sum(v["live"] for v in c.values()), self.meta["people"], self.meta["numbers"]]

    # ---------------------------------------------------------------- small helpers
    def s(self, k):
        t = STR[k][self.L]
        return t.replace("{postal}", self.num(len(self.postal["rows"]))) if "{postal}" in t else t

    def sf(self, k):
        return STR[k][self.L].format(**self.f)

    def num(self, n):
        return str(n) if self.lang == "en" else str(n).translate(NE_DIG)

    def big(self, n):
        """A large figure with separators: 29,822,497 in English, २,९८,२२,४९७ in Nepali (lakh and crore grouping)."""
        if self.lang == "en":
            return f"{n:,}"
        d = str(n)
        head, tail = d[:-3], d[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        return ",".join(parts + [tail]).translate(NE_DIG)

    def date(self, iso):
        y, m, d = iso.split("-")
        return f"{int(d)} {MON_EN[int(m) - 1]} {y}" if self.lang == "en" else f"{y} {MON_NE[int(m) - 1]} {int(d)}".translate(NE_DIG)

    def pick(self, v):
        return v[self.lang] if isinstance(v, dict) else v

    def file(self, pid):
        if pid == "home":
            return "./" if LIVE else "index.html"
        return pid + ".html"

    def link(self, pid, frag="", cur=None):
        """Address of a page (or of an element on it) from the page `cur`."""
        if not MULTI:
            if pid in ("forms", "systems", "holidays", "notices"):
                return CANON + ("" if self.lang == "en" else "ne/") + pid + ".html" + ("#" + frag if frag else "")
            return "#" + (frag or pid)
        if cur == pid and frag:
            return "#" + frag
        return self.file(pid) + ("#" + frag if frag else "")

    FOOT = (("f_svc", ("services", "forms", "notices", "holidays", "systems", "postal")), ("f_dir", ("directory", "websites")),
            ("f_pol", ("policies", "budget", "data", "initiatives")),
            ("f_gtn", ("about", "get-involved", "contact", "open-source", "impact", "brand", "how-search-works")))

    def footer(self, up="", ab=None):
        """The one footer of every page. `up` leads from the page to the pages of its language, `ab` to the site's root. A new page must be given a group in FOOT.
        The date stands alone in p.muted: feed/ reads it there."""
        s, ab = self.s, self.base if ab is None else ab
        assert set(PAGE_IDS) - {"home"} <= {p for _, g in self.FOOT for p in g}, set(PAGE_IDS) - {"home"} - {p for _, g in self.FOOT for p in g}
        cols = "".join(f'<div><h2 class="f-h">{e(s(k))}</h2><ul>' + "".join(f'<li><a href="{up + self.link(p)}">{e(MEN[p][3][self.L])}</a></li>' for p in g if p in PAGE_IDS or not MULTI)
                       + (f'<li><a href="{up + self.link("websites", "cat-tech")}">{s("w_tech")}</a></li>' if k == "f_dir" and MULTI else "")
                       + ('<li><a href="https://github.com/nirajbhusal/GovTech" rel="noopener" target="_blank">GitHub</a></li>' if k == "f_gtn" else "")
                       + (f'<li><a href="{up + self.link("about", "counts")}">{s("pv_foot")}</a></li>' if k == "f_gtn" and LIVE and MULTI and COUNT.get("worker") else "") + "</ul></div>" for k, g in self.FOOT)
        logo = lambda c, f, t: f'<img class="logo {c}" src="{ab}assets/logo-wide-{f}.svg" width="156" height="36" alt="{t}"' + (' aria-hidden="true">' if not t else ">")
        return (f'<footer class="foot"><div class="wrap"><div class="f-top"><div class="f-who">{logo("l-light", "colour", "GovTech Nepal")}{logo("l-dark", "reversed", "")}<p class="f-disc">{s("foot_note")}</p></div>'
                f'<nav class="f-cols" aria-label="{s("f_nav")}">{cols}</nav></div>'
                f'<div class="f-end"><p class="f-line">GovTech Nepal <span class="sep">|</span> Niraj Bhusal</p><p class="muted">{e(s("foot_read").format(date=self.date(self.meta["read_on"])))}</p></div></div></footer>')

    def lang_link(self, cur):
        if not MULTI:
            return self.other_url
        f = self.file(cur)
        f = "" if f == "./" else f
        return ("ne/" + f) if self.lang == "en" else ("../" + f)

    def title(self, pid):
        if pid == "home":
            return self.s("title_live") if LIVE else self.s("title")
        t = self.s(PLAIN[pid][0]) if pid in PLAIN else self.s("gi_title") if pid == "get-involved" else MEN[pid][3][self.L] if pid == "directory" else COL[pid][1][self.L]
        return f'{t} · {self.s("title_site")}'

    def pdesc(self, pid):
        """What a search engine and a link preview say about a page."""
        if pid in PDESC:
            return PDESC[pid][self.L].format(**self.f)
        if pid in PLAIN:
            return self.s(PLAIN[pid][2])
        return COL[pid][4][self.L] if pid in COL else self.s("desc")

    # ---------------------------------------------------------------- offices
    def names(self, o):
        """Name to show first, name in the other language, and the language of the first."""
        en, ne = o.get("name_en", ""), o.get("name_ne", "")
        generic = en.startswith(GENERIC_EN)
        if self.lang == "ne" or (generic and ne):
            first, second, fl = (ne or en), ("" if generic else en), "ne"
        else:
            first, second, fl = (en or ne), ne, "en"
        return first, ("" if second == first else second), fl

    def dist_of(self, o):
        """The map district of an office, when it has one."""
        return self.dmap.get(DIST_ALIAS.get(o.get("district", ""), o.get("district", "")))

    def glabel(self, o):
        g = o.get("group", "")
        return self.linked(g) if o["cat"] == "office" else GROUPS.get(g, (g, g))[self.L]

    def place(self, o):
        x, pv = self.dist_of(o), o.get("province", "")
        return ", ".join(v for v in (self.dname(x) if x else o.get("district", ""), self.pname(pv) if pv in PROVINCE_NE else "") if v)

    def office_href(self, o):
        """The page of one office: beside the pages on the real site, the public address from a preview."""
        return f'o/{o["id"]}.html' if MULTI else f'{CANON}{"" if self.lang == "en" else "ne/"}o/{o["id"]}.html'

    # ---------------------------------------------------------------- shared pieces
    def card(self, x, cid):
        lang, s = self.lang, self.s
        primary = x["name_ne"] if (lang == "ne" and x.get("name_ne")) else x["name"]
        second = x["name"] if (lang == "ne" and x.get("name_ne")) else x.get("name_ne", "")
        title = e(primary)
        if x.get("url"):
            title = f'<a href="{e(x["url"])}" rel="noopener" target="_blank">{title}{icon("ext")}</a>'
        tag = x.get("tag", "")
        tag_show = TAGS.get(tag, tag) if lang == "ne" else tag
        by = (x.get("by_ne") or x.get("by")) if lang == "ne" else x.get("by")
        summary = (x.get("summary_ne") or x.get("summary")) if lang == "ne" else x.get("summary")
        q = " ".join(str(x.get(k, "")) for k in ("name", "name_ne", "tag", "by", "by_ne", "summary", "summary_ne", "meta", "keywords", "contrib")).lower() + " " + tag_show.lower()
        q = " ".join(q.split())
        self.index.append([cid, primary, " · ".join(v for v in (tag_show, by) if v), x.get("url", ""), q])
        _, _, ic, tone, _ = COL[cid]
        p = [f'<article class="card{" feat" if x.get("featured") else ""}" data-tag="{e(tag_show)}" data-q="{e(q)}">']
        if x["name"] in CARD_ART:
            p.append(f'<div class="thumb">{ART[CARD_ART[x["name"]]]}</div>')
        unc = f'<span class="st st-unconfirmed">{icon("alert")}{s("st_unconfirmed")}</span>' if x.get("status") == "unconfirmed" else ""
        p.append(f'<div class="c-top"><span class="ico sm {tone}">{icon(ic)}</span>' + (f'<span class="pill">{e(tag_show)}</span>' if tag_show else "") + unc + "</div>")
        p.append(f"<h3>{title}</h3>")
        if second:
            p.append(f'<p class="ne" lang="{self.other}">{e(second)}</p>')
        if by:
            p.append(f'<p class="by">{e(by)}</p>')
        if summary:
            p.append(f'<p class="sum">{e(summary)}</p>')
        if x.get("meta"):
            p.append(f'<p class="meta">{e(x["meta"])}</p>')
        if x.get("contrib"):
            who = s("nb_name") if x["contrib"] == "Niraj Bhusal" else x["contrib"]
            who = f'<a href="{e(x["contrib_url"])}" rel="noopener" target="_blank">{e(who)}</a>' if x.get("contrib_url") else e(who)
            p.append(f'<p class="who">{icon("user")}<span>{s("contrib")}: {who}</span></p>')
        src = e((x.get("src_ne") or x.get("src")) if lang == "ne" else x.get("src"))
        if x.get("src_url"):
            src = f'<a href="{e(x["src_url"])}" rel="noopener" target="_blank">{src}</a>'
        if x.get("status") == "unconfirmed":
            p.append(f'<p class="src warn">{icon("alert")}<span>{s("source")}: {src}, {s("read")} {e(self.date(x["read_on"]))}</span></p></article>')
        else:
            p.append(f'<p class="src">{icon("check")}<span>{s("source")}: {src}, {s("read")} {e(self.date(x["read_on"]))}</span></p></article>')
        return "".join(p)

    def entry_card(self, x, cid, page=None):
        """The one card format of every section: pills, name, other-language name, summary, a list of facts,
        a button to the website and a line that says where and when it was read. A logo shows only when the entry has one."""
        lang, s = self.lang, self.s
        primary = x["name_ne"] if (lang == "ne" and x.get("name_ne")) else x["name"]
        second = x["name"] if (lang == "ne" and x.get("name_ne")) else x.get("name_ne", "")
        tag = x.get("tag", "")
        tag_show = TAGS.get(tag, tag) if lang == "ne" else tag
        by = (x.get("by_ne") or x.get("by")) if lang == "ne" else x.get("by")
        summary = (x.get("summary_ne") or x.get("summary")) if lang == "ne" else x.get("summary")
        facts = x.get("facts", [])
        q = " ".join(str(x.get(k, "")) for k in ("name", "name_ne", "tag", "by", "by_ne", "summary", "summary_ne", "meta", "keywords", "contrib")).lower() + " " + tag_show.lower()
        q = " ".join((q + " " + " ".join(f["v"] + " " + f.get("v_ne", "") for f in facts).lower()).split())
        self.index.append([page or cid, primary, " · ".join(v for v in (tag_show, by) if v), x.get("url", ""), q])
        url = x.get("url", "")
        host = urlparse(url).netloc.replace("www.", "") if url else ""
        unc = x.get("status") == "unconfirmed"
        logo = f'<span class="org-logo has{" w" if x["logo"].endswith("-w.png") else ""}"><img src="{self.base}assets/logos/{x["logo"]}" width="64" height="64" alt="" loading="lazy"></span>' if x.get("logo") else ""
        if not logo and cid in ("organisations", "initiatives", "open-source"):
            k = self.host_logo.get(host)
            logo = (f'<span class="org-logo has{" w" if OF.wide(OF.LOGOS[k]) else ""}"><img src="{self.base}assets/off/{k}.webp" alt="" width="{OF.LOGOS[k]["w"]}" height="{OF.LOGOS[k]["h"]}" loading="lazy" decoding="async"></span>' if k
                    else f'<span class="org-logo"><span class="ico">{icon("code" if cid == "open-source" else "server")}</span></span>')
        stage = STAGES[x["stage"]][self.L] if x.get("stage") in STAGES else ""
        pills = ((f'<span class="pill">{e(tag_show)}</span>' if tag_show else "") + (f'<span class="pill stage sg-{x["stage"]}">{e(stage)}</span>' if stage else "")
                 + (f'<span class="st st-unconfirmed">{icon("alert")}{s("st_unconfirmed")}</span>' if unc else ""))
        rows = []
        if by:
            key = "i_under" if cid == "organisations" else ("i_status" if x.get("by") in ("Live", "Early build") else "i_by")
            rows.append(f'<div><dt>{s(key)}</dt><dd>{e(by)}</dd></div>')
        for f in facts:
            v = e((f.get("v_ne") or f["v"]) if lang == "ne" else f["v"])
            if f["k"] in ("phone", "fax"):
                v = OF.digits(v, lang)
            if f.get("href"):
                ext = "" if f["href"].startswith(("tel:", "mailto:")) else ' rel="noopener" target="_blank"'
                v = f'<a href="{e(f["href"])}"{ext}>{v}</a>'
            rows.append(f'<div><dt>{s("i_" + f["k"])}</dt><dd>{v}</dd></div>')
        if x.get("meta"):
            rows.append(f'<div><dt>{s("i_repo")}</dt><dd>{e(self.repo_line(x["meta"]))}</dd></div>')
        if x.get("contrib"):
            who = s("nb_name") if x["contrib"] == "Niraj Bhusal" else x["contrib"]
            who = f'<a href="{e(x["contrib_url"])}" rel="noopener" target="_blank">{e(who)}</a>' if x.get("contrib_url") else e(who)
            rows.append(f'<div><dt>{s("i_by" if cid == "open-source" else "i_contrib")}</dt><dd>{who}</dd></div>')
        dl = f'<dl class="org-facts">{"".join(rows)}</dl>' if rows else ""
        when = e(self.date(x["read_on"]))
        if cid == "organisations":
            chk = (f'<p class="org-chk warn">{icon("alert")}<span>{s("org_listed")} · {when}</span></p>' if unc
                   else f'<p class="org-chk">{icon("check")}<span>{s("org_checked")} · {when}</span></p>')
        else:
            src = e((x.get("src_ne") or x.get("src")) if lang == "ne" else x.get("src"))
            if x.get("src_url"):
                src = f'<a href="{e(x["src_url"])}" rel="noopener" target="_blank">{src}</a>'
            chk = f'<p class="org-chk{" warn" if unc else ""}">{icon("alert" if unc else "check")}<span>{s("source")}: {src}, {s("read")} {when}</span></p>'
        title = f'<a class="org-link" href="{e(url)}" rel="noopener" target="_blank">{e(primary)}</a>' if url else e(primary)
        cta = f'<p class="org-cta"><span class="btn line sm" aria-hidden="true">{s("org_visit")} {e(host)} {icon("ext")}</span></p>' if url else ""
        return (f'<article class="card org{" feat" if x.get("featured") else ""}" data-tag="{e(tag_show)}"{(" data-stage=" + chr(34) + e(stage) + chr(34)) if stage else ""} data-q="{e(q)}">'
                f'<div class="org-head">{logo}<div class="org-t"><div class="org-pills">{pills}</div><h3>{title}</h3>'
                + (f'<p class="ne" lang="{self.other}">{e(second)}</p>' if second else "") + "</div></div>"
                + (f'<p class="sum">{e(summary)}</p>' if summary else "") + dl + cta + chk + "</article>")

    def policy_card(self, x):
        """One line of the policy register: tag, status, name, the other-language name, what the source showed, the source."""
        lang, s = self.lang, self.s
        primary = x["name_ne"] if (lang == "ne" and x.get("name_ne")) else x["name"]
        second = x["name"] if (lang == "ne" and x.get("name_ne")) else x.get("name_ne", "")
        tag_show = TAGS.get(x["tag"], x["tag"]) if lang == "ne" else x["tag"]
        stage = STAGES[x["stage"]][self.L]
        by = (x.get("by_ne") or x.get("by")) if lang == "ne" else x.get("by")
        group = PGROUPS[x["group"]][self.L]
        q = " ".join(" ".join(str(v) for v in (x["name"], x["name_ne"], x["tag"], tag_show, stage, by, x.get("year", ""), group, x.get("keywords", ""))).lower().split())
        self.index.append(["policies", primary, " · ".join(v for v in (tag_show, stage) if v), x["url"], q])
        pills = ("" if tag_show == stage else f'<span class="pill">{e(tag_show)}</span>') + f'<span class="pill stage sg-{x["stage"]}">{e(stage)}</span>'
        first = re.split(r"(?<=[a-z0-9\)\"])\. (?=[A-Z])", x.get("detail", ""), maxsplit=1)[0].rstrip(".")
        if len(first) > 190:
            first = first[:190].rsplit(" ", 1)[0].rstrip(",;:") + " ..."
        detail = f'<p class="pol-d">{e(first)}.</p>' if (lang == "en" and first) else ""
        if x.get("summary"):  # what the document says, in two sentences
            two = re.split(r"(?<=[.\u0964]) ", x["summary_ne"] if lang == "ne" else x["summary"])[:2]
            detail = f'<p class="pol-d">{e(" ".join(two))}</p>'
        rel = ""
        if x.get("related"):  # another entry of the register that this one hangs together with
            r = next(y for y in self.reg if y["id"] == x["related"])
            rel = f'<p class="pol-d pol-rel"><b>{s("pol_rel")}:</b> <a href="{e(r["url"])}" rel="noopener" target="_blank">{e(r["name_ne"] if lang == "ne" else r["name"])}</a></p>'
        notes = [s("pol_listed")] if x.get("listed_only") else []
        if lang == "en" and x.get("translated") and x.get("name_ne"):
            notes.append(s("pol_tr"))
        src = f'<a href="{e(x["src_url"])}" rel="noopener" target="_blank">{e(x["src"].replace("www.", ""))}</a>'
        chk = (f'<p class="org-chk">{icon("check")}<span>{s("source")}: {src}, {s("read")} {e(self.date(x["read_on"]))}'
               + (". " + e("; ".join(notes)).capitalize() if notes else "") + "</span></p>")
        return (f'<article class="card org pol" data-tag="{e(tag_show)}" data-stage="{e(stage)}" data-q="{e(q)}">'
                f'<div class="org-pills">{pills}</div><h3><a class="org-link" href="{e(x["url"])}" rel="noopener" target="_blank">{e(primary)}</a></h3>'
                + (f'<p class="ne" lang="{self.other}">{e(second)}</p>' if second else "") + detail + rel + chk + "</article>")

    def policy_register(self):
        """Every document of data/policies.json, in groups that open; the page's search box and status buttons reach inside."""
        if not self.reg:
            return ""
        s, out = self.s, []
        for g in PGROUPS:
            rows = [x for x in self.reg if x["group"] == g]
            if not rows:
                continue
            out.append(f'<details class="pgr" data-grp id="pg-{g}"><summary><span class="pg-t">{e(PGROUPS[g][self.L])}</span>'
                       f'<span class="n">{self.num(len(rows))}</span>{icon("chev", "i chev")}</summary>'
                       f'<div class="grid pg-grid">{"".join(self.policy_card(x) for x in rows)}</div></details>')
        return (f'<div class="pol-reg"><h2 class="pol-h">{s("pol_reg_h")}</h2><p class="pol-p">{s("pol_reg_p")}</p>{"".join(out)}</div>')

    def policies_view(self):
        """The policies page with its subjects and families (policy_map.py). The one-file preview keeps the plain list above."""
        s = self.s
        self.index = [r for r in self.index if r[0] != "policies"]
        _, titles, *_, blurbs = COL["policies"]
        head = self.page_head("policies", titles[self.L], "", s("pol_blurb"), self.counts["policies"], with_filter=False).replace('</div><div class="art">', '{BAR}</div><div class="art">', 1)
        t, lines = SUGGEST["policies"]
        return PM.view(self, icon, asset_v, STAGES, TAGS, head, self.faq_html("policies", "faq-in", only="money"), issue(t, lines))

    def add_card(self, cid, label):
        t, lines = SUGGEST[cid]
        return (f'<div class="card add"><span class="ico sm">{icon("plus")}</span><p><b>{self.s("add_b")}</b> {self.s("add_p")}</p>'
                f'<a href="{e(issue(t, lines))}" rel="noopener" target="_blank">{e(label)} {icon("arrow")}</a></div>')

    def under_line(self, i, cls="o-uh"):
        """"7 departments, 175 offices", leading to the chart. Empty for an office with none below it."""
        g = self.under["u"].get(i)
        return f'<a class="{cls}" href="{self.chart_at(g["at"])}">{TR.said(g["n"], self.lang, self.num)}</a>' if g else ""

    def chart_at(self, at):
        return "structure.html?" + e(at) if MULTI else f'{CANON}{"" if self.lang == "en" else "ne/"}structure?{e(at)}'

    def under_list(self, i):
        """The departments of a ministry, or the ministries of a province, each with the number of its offices."""
        g = self.under["u"].get(i)
        if not g or not g.get("k") or "&" in g["at"]:
            return ""
        li = ""
        for k in g["k"]:
            x = self.under_x[k[0]] if k[0] else None
            name = (x["n"] if x else k[2:4])[self.L] or (x["n"] if x else k[2:4])[0]
            name = TR.short(name, self.lang) if i.endswith("-ocmcm") else name
            li += "<li>" + (f'<a href="{self.office_href({"id": k[0]})}" data-card data-id="{e(k[0])}">{e(name)}</a>' if k[0] else f"<span>{e(name)}</span>") + (f" <b>{self.num(k[1])}</b>" if k[1] else "") + "</li>"
        if g.get("s"):
            li += f'<li><span>{self.s("u_own")}</span> <b>{self.num(g["s"])}</b></li>'
        return f'<ul class="o-un" aria-label="{e(self.s("u_min" if i.endswith("-ocmcm") else "u_dep"))}">{li}</ul>'

    def office_row(self, o, extra=""):
        """An office in a list: name, place, first phone, email and website on the face; the whole card opens as a pop-up."""
        s = self.s
        first, second, first_lang = self.names(o)
        en, ne = o.get("name_en", ""), o.get("name_ne", "")
        prov = o.get("province", "")
        w = o.get("website", "")
        host = OF.host(w)
        g = GROUPS.get(o.get("group", ""), (o.get("group", ""), ""))
        x = self.dist_of(o)
        phones = [p for p in (o.get("phones") or []) if p.get("number")]
        emails = [m["email"].strip() for m in (o.get("emails") or []) if m.get("email")]
        q = " ".join([en, ne, prov, PROVINCE_NE.get(prov, ""), o.get("district", ""), x["ne"] if x else "", g[0], g[1], o.get("group", ""), LEVELS[o["cat"]][0], LEVELS[o["cat"]][1], host,
                      " ".join(OF.clean(p["number"]) for p in phones[:2]), " ".join(emails[:1]), str(o.get("keywords") or "")]).lower()
        q = " ".join(dict.fromkeys(q.split()))   # each word once: the page is read by search engines up to 2 MB
        st = o["status"]
        second_lang = "en" if first_lang == "ne" else "ne"
        sec = f'<span lang="{second_lang}">{e(second)}</span>' if second else ""
        line = " · ".join(v for v in (self.glabel(o) if o["cat"] in ("local", "district", "province", "office") else "", self.place(o)) if v)
        ex = f'<span class="o-x">{e(line)}</span>' if line else ""
        fl = f' lang="{first_lang}"' if first_lang != self.lang else ""
        facts = []
        if phones:
            th, num = OF.tel_href(phones[0]["number"], phones[0].get("tel")), e(OF.digits(OF.clean(phones[0]["number"]), self.lang))
            facts.append(f'<li>{icon("phone")}' + (f'<a href="{e(th)}">{num}</a>' if th else f"<span>{num}</span>") + "</li>")
        if emails:
            facts.append(f'<li>{icon("mail")}<a href="mailto:{e(emails[0])}">{e(emails[0])}</a></li>')
        facts.append(f'<li>{icon("globe")}<a class="o-site" href="{e(w)}" rel="noopener" target="_blank">{e(host)}</a></li>' if w and not OF.web_note(o)
                     else f'<li>{icon("globe")}<span><a class="o-site" href="{e(w)}" rel="noopener nofollow" target="_blank">{e(host)} *</a><small class="oc-wn">* {e(OF.web_note(o)[self.lang])}</small></span></li>' if w
                     else f'<li class="none-yet">{icon("globe")}<span>{s("w_nosite")}</span></li>')
        un = self.under_line(o["id"])
        if un:
            facts.append(f'<li class="o-ul">{icon("federal")}{un}</li>')
        at = f' data-pv="{dslug(prov)}"' if prov in PROVINCE_NE else ""
        if o["cat"] in ("district", "local") and x:
            at += f' data-dist="{dslug(x["name"])}"'
        if o["cat"] in ("district", "local"):
            at += f' data-g="{dslug(o.get("group", ""))}"'
        if OF.ticked(o):  # home.js puts the tick beside the name
            at += f' data-k="{e(o["read_on"])}"' + (f' data-kp="{OF.shared_site(o)}"' if OF.shared_site(o) else "")
        chip = "" if st == "live" else f'<span class="st st-{st}">{icon(ST_ICON[st])}{s("st_" + st)}</span>'
        return (f'<li class="o-row" data-id="{e(o["id"])}" data-q="{e(q)}"{at}><div class="o-head">{self.office_logo(o, "ico sm")}<div class="o-name"><b{fl}>{e(first)}</b>{sec}{ex}</div></div>'
                f'<ul class="o-facts">{"".join(facts)}</ul>{self.under_list(o["id"])}'
                f'<div class="o-meta">{chip}'
                f'<a class="o-card" href="{self.office_href(o)}" data-card>{icon("card")}{s("c_open")}</a></div></li>')

    def office_logo(self, o, cls, up=""):
        """The office's own logo (data/office-logos.json), small and loaded only when it comes into view; the sign of its kind where there is none."""
        k = OF.LOGO.get(o["id"])
        if not k:
            return f'<span class="{cls}">{icon(o["cat"])}</span>'
        v = OF.LOGOS[k]
        return f'<span class="{cls} lgo{" w" if OF.wide(v) else ""}"><img src="{up}{self.base}assets/off/{k}.webp" alt="" width="{v["w"]}" height="{v["h"]}" loading="lazy" decoding="async"></span>'

    def subgroup(self, title, rows, extra=None, top=""):
        return (f'<div class="sub" data-sub><h3>{e(title)} <span class="n">{self.num(len(rows))}</span></h3>{self.under_line(top, "sub-u")}'
                f'<ul class="o-list">{"".join(self.office_row(o, extra(o) if extra else "") for o in rows)}</ul></div>')

    # ---------------------------------------------------------------- district map
    def pname(self, pv):
        return (PROVINCE_NE[pv] + " प्रदेश") if self.lang == "ne" else (pv + " Province")

    def dname(self, x):
        return x["ne"] if self.lang == "ne" else DIST_SHORT.get(x["name"], x["name"])

    # three blue tints, so that no two neighbouring provinces share one
    PV_FILL = ["#C6D8F8", "#E1EBFC", "#A9C2F2", "#C6D8F8", "#E1EBFC", "#A9C2F2", "#C6D8F8"]

    def dist_counts(self):
        """Offices tied to each map district, by the same rule the office cards use."""
        if not hasattr(self, "_dn"):
            dn = {}
            for o in self.d["offices"]:
                dist = DIST_ALIAS.get(o.get("district", ""), o.get("district", ""))
                if o["cat"] in ("district", "local") and dist in self.map_names:
                    dn[dslug(dist)] = dn.get(dslug(dist), 0) + 1
            self._dn = dn
        return self._dn

    def dist_opts(self):
        opts = ""
        for pv in PROVINCES:
            ds = sorted((x for x in self.map["districts"] if x["prov"] == pv), key=lambda x: self.dname(x))
            opts += f'<optgroup label="{e(self.pname(pv))}">' + "".join(f'<option value="{dslug(x["name"])}">{e(self.dname(x))}</option>' for x in ds) + "</optgroup>"
        return opts

    def hero_map(self):
        """The live map in the home page's first section: it walks through the districts, a tap opens a district's offices in a pop-up."""
        s = self.s
        return (f'<div class="hero-map" data-hmap>'
                f'<p class="hm-h">{s("map_h")}</p>'
                f'<div class="hm-fig">{self.map_svg(dots=False, pin=True)}</div>'
                f'<p class="hm-live" aria-live="polite" data-hmap-live>{icon("province")}<span>{s("pl_hint")}</span></p>'
                f'<div class="picker" data-picker></div></div>')

    def map_svg(self, dots=True, pin=False):
        m = self.map
        dn = self.dist_counts()
        pi = {p: i + 1 for i, p in enumerate(PROVINCES)}
        paths = "".join(
            f'<path class="dt pv{pi[x["prov"]]}" fill="{self.PV_FILL[pi[x["prov"]] - 1]}" stroke="#6F8FD6" stroke-width=".7" d="{x["d"]}" data-d="{dslug(x["name"])}" data-n="{dn.get(dslug(x["name"]), 0)}" '
            f'data-cx="{x["cx"]}" data-cy="{x["cy"]}" data-name="{e(self.dname(x))}" data-prov="{e(self.pname(x["prov"]))}">'
            f'<title>{e(self.dname(x))}, {e(self.pname(x["prov"]))}</title></path>' for x in m["districts"])
        dots = "".join(f'<circle cx="{x["cx"]}" cy="{x["cy"]}" r="3" fill="#DC143C"/>' for x in m["districts"]) if dots else ""
        pin = '<g class="np-pin" aria-hidden="true"><circle class="pin-ring" r="13"/><circle class="pin-dot" r="5"/></g>' if pin else ""
        return (f'<svg class="np" viewBox="0 0 {m["w"]} {m["h"]}" role="img" aria-label="{self.s("map_aria")}">{paths}'
                f'<g class="np-dots" aria-hidden="true">{dots}</g>{pin}</svg>')

    def map_mini(self):
        m = self.map
        paths = "".join(f'<path class="pv{i + 1}" fill="{self.PV_FILL[i]}" stroke="#fff" stroke-width="2" d="{p["d"]}"/>' for i, p in enumerate(m["provinces"]))
        dots = "".join(f'<circle cx="{x["cx"]}" cy="{x["cy"]}" r="3.4" fill="#DC143C"/>' for x in m["districts"])
        return (f'<svg class="np mini" viewBox="0 0 {m["w"]} {m["h"]}" role="img" aria-label="{self.s("map_aria")}">{paths}'
                f'<g class="np-dots" aria-hidden="true">{dots}</g></svg>')

    def map_legend(self):
        return '<ul class="map-legend">' + "".join(f'<li><i class="sw pv{i + 1}" style="background:{self.PV_FILL[i]}"></i>{e(self.pname(p))}</li>' for i, p in enumerate(PROVINCES)) + "</ul>"

    def level_tiles(self, cur):
        c = self.meta["counts"]
        return "".join(
            f'<a class="lv" href="{self.link("websites", "cat-" + k, cur)}" data-open="cat-{k}"><span class="ico">{icon(k)}</span>'
            f'<span><b>{LEVELS[k][self.L]}</b><i lang="{self.other}">{LEVELS[k][1 - self.L]}</i></span><span class="n">{self.num(c[k]["total"])}</span></a>'
            for k in LEVELS) + (f'<a class="lv" href="{self.link("websites", "cat-tech", cur)}" data-open="cat-tech"><span class="ico">{icon("org")}</span>'
                                f'<span><b>{self.s("w_tech")}</b><i lang="{self.other}">{STR["w_tech"][1 - self.L]}</i></span><span class="n">{self.num(len(self.tech))}</span></a>')

    def tech_cat(self):
        """The tech organisations: a tile for each, which opens the office's own card. Every one of them also stands in the category it belongs to."""
        s, L = self.s, self.L
        t = []
        for x in self.by["organisations"]:
            o = self.tech[x["office"]]
            first, _, fl = self.names(o)
            tip = e(s("tk_t").format(date=self.date(o["read_on"])))
            tk = f' <span class="tk" role="img" aria-label="{tip}" title="{tip}">{icon("tick")}</span>' if OF.ticked(o) else ""
            t.append(f'<a class="dc tc" href="{self.office_href(o)}" data-card data-id="{e(o["id"])}">{self.office_logo(o, "ico sm")}<span><b{(" lang=" + chr(34) + fl + chr(34)) if fl != self.lang else ""}>{e(first)}{tk}</b>'
                     f'<small>{e(TAGS.get(x["tag"], x["tag"]) if self.lang == "ne" else x["tag"])}</small></span></a>')
        return (f'<details class="cat" id="cat-tech"><summary><span class="ico">{icon("org")}</span><span class="c-t"><b>{s("w_tech")} <i lang="{self.other}">{STR["w_tech"][1 - L]}</i></b><small>{s("w_tech_p")}</small></span>'
                f'<span class="n">{self.num(len(t))}</span>{icon("chev", "i chev")}</summary><div class="cat-body"><div class="dg tg">{"".join(t)}</div></div></details>')

    def district_kinds(self):
        """The kinds of office in the districts, in the order people need them: administration first, then as the directory's data lists them."""
        have = {o.get("group", "") for o in self.d["offices"] if o["cat"] == "district"}
        first = [g for g in ("District Administration Office", "Area Administration Office", "Border Administration Office", "District Coordination Committee") if g in have]
        then = [g for g in (self.meta.get("groups") or {}) if g in have and g not in first]
        return first + then + sorted(have - set(first) - set(then))

    def kind_tiles(self, rows):
        """The offices in the districts are many, so the page carries one tile for each kind; its list opens as a pop-up (viewKind in home.js)."""
        n = {}
        for o in rows:
            n[o.get("group", "")] = n.get(o.get("group", ""), 0) + 1
        return '<div class="dg kd" data-kinds>' + "".join(
            f'<a class="dc" data-kind="{dslug(g)}" href="{self.link("websites", cur="websites")}?kind={dslug(g)}"><b>{e(GROUPS.get(g, (g, g))[self.L])}</b><small>{e(self.s("pl_n1") if n[g] == 1 else self.s("pl_nN").format(n=self.num(n[g])))}</small></a>'
            for g in self.district_kinds()) + "</div>"

    def websites_body(self):
        s, num, L, lang = self.s, self.num, self.L, self.lang
        c = self.meta["counts"]
        offices = self.d["offices"]
        stats = (f'<ul class="f-stats" data-rest><li><b>{self.f["total"]}</b><span>{s("w_offices")}</span></li><li><b>{self.f["live"]}</b><span>{s("w_live")}</span></li>'
                 f'<li><b>{num(self.meta["people"])}</b><span>{s("w_people")}</span></li><li><b>{num(self.meta["numbers"])}</b><span>{s("w_phones")}</span></li></ul>')

        def local_extra(o):
            g = GROUPS.get(o.get("group", ""), (o.get("group", ""), o.get("group", "")))[L if L < 2 else 0]
            dist = o.get("district", "")
            return " · ".join(v for v in (g, dist) if v)

        def types(k, rows):
            """Kinds of office in a category, for its filter chips (district offices and local levels)."""
            if k != "local":
                return ""
            seen = {}
            for o in rows:
                g = o.get("group", "")
                seen.setdefault(dslug(g), GROUPS.get(g, (g, g))[L])
            return " data-types='" + e(json.dumps(seen, ensure_ascii=False)) + "'"

        pvs = e(json.dumps([[dslug(p), self.pname(p)] for p in PROVINCES], ensure_ascii=False))
        dn = e(json.dumps({dslug(x["name"]): self.dname(x) for x in self.map["districts"]}, ensure_ascii=False))
        cats = []
        for k in LEVELS:
            rows = [o for o in offices if o["cat"] == k]
            if not rows:
                continue
            subs = []
            if k == "district":
                subs.append(self.kind_tiles(rows))
            elif k in ("province", "local"):
                for pv in PROVINCES:
                    rr = [o for o in rows if o.get("province") == pv]
                    if rr:
                        subs.append(self.subgroup((PROVINCE_NE[pv] + " प्रदेश") if lang == "ne" else (pv + " Province"), rr, local_extra if k == "local" else None))
                rest = [o for o in rows if o.get("province") not in PROVINCES]
                if rest:
                    subs.append(self.subgroup(LEVELS[k][L], rest))
            else:
                if k == "office":  # one heading for each ministry, missions abroad last
                    heads = {}
                    for o in rows:
                        heads.setdefault(self.linked(o.get("group", "")), []).append(o)
                    last = STR["off_missions"][L]
                    for h in sorted(heads, key=lambda h: (h == last, h)):
                        subs.append(self.subgroup(h, heads[h], top=self.under_top.get(heads[h][0].get("group", ""), "")))
                for g in ([] if k == "office" else GROUP_ORDER[k] + sorted({o.get("group", "") for o in rows} - set(GROUP_ORDER[k]))):
                    rr = [o for o in rows if o.get("group", "") == g]
                    if rr:
                        subs.append(self.subgroup(GROUPS.get(g, (g, g))[L], rr))
            assert k == "district" or sum(x.count('class="o-row"') for x in subs) == len(rows), k
            cats.append(
                f'<details class="cat" id="cat-{k}"{" open" if k == "federal" else ""}{types(k, rows)}><summary><span class="ico">{icon(k)}</span>'
                f'<span class="c-t"><b>{LEVELS[k][L]} <i lang="{self.other}">{LEVELS[k][1 - L]}</i></b><small>{e(CAT_BLURB[k][L])}</small></span>'
                f'<span class="n">{num(len(rows))}</span>{icon("chev", "i chev")}</summary><div class="cat-body">{"".join(subs)}</div></details>')
        cats.append(self.tech_cat())
        legend = f'<li><span class="tk">{icon("tick")}</span><span>{s("tk_l")} ({num(self.ticks)})</span></li>' + "".join(
            f'<li><span class="st st-{k}">{icon(ST_ICON[k])}{s("st_" + k)}</span><span>{s("st_" + k + "_d")} ({num(sum(v[k] for v in c.values()))})</span></li>'
            for k in ("listed", "unconfirmed"))
        cta = (f'<p class="cta" data-rest><a class="btn primary" data-nav="directory" href="{self.link("directory", cur="websites")}">{icon("grid")}{s("w_open")}</a>'
               f'<a class="btn line" href="{DIRECTORY_URL}data/directory.json" rel="noopener" target="_blank">{icon("code")}{s("w_data")}</a></p>')
        tiles = f'<h2 class="w-h" data-rest>{s("w_cat_h")}</h2><div class="levels" data-rest>{self.level_tiles("websites")}</div>'
        cats = (tiles + f'<div class="w-bar"><h2 class="w-h">{self.sf("w_all_h")}</h2>'
                f'<button class="mini" type="button" data-cats-toggle data-open-label="{s("w_openall")}" data-close-label="{s("w_closeall")}" hidden>{s("w_openall")}</button></div>'
                f'<div class="cats" data-pvs="{pvs}" data-dn="{dn}">{"".join(cats)}</div><p class="none" data-miss hidden>{s("miss_office")}</p>')
        tail = (f'{stats}<p class="state" data-rest>{icon("info")}<span>{e(self.sf("w_note"))}</span></p><ul class="legend" data-rest>{legend}</ul><p class="w-names" data-rest>{s("w_names")}</p>' + cta)
        return (cats, tail) if MULTI else cats + tail

    def budget_figs(self):
        """The amounts of the newest year as a small chart."""
        y = self.budget["years"][0]
        items = [i for i in y["items"] if i.get("amount_npr")]
        mx = max(i["amount_npr"] for i in items)
        lis = "".join(
            f'<li><span class="bf-a">{e(self.pick(i["amount_text"]))}</span><span class="bf-l">{e(self.pick(i["label"]))}</span>'
            f'<span class="bf-bar"><i style="width:{max(3, round(100 * i["amount_npr"] / mx))}%"></i></span>'
            f'<span class="bf-r">{e(self.pick(i["ref"]))}</span></li>' for i in items)
        return f'<figure class="bf"><ul>{lis}</ul><figcaption>{icon("info")}<span>{self.s("bf_cap")}</span></figcaption></figure>'

    def budget_body(self):
        s, num, pick = self.s, self.num, self.pick
        out = [f'<div data-rest>{self.budget_figs()}</div>']
        t, lines = SUGGEST["budget"]
        for y in self.budget.get("years", []):
            items = y.get("items", [])
            mx = max([i.get("amount_npr") or 0 for i in items] or [0])
            rows = []
            if y.get("doc"):
                dc = y["doc"]
                rows.append(f'<div class="b-row b-doc" data-rest><span class="ico gold">{icon("doc")}</span><div><p class="b-k">{s("b_doc")}</p>'
                            f'<b><a href="{e(dc["url"])}" rel="noopener" target="_blank">{e(pick(dc["title"]))}</a></b>'
                            f'<p>{s("source")}: {e(dc["src"].replace("the government file server", "सरकारको फाइल सर्भर") if self.lang == "ne" else dc["src"])}, {s("read")} {e(self.date(dc["read_on"]))}</p></div></div>')
            for kind, head in (("amount", "b_amounts"), ("announced", "b_announced")):
                part = [i for i in items if i.get("kind") == kind]
                if not part:
                    continue
                rows.append(f'<h3 class="b-h" data-rest>{s(head)} <span class="n">{num(len(part))}</span></h3>')
                for i in part:
                    amt = pick(i["amount_text"]) if i.get("amount_text") else ""
                    at = i.get("amount_text") or {}
                    q = " ".join([i["label"]["en"], i["label"]["ne"], i["detail"]["en"], i["detail"]["ne"], at.get("en", ""), at.get("ne", ""),
                                  i.get("keywords", ""), y["fy"], "budget बजेट"]).lower()
                    self.index.append(["budget", pick(i["label"]), (amt or s("b_noamt")) + " · " + pick(i["ref"]), "", q])
                    bar = f'<div class="b-bar"><i style="width:{max(2, round(100 * i["amount_npr"] / mx))}%"></i></div>' if mx and i.get("amount_npr") else ""
                    right = f'<span class="b-amt">{e(amt)}</span>' if amt else f'<span class="b-no">{s("b_noamt")}</span>'
                    src = f'<a href="{e(i["src_url"])}" rel="noopener" target="_blank">{e(pick(i["src"]))}</a>'
                    rows.append(f'<div class="b-row" data-q="{e(q)}"><div class="b-top"><b>{e(pick(i["label"]))}</b>{right}</div>{bar}'
                                f'<p class="b-d">{e(pick(i["detail"]))}</p>'
                                f'<p class="b-src">{icon("check")}<span>{e(pick(i["ref"]))} · {s("source")}: {src}, {s("read")} {e(self.date(i["read_on"]))}</span></p></div>')
            if not items:
                rows.append(f'<div class="b-row b-empty" data-rest><b>{s("b_none_b")}</b><p>{s("b_none_p")} <a href="{e(issue(t, lines))}" rel="noopener" target="_blank">{s("b_send")}</a></p></div>')
            fy = y["fy"] if self.lang == "en" else y["fy"].translate(NE_DIG)
            out.append(f'<div class="fy"><div class="fy-head"><h2>{s("fy")} {e(fy)}</h2><p>{e(pick(y.get("note", "")))}</p></div>{"".join(rows)}</div>')
        return "".join(out) + f'<p class="none" data-miss hidden>{s("miss")}</p>'

    def next_list(self, n=5):
        ids = [i for i in range(1, 6) if not (i == 3 and not self.no_min)][:n]
        key = lambda i: "cn1d" if (i == 1 and self.local_all) else f"cn{i}"
        return "".join(f'<li>{icon("clock")}<div><b>{self.sf(key(i) + "_b")}</b><span>{self.sf(key(i) + "_p")}</span></div><em>{self.s("cn_tag")}</em></li>' for i in ids)

    def impact_stats(self):
        return "".join(
            f'<li><b>{self.num(self.stat_n[k] if k < len(self.stat_n) else st["n"])}</b><span>{e(self.pick(st["label"]))}</span>'
            f'<small><a href="{e(st["src_url"])}" rel="noopener" target="_blank">{e(self.pick(st["src"]))}</a></small></li>'
            for k, st in enumerate(self.impact.get("stats", [])))

    # ---------------------------------------------------------------- page furniture
    def page_head(self, pid, title, other_title, blurb, count=None, with_filter=True):
        _, ic, tone, label, _ = MEN[pid]
        cnt = f'&nbsp;<span class="count">{self.num(count)}</span>' if count is not None else ""
        flt = ""
        if with_filter:
            flt = (f'<div class="filter"><label class="sr" for="f-{pid}">{self.s("filter_label")}</label>{icon("search")}'
                   f'<input id="f-{pid}" type="search" data-filter autocomplete="off" spellcheck="false" placeholder="{self.s("filter_ph")}"></div>'
                   f'<p class="f-line" data-fline hidden></p>')
        other = f'<p class="ph-ne" lang="{self.other}">{e(other_title)}</p>' if other_title and other_title != title else ""
        return (f'<header class="ph"><div class="wrap ph-in"><div class="ph-t">'
                f'<p class="crumbs"><a href="{self.link("home", cur=pid)}">{icon("home")}{self.s("nav_home")}</a><span aria-hidden="true">/</span><span>{e(label[self.L])}</span></p>'
                f'<h1><span class="ico lg {tone}">{icon(ic)}</span><span>{e(title)}{cnt}</span></h1>{other}'
                f'<p class="ph-blurb">{e(blurb)}</p>{flt}</div><div class="art">{ART[pid]}</div></div></header>')

    def more(self, pid):
        ids = [p for p in PAGE_IDS if p not in ("home", "directory", "how-search-works")]
        i = ids.index(pid) if pid in ids else -1
        picks = [ids[(i + k) % len(ids)] for k in (1, 2, 3)]
        return (f'<nav class="more" aria-label="{self.s("more_h")}"><h2>{self.s("more_h")}</h2><div class="more-g">'
                + "".join(self.menu_item(p, pid, "mi mc") for p in picks) + "</div></nav>")

    def menu_item(self, pid, cur, cls="mi"):
        _, ic, tone, label, short = MEN[pid]
        n = self.counts.get(pid)
        cnt = f'<i class="n">{self.num(n)}</i>' if n is not None else ""
        return (f'<a class="{cls}" data-nav="{pid}" href="{self.link(pid, cur=cur)}"{self.cur(pid, cur)}><span class="ico {tone}">{icon(ic)}</span>'
                f'<span class="mi-t"><b>{e(label[self.L])}{cnt}</b><small>{e(short[self.L])}</small></span>{icon("arrow", "i go")}</a>')

    def cur(self, pid, cur):
        return ' aria-current="page"' if (MULTI and pid == cur) else ""

    def repo_line(self, t):
        """Stars and forks of a project in the page's language."""
        if self.lang != "ne":
            return t
        t = re.sub(r"^(.*) on GitHub$", r"\1 (GitHub)", t)
        return re.sub(r"\bforks?\b", "फोर्क", re.sub(r"\bstars?\b", "स्टार", re.sub(r"(?<![\w.-])\d+(?= (?:star|fork))", lambda m: self.num(int(m.group())), t)))

    def nav(self, cur):
        """The site navigation: links for the top bar (wide screens), the main action, and the bottom bar with its Menu sheet (phones)."""
        s = self.s
        top = [("home", "", s("nav_home"), "home"), ("services", "", s("nav_services"), "card"), *([("forms", "", s("nav_forms"), "doc")] if MULTI else []), ("systems", "", s("nav_systems"), "server"), ("websites", "", s("nav_dir"), "federal"),
               ("policies", "", s("nav_pol"), "policy")]
        tab = [(x[0], x[1], s("nav_dir_s"), x[3]) if x[0] == "websites" else x for x in top if x[0] != "policies"]  # the phone's bottom bar, with the Menu sheet as its last button
        g_dir, g_about = (["notices", "holidays"] if MULTI else []) + ["directory", "data", "postal", "initiatives", "budget", "open-source"], ["about", "impact", "contact", "brand"]
        s_dir = ["systems", "policies"] + g_dir

        s_in = [p for p in s_dir + g_about + ["get-involved"] if p not in [x[0] for x in tab]]  # a page with a button of its own does not light up Menu too

        def a(cls, p, frag, t, ic=""):
            at = f' data-frag="{frag}" data-nav-of="{p}"' if frag else f' data-nav="{p}"'
            body = f'<span class="{"nl-i" if cls == "nl" else "tb-i"}">{icon(ic)}</span><span>{e(t)}</span>' if ic else e(t)
            return f'<a class="{cls}"{at} href="{self.link(p, frag, cur)}"{"" if frag else self.cur(p, cur)}>{body}</a>'

        def on(ids):
            return " on" if (MULTI and cur in ids) else ""

        seg = (f'<div class="seg" role="group" aria-label="{s("theme")}">'
               f'<button type="button" data-theme-set="light" aria-pressed="true" aria-label="{s("theme_light")}" title="{s("theme_light")}">{icon("sun")}</button>'
               f'<button type="button" data-theme-set="dark" aria-pressed="false" aria-label="{s("theme_dark")}" title="{s("theme_dark")}">{icon("moon")}</button></div>')
        small = '<ul class="menu-small"><li><a href="https://github.com/nirajbhusal/GovTech" rel="noopener" target="_blank">GitHub</a></li></ul>'
        install = f'<button type="button" class="menu-install" data-install hidden>{icon("plus")}<span>{s("install")}</span></button>'
        items = lambda ids: "".join(self.menu_item(p, cur) for p in ids)
        mega = (f'<details class="mega{on(g_dir + g_about)}" data-menu data-nav-group="{" ".join(g_dir + g_about)}"><summary class="nl"><span class="nl-i">{icon("grid")}</span><span>{s("nav_more")}</span>{icon("chev", "i chev")}</summary>'
                f'<div class="mega-panel"><div class="mega-col"><p class="mega-h">{s("grp_dir")}</p>{items(g_dir)}</div>'
                f'<div class="mega-col"><p class="mega-h">{s("grp_about")}</p>{items(g_about)}</div>'
                f'<div class="mega-side"><p class="mega-h">{s("grp_set")}</p>{seg}{install}{small}</div></div></details>')
        links = "".join(a("nl", p, frag, t, ic) for p, frag, t, ic in top) + mega
        cta = f'<a class="hcta" data-nav="get-involved" href="{self.link("get-involved", cur=cur)}"{self.cur("get-involved", cur)}>{icon("plus")}<span>{s("nav_cta")}</span></a>'
        tabs = "".join(a("tb", p, frag, t, ic) for p, frag, t, ic in tab)
        sheet = (f'<details class="sheet{on(s_in)}" data-menu data-nav-group="{" ".join(s_in)}">'
                 f'<summary class="tb"><span class="tb-i">{icon("grid")}</span><span>{s("nav_menu")}</span></summary>'
                 f'<div class="sheet-panel"><span class="sheet-grab" aria-hidden="true"></span>'
                 f'<div class="menu-top"><b class="sheet-t">{s("nav_menu")}</b>{seg}'
                 f'<button type="button" class="menu-x" data-menu-close aria-label="{s("menu_close")}" title="{s("menu_close")}">{icon("close")}</button></div>'
                 f'<p class="mega-h">{s("grp_dir")}</p><div class="sheet-grid">{items(s_dir)}</div>'
                 f'<p class="mega-h">{s("grp_about")}</p><div class="sheet-grid">{items(g_about)}</div>'
                 f'<a class="sheet-cta" data-nav="get-involved" href="{self.link("get-involved", cur=cur)}"{self.cur("get-involved", cur)}>{icon("plus")}<span>{s("nav_cta")}</span></a>'
                 f'{install}{small}</div></details>')
        return links, cta, tabs + sheet

    # ---------------------------------------------------------------- the pages
    def view(self, pid, inner):
        return f'<section class="view" data-view="{pid}" id="{pid}">{inner}</section>'

    def collection_view(self, cid):
        s = self.s
        if cid == "websites" and MULTI:
            return PL.view(self, icon, asset_v, *self.websites_body())
        _, titles, ic, tone, blurbs = COL[cid]
        if cid == "budget":
            note = self.pick(self.budget.get("note", ""))
        elif cid == "websites":
            note = self.sf("w_note")
        else:
            note = self.pick(self.entries.get("notes", {}).get(cid, ""))
        state = f'<p class="state">{icon("info")}<span>{e(note)}</span></p>' if note else ""
        if cid == "websites":
            body = self.websites_body()
        elif cid == "budget":
            body = self.budget_body()
        else:
            items = sorted(self.by.get(cid, []), key=lambda x: (0 if x.get("featured") else 1))
            label = s("submit_project") if cid == "open-source" else s("suggest")
            extra = (self.policy_register() + self.faq_html(cid, "faq-in", only="money")) if cid == "policies" else ""
            sysgo = self.menu_item("systems", cid, "mi mc sg-forms") if cid in ("open-source", "initiatives") else ""  # people look here for the government's own systems too
            if cid == "initiatives":   # first the projects the government itself put forward, in focus; the one with the most facts stands largest
                hl = sorted(self.by["highlighted"], key=lambda x: (-len(x.get("facts", [])), 0 if x.get("featured") else 1))
                focus = (f'<section class="hl" data-hold><h2 class="hl-h">{icon("star")}<span>{s("hl_h")}</span></h2><p class="hl-p">{e(self.pick(self.entries["notes"]["highlighted"]))}</p>'
                         f'<div class="grid">{"".join(self.entry_card({k: v for k, v in x.items() if k != "featured"}, "highlighted", "initiatives") for x in hl)}</div></section>')
                rest = f'<section data-hold><h2 class="hl-h">{icon("init")}<span>{s("hl_rest")}</span></h2>{state}{sysgo}'
                state, sysgo = "", f'<div class="tags" data-tags></div>{focus}{rest}'
            end = "</section>" if cid == "initiatives" else ""
            body = (f'{sysgo}{"" if end else TAGBOX}<div class="grid">{"".join(self.entry_card(x, cid) for x in items)}{self.add_card(cid, label)}</div>{end}'
                    f'<p class="none" data-miss hidden>{s("miss")}</p>{extra}')
        head = self.page_head(cid, titles[self.L], titles[1 - self.L], blurbs[self.L], self.counts[cid])
        return self.view(cid, head + f'<div class="wrap pb">{state}{body}{self.more(cid)}</div>')

    def involved_view(self):
        s, L = self.s, self.L
        ways = []
        for cid, ic, t, dsc in WAYS:
            it, lines = SUGGEST[cid]
            ways.append(f'<li><a class="way" href="{e(issue(it, lines))}" rel="noopener" target="_blank"><span class="ico">{icon(ic)}</span><span><b>{e(t[L])}</b>'
                        f'<span class="d">{e(dsc[L])}</span><span class="go">{s("way_go")} {icon("arrow")}</span></span></a></li>')
        ways.append(f'<li><a class="way" href="{REPO}" rel="noopener" target="_blank"><span class="ico">{icon("wrench")}</span><span><b>{s("way_repo_b")}</b>'
                    f'<span class="d">{s("way_repo_d")}</span><span class="go">{s("way_repo_go")} {icon("arrow")}</span></span></a></li>')
        people = self.people_list()
        it_o, lines_o = SUGGEST["open-source"]
        gen = e(issue("Suggest an entry", ["What is it (website, organisation, initiative, policy, budget line, open source project):", "Name:", "Official page:"]))
        head = self.page_head("get-involved", s("gi_title"), s("gi_other"), s("co_lead"), with_filter=False)
        body = f'''<div class="wrap pb">
<h2 class="sec-h">{icon("plus")}{s("co_h2")}</h2>
<ul class="ways">{"".join(ways)}</ul>
<div class="how"><h3>{s("how_h")}</h3><ol>
<li><b>{s("how1_b")}</b><span>{s("how1_s")}</span></li><li><b>{s("how2_b")}</b><span>{s("how2_s")}</span></li><li><b>{s("how3_b")}</b><span>{s("how3_s")}</span></li></ol>
<p class="how-note">{s("how_note")} <a href="{self.site}contribute/">{s("guide")}</a></p></div>
<div class="people"><h2 class="sec-h">{icon("users")}{s("people_h")}</h2><ul>{people}</ul></div>
<div class="feature-you"><div><h3>{s("fy_h")}</h3><p>{s("fy_p")}</p></div>
<a class="btn primary" href="{e(issue(it_o, lines_o))}" rel="noopener" target="_blank">{icon("code")}{s("fy_btn")}</a></div>
<section class="next" id="next"><h2 class="sec-h">{icon("clock")}{s("cn_h2")}</h2><p class="sec-lead">{s("cn_lead")}</p>
<ul class="cn">{self.next_list()}</ul>
<p class="cn-cta"><a class="btn line" href="{gen}" rel="noopener" target="_blank">{icon("plus")}{s("cn_cta")}</a></p></section>
<h2 class="sec-h">{icon("check")}{s("hw_kicker")}</h2>
<ul class="hw"><li><b>{s("hw1_b")}</b><span>{s("hw1_p")}</span></li><li><b>{s("hw2_b")}</b><span>{s("hw2_p")}</span></li><li><b>{s("hw3_b")}</b><span>{s("hw3_p")}</span></li></ul>
{self.more("get-involved")}</div>'''
        return self.view("get-involved", head + body)

    def faq_items(self):
        """Common questions: the site's own, then answers from data/faq.json that carry an official source and are marked confirmed."""
        out = []
        for name in ("faq_services.json", "faq.json"):
            f = DATA / name
            if not f.exists():
                continue
            for x in json.loads(f.read_text(encoding="utf-8")):
                srcs = x.get("sources") or ([{"label": self.pick(x.get("src", "")), "url": x["src_url"]}] if x.get("src_url") else [])
                srcs = [{"label": self.pick(y.get("label", "")), "url": y["url"]} for y in srcs]
                if x.get("status") == "confirmed" and srcs:
                    out.append({"q": self.pick(x["q"]), "a": self.pick(x["a"]), "links": [("svc", x["svc"], "faq_svc_go")] if x.get("svc") else [],
                                "sources": srcs, "read_on": x.get("read_on", ""), "group": x.get("group", "money"), "sub": x.get("sub", ""), "home": x.get("home", True), "kw": x.get("kw", "")})
        # the questions about the website itself live on the About page
        out += [{"q": q[self.L], "a": a[self.L].format(**self.f), "links": links, "group": "site", "home": False} for _, q, a, links in FAQ]
        return out

    def faq_html(self, cur, cls="", only=None):
        """The common questions. On the home page: the site's own, then the checked answers marked for it, under two small headings.
        With only="money": every checked answer of that group, for the page it belongs to."""
        s = self.s
        items = [x for x in self.faq_items() if (x["group"] == only if only else x["home"])]
        if not items:
            return ""
        rows, last = [], None
        head_of = lambda x: x.get("sub") or x["group"] if only else x["group"]  # a page with one group shows its smaller groups
        many = len({head_of(x) for x in items}) > 1
        for x in items:
            if many and head_of(x) != last:
                last = head_of(x)
                rows.append(f'<h3 class="faq-g">{s("faq_g_" + last)}</h3>')
            links = ""
            for pid, oid, key in x["links"]:
                if pid == "svc":
                    links += f'<a class="btn line" data-nav="services" href="{self.link("services", cur=cur)}{("#svc-" + oid) if MULTI else ""}">{icon("card")}{s(key)}</a>'
                elif pid == "card":
                    o = next((o for o in self.d["offices"] if o["id"] == oid), None)
                    if o:
                        links += f'<a class="btn line" href="{self.office_href(o)}" data-card data-id="{oid}">{icon("card")}{s(key)}</a>'
                else:
                    links += f'<a class="btn line" data-nav="{pid}" href="{self.link(pid, cur=cur)}">{icon(MEN[pid][1])}{e(MEN[pid][3][self.L])}</a>'
            src = ""
            if x.get("sources"):
                links_s = ", ".join(f'<a href="{e(y["url"])}" rel="noopener" target="_blank">{e(y.get("label") or OF.host(y["url"]))}</a>' for y in x["sources"])
                src = (f'<p class="fq-src">{s("faq_srcs" if len(x["sources"]) > 1 else "faq_src")}: {links_s}'
                       + (f'. {s("read").capitalize()} {e(self.date(x["read_on"]))}.' if x.get("read_on") else "") + "</p>")
            rows.append(f'<details class="fq"><summary><span>{e(x["q"])}</span>{icon("chev", "i chev")}</summary><div class="fq-a"><p>{e(x["a"])}</p>'
                        + (f'<p class="fq-links">{links}</p>' if links else "") + src + "</div></details>")
        head = s("faq_" + only + "_h") if only else s("faq_h")
        return f'<div class="faq {cls}" id="{"faq-" + only if only else "faq"}"><h2 class="faq-h">{head}</h2><div class="faq-list">{"".join(rows)}</div></div>'

    def people_list(self):
        s = self.s
        return (f'<li class="person"><span class="av" aria-hidden="true">NB</span><span><b><a href="https://github.com/nirajbhusal" rel="noopener" target="_blank">{s("nb_name")}</a></b>'
                '<span class="p-links"><a href="https://x.com/nirajbhusal" rel="noopener me" target="_blank">X</a><a href="https://www.linkedin.com/in/nirajbhusal" rel="noopener me" target="_blank">LinkedIn</a></span>'
                f'<i>{s("contrib")}</i><small>{s("people_nb")}</small></span></li>'
                f'<li class="person you"><span class="av" aria-hidden="true">{icon("plus")}</span><span><b>{s("people_you_b")}</b><small>{s("people_you_p")}</small></span></li>')

    PHOTOS = [("Everest kalapatthar.jpg", "Pavel Novak", "CC BY-SA 2.5", "by-sa/2.5"),
              ("2009-03 Janakpur 05.jpg", "Ralf Lotys (Sicherlich)", "CC BY 3.0", "by/3.0"),
              ("Buddha eyes on Swayambhunath Stupa, Kathmandu, Nepal (September 2026).jpg", "Getlostforever", "CC BY 4.0", "by/4.0"),
              ("A Morning View from Pokhara, Nepal.jpg", "Gaurav Bhandari", "CC BY-SA 4.0", "by-sa/4.0"),
              ("1 Lumbini, Maya Devi Temple.jpg", "Ricky Partel", "CC BY-SA 4.0", "by-sa/4.0"),
              ("Amazing Rara.jpg", "Mohan K. Duwal", "CC BY-SA 4.0", "by-sa/4.0"),
              ("Dodhara Chadani Bridge, Kanchanpur.jpg", "Hopingyousuf", "CC BY-SA 4.0", "by-sa/4.0")]

    def photo_credits(self):
        """Who took the photo that stands for each province, with its licence and its page on Wikimedia Commons."""
        from urllib.parse import quote
        out = []
        for p, (f, who, lic, path) in zip(PROVINCES, self.PHOTOS):
            page = "https://commons.wikimedia.org/wiki/File:" + quote(f.replace(" ", "_"), safe="(),-_.")
            by = (f'{e(who)}') if self.lang == "en" else e(who)
            out.append(f'<li><b>{e(self.pname(p))}</b>: <a href="{page}" target="_blank" rel="noopener">{e(f)}</a>, {self.s("ab_photo_by")} {by}, '
                       f'<a href="https://creativecommons.org/licenses/{path}/" target="_blank" rel="noopener">{lic}</a></li>')
        return "".join(out)

    def svc_credits(self):
        """The same for the photos on the service cards, each with what it shows."""
        from urllib.parse import quote
        out = []
        for sid, (grp, title, hint) in SVC_TILE.items():
            if sid not in self.SVC_PHOTOS:
                continue
            f, who, lic, path, en, ne = self.SVC_PHOTOS[sid]
            page = "https://commons.wikimedia.org/wiki/File:" + quote(f.replace(" ", "_"), safe="(),-_.")
            lic = (f'<a href="https://creativecommons.org/{"publicdomain" if path.startswith("zero") else "licenses"}/{path}/" target="_blank" rel="noopener">{lic}</a>') if path else self.s("ab_photo_pd")
            out.append(f'<li><b>{e(title[self.L])}</b>: {e((en, ne)[self.L])}. <a href="{page}" target="_blank" rel="noopener">{e(f)}</a>, {self.s("ab_photo_by")} {e(who)}, {lic}</li>')
        return "".join(out)

    def count_html(self):
        """What the site counts, on the About page: true to count.template.js and to the counter in designs/govtech-nepal-counter/worker. Change them together."""
        s = self.s
        if not (LIVE and MULTI and COUNT.get("worker")):
            return ""
        cards = "".join(f'<li><b>{s(f"pv{i}_b")}</b><span>{s(f"pv{i}_p")}</span></li>' for i in (1, 2, 3, 4))
        return f'''<h2 class="sec-h" id="counts" style="scroll-margin-top:6rem">{icon("check")}{s("pv_h")}</h2><p class="sec-lead wide">{s("pv_lead")}</p>
<ul class="hw four">{cards}</ul><p class="sec-lead wide">{s("pv_not")}</p>'''

    def about_view(self):
        s = self.s
        head = self.page_head("about", s("ab_title"), s("ab_other"), s("ab_blurb"), with_filter=False)
        stats = "".join(f'<li><a href="{self.link(c, cur="about")}" data-nav="{c}"><b>{self.num(self.counts[c])}</b><span>{s("hs_" + c)}</span>{icon("arrow", "i hs-go")}</a></li>'
                        for c in GLANCE if self.counts[c])
        body = f'''<div class="wrap pb">
<h2 class="sec-h">{icon("info")}{s("ab_what_h")}</h2><p class="sec-lead wide">{s("ab_what_p")}</p>
<p class="sec-lead wide">{s("lead")} <a class="lead-how" href="#method">{s("lead_how")}</a></p>
<ul class="hw"><li><b>{s("hw1_b")}</b><span>{s("hw1_p")}</span></li><li><b>{s("hw2_b")}</b><span>{s("hw2_p")}</span></li><li><b>{s("hw3_b")}</b><span>{s("hw3_p")}</span></li></ul>
<h2 class="sec-h">{icon("grid")}{s("ab_in_h")}</h2><ul class="h-stats flat">{stats}</ul><p class="sec-lead">{s("ab_date").format(date=self.f["date"])}</p>
<h2 class="sec-h" id="method">{icon("check")}{s("mt_h")}</h2><p class="sec-lead wide">{s("mt_lead")}</p>
<ul class="hw mt four"><li><b><span class="tk">{icon("tick")}</span> {s("mt1_b").format(n=self.num(self.ticks))}</b><span>{s("mt1_p")}</span></li><li><b>{s("mt4_b").format(n=self.num(sum(o["status"] == "live" and not OF.ticked(o) for o in self.d["offices"])))}</b><span>{s("mt4_p")}</span></li><li><b>{s("mt2_b").format(n=self.f["listed"])}</b><span>{s("mt2_p")}</span></li><li><b>{s("mt3_b").format(n=self.f["unc"])}</b><span>{s("mt3_p")}</span></li></ul>
<p class="svc-safe mt-safe">{icon("alert")}<span>{s("mt_safe")}</span></p>
<p class="mt-need">{s("mt_need")}</p>
<h2 class="sec-h">{icon("alert")}{s("ab_not_h")}</h2><p class="disc"><b>{s("disc_b")}</b> {s("disc_p")}</p>
{self.faq_html("about", "faq-in", only="site")}
<div class="people"><h2 class="sec-h">{icon("users")}{s("ab_who_h")}</h2><ul>{self.people_list()}</ul></div>
{self.count_html()}
<h2 class="sec-h" id="photos">{icon("info")}{s("ab_photo_h")}</h2><p class="sec-lead wide">{s("ab_photo_p")}</p><ul class="credits">{self.photo_credits()}</ul><p class="sec-lead wide">{s("ab_photo_svc")}</p><ul class="credits">{self.svc_credits()}</ul><p class="sec-lead wide">{s("ab_photo_own")}</p><ul class="credits">{self.svc_own_credits()}</ul><p class="sec-lead wide">{s("ab_photo_sys").format(d=self.date(SY.LG["read_on"]))}</p><ul class="credits">{SY.credits(self)}</ul>
<p class="cta"><a class="btn primary" data-nav="get-involved" href="{self.link("get-involved", cur="about")}">{icon("plus")}{s("ab_join")}</a>
<a class="btn line" href="{self.site}about/">{s("ab_more")}{icon("arrow")}</a></p>
{self.more("about")}</div>'''
        return self.view("about", head + body)

    # ---------------------------------------------------------------- most-asked services
    # One picture per service, assets/svc/<service id>.webp, 480 by 300, cut from a photo on Wikimedia Commons by gen_svc_photos.py:
    # (file name on Commons, author, licence label, licence path, what the picture shows in English, in Nepali).
    # The Nagarik App has its own logo instead. To change a picture, put the new file in assets/svc/ and its source here.
    SVC_PHOTOS = {
        "arrival-visa": ("Tribhuvan International Airport, International arrival, Nepal 1.jpg", "Los viajeros 77", "CC BY-SA 4.0", "by-sa/4.0", "Passengers walking to the arrival building, Tribhuvan airport", "त्रिभुवन विमानस्थलको आगमन भवनतर्फ जाँदै यात्रु"),
        "e-visa": ("Nepal entry visa.png", "Czerwonypaladyn99", "", "", "A 15 day tourist visa of Nepal in a passport, numbers covered", "राहदानीमा टाँसिएको नेपालको १५ दिने पर्यटक भिसा, नम्बर छोपिएको"),
        "visa-extension": ("Nepal entry visa.png", "Czerwonypaladyn99", "", "", "Arrival stamp of Nepal Immigration, Tribhuvan airport", "नेपाल अध्यागमनको आगमन छाप, त्रिभुवन विमानस्थल"),
        "nepali-departure": ("INTERNATIONAL TERMINAL AT TRIBHUVAN AIRPORT KATHMANDU NEPAL FEB 2013 (8562535120).jpg", "calflier001", "CC BY-SA 2.0", "by-sa/2.0", "International terminal, Tribhuvan airport", "त्रिभुवन विमानस्थलको अन्तर्राष्ट्रिय टर्मिनल"),
        "customs-nepali": ("Birgunj Customs Office, ICD.jpg", "Saddam19", "CC BY-SA 4.0", "by-sa/4.0", "Birgunj Customs Office", "वीरगञ्ज भन्सार कार्यालय"),
        "customs-visitor": ("Arrival at Kathmandu Tribhuvan Airport (01-2023) - img 10.jpg", "Chainwit.", "CC BY 4.0", "by/4.0", "Sign at the way out of Tribhuvan airport", "त्रिभुवन विमानस्थलबाट निस्कने ठाउँको बोर्ड"),
        "enid": ("National Identity Card (Nepal).png", "Government of Nepal", "", "", "Blank format of the national identity card", "राष्ट्रिय परिचयपत्रको खाली ढाँचा"),
        "farmer-listing": ("Paddy plantation during rain.jpg", "Mithunkunwar9", "CC BY-SA 4.0", "by-sa/4.0", "Farmers planting rice in the rain, Nepal", "पानीमा धान रोप्दै गरेका किसान, नेपाल"),
        "rates": ("Various Two-Rupee coins from Nepal.jpg", "Billjones94", "CC BY-SA 4.0", "by-sa/4.0", "Nepali two-rupee coins", "नेपाली दुई रुपैयाँका सिक्का"),
        "imei": ("Mobile phone IMEI.jpg", "Echtner", "CC BY 3.0", "by/3.0", "The IMEI label of a phone", "फोनको IMEI लेबल"),
        "passport-status": ("Nepal Passport Office.jpg", "Sandeep Raut", "CC BY-SA 4.0", "by-sa/4.0", "Gate of the Department of Passports", "राहदानी विभागको गेट"),
        "hello-sarkar": ("The Singha Durbar Western Gate (Main Gate), Nepal.jpg", "Sufe", "CC BY-SA 4.0", "by-sa/4.0", "Main gate of Singha Durbar", "सिंहदरबारको मुख्य गेट"),
        "ciaa": ("500 kW solar system at Commission for the Investigation of Abuse of Authority, Tangal headquarters.jpg", "Prabuddha Raj", "CC BY-SA 4.0", "by-sa/4.0", "Office of the CIAA, Tangal", "अख्तियार दुरुपयोग अनुसन्धान आयोग, टङ्गाल"),
    }

    # Pictures NB supplied on 29 Dec 2026, made by gen_svc_supplied.py: (what it shows in English, in Nepali, whose mark it is or None).
    # The site claims no licence for them. The Nagarik App has one logo for each language: assets/svc/nagarik-app-en.webp and -ne.webp.
    SVC_OWN = {
        "postal": ("Hulak Sewa: an open envelope with two Nepal Post stamps", "हुलाक सेवा: दुई हुलाक टिकटसहितको खुला खाम", ("Nepal Post", "नेपाल हुलाक")),
        "passport": ("Covers of the green and the brown Nepali passport", "हरियो र खैरो नेपाली राहदानीका आवरण", None),
        "noc": ("Heading of the ministry's NOC Online page", "मन्त्रालयको NOC Online पृष्ठको शीर्षक", None),
        "traffic-fine": ("A traffic police officer writing a receipt", "रसिद लेख्दै गरेका ट्राफिक प्रहरी", None),
        "driving-licence": ("Sample of the driving licence card", "सवारी चालक अनुमतिपत्रको नमुना", None),
        "voter": ("Sample of the voter card", "मतदाता परिचयपत्रको नमुना", None),
        "pan": ("Sample of the PAN card", "स्थायी लेखा नम्बर परिचयपत्रको नमुना", None),
        "ntc-esim": ("Nepal Telecom's eSIM picture", "नेपाल टेलिकमको eSIM को तस्बिर", ("Nepal Telecom", "नेपाल टेलिकम")),
        "police-report": ("Mark of Nepal Police, from the screen of its online clearance system", "नेपाल प्रहरीको चिह्न, अनलाइन चारित्रिक प्रमाणपत्र प्रणालीको स्क्रिनबाट", ("Nepal Police", "नेपाल प्रहरी")),
        "loksewa": ("Mark of the Public Service Commission", "लोक सेवा आयोगको चिह्न", ("Public Service Commission", "लोक सेवा आयोग")),
        "nagarik-app": ("Logo of the Nagarik App", "नागरिक एपको लोगो", ("Nagarik App, Government of Nepal", "नागरिक एप, नेपाल सरकार")),
    }
    SVC_SAMPLE = ("enid", "driving-licence", "voter", "pan")  # pictures of a card, marked as a sample

    def svc_own_credits(self):
        s, L = self.s, self.L
        return "".join(f'<li><b>{e(SVC_TILE[k][1][L])}</b>: {e(v[L])}. {s("ab_photo_sup")}{f", {s("ab_photo_mark")} {e(v[2][L])}" if v[2] else ""}</li>' for k, v in self.SVC_OWN.items())

    def svc_photo(self, sid):
        """The picture of a service: a photo, a sample card or a logo, all in one shape. That a card is a sample is said in the
        picture's description, for screen readers, and in the picture credits, not on the picture."""
        assert sid in self.SVC_PHOTOS or sid in self.SVC_OWN, sid
        f = f"{sid}-{self.lang}" if sid == "nagarik-app" else sid
        flat = " flat" if sid in self.SVC_OWN or sid == "enid" else ""  # already on the pale ground, or a photo whose words must stay clear
        alt = {"enid": ("Sample of the national ID card", "राष्ट्रिय परिचयपत्रको नमुना")}.get(sid, self.SVC_OWN.get(sid, ("", "")))[self.L] if sid in self.SVC_SAMPLE else ""
        v = "?v=" + asset_v(f"assets/svc/{f}.webp") if LIVE else ""  # a changed picture reaches returning readers at once
        return f'<span class="svp{flat}"><img src="{self.base}assets/svc/{f}.webp{v}" alt="{e(alt)}" loading="lazy" decoding="async" width="480" height="300"></span>'

    def postal_box(self):
        """The postal code search as a service card: a tile opens it in the pop-up, on the home page and on the Services page.
        It answers in place, with a way to the full list."""
        s = self.s
        act = self.link("postal", cur="services")
        return (f'<article class="sp dx dx-postal" id="dx-postal" data-sp-t="{s("pc_find")}"><header class="dx-hd">{self.svc_photo("postal")}<span class="dx-t"><h3>{s("pc_find")}</h3></span></header>'
                f'<form class="pch" action="{act}" data-pch data-l-n="{s("pc_l_n")}" data-l-none="{s("pc_l_none")}" data-l-near="{s("pc_l_near")}" data-l-all="{s("pch_all")}" data-l-every="{s("pch_every")}">'
                f'<div class="pch-box"><input id="pch-q" name="q" type="search" aria-label="{s("pc_find")}" autocomplete="off" spellcheck="false" placeholder="{s("pch_ph")}" data-first><button type="submit">{s("search_btn")}</button></div>'
                f'<p class="pc-line" data-pch-line role="status" hidden></p><div class="pc-grid" data-pch-out hidden></div>'
                f'<a class="pch-all" data-nav="postal" href="{act}">{s("pch_every")}{icon("arrow")}</a></form></article>')

    def svc_row(self):
        """The services box of the home page: the service guides and the postal code search, twelve equal small cards. Exchange rates are on the Services page.
        The postal code tile opens its search here on the home page; the others open their card on the Services page."""
        s = self.s
        tile = lambda href, art, t, sub, more="": f'<a class="sv" href="{href}"{more}>{art}<span class="sv-t"><b>{e(t)}</b><small>{e(sub)}</small></span></a>'
        cards = [tile(self.link("services", "svc-" + x["id"], "home"), self.svc_photo(x["id"]), self.pick(x["title"]), self.pick(x["short"])) for x in self.services if x.get("home", True)]  # "home": false keeps a service on the Services page only, so the twelve tiles stay even
        own = lambda sid: (SVC_TILE[sid][1][self.L], SVC_TILE[sid][2][self.L])
        cards.insert(5, tile(self.link("postal", cur="home"), self.svc_photo("postal"), *own("postal"), ' data-sp="dx-postal"'))
        other = "".join(tile(self.link("services", "svc-" + x["id"], "home"), self.svc_photo(x["id"]), self.pick(x["title"]), self.pick(x["short"])) for x in self.services if not x.get("home", True))
        other = f'<template id="sv-other">{other}</template>' if LIVE and MULTI and COUNT.get("worker") else ""  # count.js takes one from here when it is used more than one of the twelve
        store = other + (f'<div class="sp-store" data-sp-store hidden>{self.postal_box()}</div>' if MULTI else "")  # the one-file preview has the card on its Services page
        return (f'<section class="sec s-svc" id="services-home"><div class="wrap"><div class="sv-head"><h2 class="sv-h">{s("sv_home_h")}</h2></div>'
                f'<div class="sv-row">{"".join(cards)}</div>'
                f'<p class="sv-more"><a class="btn line" data-nav="services" href="{self.link("services", cur="home")}">{icon("card")}{s("sv_all")}{icon("arrow")}</a></p>{store}</div></section>')

    # the forms on the home page: id, icon, a short name in English and Nepali. Each opens that form at once.
    HOME_FORMS = [("nagarikta-bansaj", "user", "Citizenship by descent", "वंशजको नागरिकता"), ("nabalak-parichayapatra", "users", "Identity card for a minor", "नाबालक परिचयपत्र"),
                  ("nid-sachyaune", "card", "Correct a national ID", "राष्ट्रिय परिचयपत्र सच्याउने"), ("ghatana-darta-nakkal", "copy", "Copy of a birth or marriage certificate", "जन्म वा विवाह दर्ताको नक्कल"),
                  ("samajik-suraksha", "budget", "Social security allowance", "सामाजिक सुरक्षा भत्ता"), ("suchana-mag", "info", "Request information", "सूचना माग्ने")]

    def forms_box(self):
        """The application forms on the home page: one card, the way to all of them on blue and six forms beside it."""
        s, L = self.s, self.L
        F = {f["id"]: f for f in self.forms}
        off = {o["id"]: o for o in json.loads((DATA / "forms" / "forms.json").read_text(encoding="utf-8"))["offices"]}
        rows = "".join(f'<li><a href="{self.link("forms", "f=" + i, "home")}"><span class="fh-i">{icon(ic)}</span><span><b>{e((en, ne)[L])}</b><small>{e(self.pick(off[F[i]["offices"][0]]))}</small></span></a></li>' for i, ic, en, ne in self.HOME_FORMS)
        return (f'<section class="sec s-fm" id="forms-home"><div class="wrap"><div class="fh"><div class="fh-l"><h2>{s("fm_title")}</h2><p>{s("fh_p")}</p>'
                f'<a class="fh-b" href="{self.link("forms", cur="home")}">{s("fh_all").format(n=self.num(len(self.forms)))}{icon("arrow")}</a></div><ul class="fh-r">{rows}</ul></div></div></section>')

    def direct_data(self):
        if not hasattr(self, "_direct"):
            self._direct = json.loads((DATA / "direct.json").read_text(encoding="utf-8"))
        return self._direct

    def direct_cards(self):
        """Government services used straight from the Services page: a live feed, two complaint forms, two lookups. One pop-up card each."""
        s, pk, d = self.s, self.pick, self.direct_data()
        host = lambda u: u.split("//", 1)[-1].split("/", 1)[0].replace("www.", "")
        ext = lambda u, t, cls="": f'<a{cls} href="{e(u)}" rel="noopener" target="_blank">{t}</a>'
        out = []
        for x in d["cards"]:
            go_u = pk(x["go"]["u"])
            parts = [f'<p class="dx-sum">{e(pk(x["sum"]))}</p>']
            btns = ext(go_u, icon("ext") + e(pk(x["go"]["t"])), ' class="btn primary dx-go"')
            act = f'<p class="dx-act">{btns}<span class="svc-host">{e(host(go_u))}</span></p>'
            if x.get("live") == "rates":
                parts.append(f'<div class="dx-live" data-live="rates" data-src="{e(go_u)}" aria-live="polite"><p class="dx-wait">{s("s_dx_loading")}</p></div>')
            if x.get("tool") == "imei":
                tt = x["tool_t"]
                parts.append(f'<form class="dx-imei" data-tool="imei" novalidate><label for="dx-imei-in">{e(pk(tt["label"]))}</label>'
                             f'<div class="dx-row"><input id="dx-imei-in" type="text" inputmode="numeric" autocomplete="off" maxlength="24" spellcheck="false">'
                             f'<button class="btn line" type="submit">{icon("check")}{e(pk(tt["btn"]))}</button></div>'
                             f'<p class="dx-out" aria-live="polite"></p><p class="dx-priv">{e(pk(tt["priv"]))}</p></form>')
            if not x.get("live"):
                parts.append(act)  # the official link comes first on a card that hands over to the official page
            if x.get("facts"):
                parts.append('<ul class="svc-list dx-facts">' + "".join(f"<li>{e(pk(f))}</li>" for f in x["facts"]) + "</ul>")
            if x.get("live"):
                parts.append(act)
            if x.get("links"):
                parts.append('<p class="svc-links">' + "".join(ext(pk(l["u"]), e(pk(l["t"])), ' class="btn line sm"') for l in x["links"]) + "</p>")
            if x.get("contacts"):
                rows = "".join(f'<li><span>{e(pk(c["t"]))}</span><a href="{e(c["href"])}">{e(c["v"])}</a></li>' for c in x["contacts"])
                parts.append(f'<h4 class="dx-ch">{e(pk(d["contact_h"]))}</h4><ul class="dx-contacts">{rows}</ul>')
            src = ", ".join(ext(u, e(host(u) + ("/" + u.split("//", 1)[-1].split("/", 1)[1].strip("/") if u.split("//", 1)[-1].count("/") and u.split("//", 1)[-1].split("/", 1)[1].strip("/") else ""))) for u in x["src"])
            parts.append(f'<p class="svc-src">{e(pk(d["src_t"]).format(date=self.date(d["read_on"])))} {src}</p>')
            html = (f'<article class="sp dx dx-{x["kind"]}" id="dx-{x["id"]}" data-sp-t="{e(pk(x["title"]))}"><header class="dx-hd">{self.svc_photo(x["id"])}'
                    f'<span class="dx-t"><h3>{e(pk(x["title"]))}</h3><small>{e(pk(x["office"]))}</small></span>'
                    f'<span class="dx-k k-{x["kind"]}">{e(pk(d["kinds"][x["kind"]]))}</span></header>{"".join(parts)}</article>')
            self.index.append(["services", pk(x["title"]), pk(x["office"]), go_u, x.get("kw", "") + " " + x["title"]["en"], "dx-" + x["id"]])  # the Nepali key words are in kw
            out.append({"id": x["id"], "pid": "dx-" + x["id"], "art": self.svc_photo(x["id"]),
                        "q": x.get("kw", "") + " " + x["title"]["en"] + " " + x["title"]["ne"] + " " + x["office"]["en"] + " " + x["office"]["ne"], "html": html})
        return out

    def opt_only(self, O, k):
        """data-o: the options a part of the card belongs to. data-b: it also shows before one is chosen. The script and clean_urls.py read both."""
        if not (O and O.get("opts")):
            return ""
        if k == "fees":  # the whole table stands in for a choice; a chosen option has its own price
            return ' data-o="" data-b'
        sh = O.get("shared_" + k, O.get("shared", "all"))
        return "" if sh == "all" else f' data-o="{" ".join(sh)}" data-b'

    def opt_what(self, O):
        sh = O and O.get("opts") and O.get("shared_steps", O.get("shared", "all"))
        return f': {e(self.pick(next(o["t"] for o in O["opts"] if o["id"] == sh[0])))}' if sh and sh != "all" and len(sh) == 1 else ""

    def opt_facts(self, o):
        """The price and the time as the office states them, side by side. What it does not state is said, not guessed."""
        s, pk = self.s, self.pick
        if o.get("online"):
            return ""
        box = lambda k, ic, v, small: (f'<div class="opf{"" if v else " np"}"><dt>{icon(ic)}{s(k)}</dt><dd><b>{e(pk(v)) if v else s("op_np")}</b>'
                                       + (f'<small>{e(pk(small))}</small>' if small else "") + "</dd></div>")
        return f'<dl class="op-f">{box("op_price", "budget", o.get("price"), o.get("price_s"))}{box("op_time", "clock", o.get("time"), o.get("time_s"))}</dl>'

    def go_url(self, o):
        u = o["go"][0]
        return self.pick(u) if isinstance(u, dict) else u

    def opt_line(self, o):
        """Price and time in one short line, for a search result and the picker."""
        s, pk = self.s, self.pick
        return "" if o.get("online") else " · ".join(pk(v) for v in (o.get("price"), o.get("time")) if v)

    def opt_html(self, x, O, ext, host):
        s, pk = self.s, self.pick
        srcs = lambda o: f'<p class="svc-src">{e(s("sv_src").format(date=self.date(o.get("on") or self.opt_read)))} ' + ", ".join(ext(u[1], pk(u[0])) for u in o["src"]) + "</p>"
        if not O.get("opts"):
            return f'<div class="op-one">{self.opt_facts(O)}{srcs(O)}</div>'
        cid, out = "svc-" + x["id"], ""
        for o in O["opts"]:
            line = self.opt_line(o)
            out += f'<a class="btn line sm op-a" href="#{cid}/{o["id"]}" data-sp="{cid}/{o["id"]}"><b>{e(pk(o["t"]))}</b>' + (f"<small>{e(line)}</small>" if line else "") + "</a>"
        pan = ""
        for o in O["opts"]:
            go = f'<p class="svc-go"><a class="btn primary" href="{e(self.go_url(o))}" rel="noopener" target="_blank">{icon("ext")}{e(pk(o["go"][1]))}</a><span class="svc-host">{e(host(self.go_url(o)))}</span></p>' if o.get("go") else ""
            if o.get("form"):  # the office's own form, filled in on this site
                go += f'<p class="svc-links"><a class="btn line sm" href="{self.link("forms", "f=" + o["form"], "services")}">{icon("doc")}{s("op_form")}: {e(pk(self.opt_forms[o["form"]]))}</a></p>'
            if "pv" in o:
                go += f'<h4>{s("sv_pick_pv")}</h4><p class="svc-links">' + "".join(ext(l["u"] + o["pv"], pk(l["t"]), ' class="btn line sm"') for l in x["links"]) + "</p>"
            if o.get("more"):
                go += "".join(f'<p class="pvt-m">{ext(m["u"], pk(m["t"]))}<small>{e(pk(m["p"]))}</small></p>' for m in x.get("more_links", []))
            pan += (f'<section class="op-p" data-o="{o["id"]}" data-op-t="{e(pk(O["n"]))}: {e(pk(o["t"]))}" hidden><h3 class="op-h">{e(pk(o["t"]))}</h3>{self.opt_facts(o)}'
                    + (f'<ul class="svc-list">' + "".join(f"<li>{e(pk(t))}</li>" for t in o["li"]) + "</ul>" if o["li"] else "") + go + srcs(o) + "</section>")
        return (f'<nav class="op" aria-label="{s("op_pick")}"><p class="op-q"><span data-o="" data-b>{s("op_pick")}</span><span data-o="*" hidden>{s("op_other")}</span></p><div class="svc-links op-g">{out}</div></nav>{pan}')

    def services_view(self):
        """The Services page: tiles in a few groups with a box to find one. A tile opens the service's card in the pop-up (home.js);
        without scripts the cards show below the tiles."""
        s = self.s
        host = lambda u: u.split("//", 1)[-1].split("/", 1)[0].replace("www.", "")
        def money(n, cur="NPR"):
            if cur == "USD":
                return f"USD {n:,}" if self.lang == "en" else f"{n:,}".translate(NE_DIG) + " अमेरिकी डलर"
            return ("NPR " + f"{n:,}") if self.lang == "en" else ("रु. " + f"{n:,}".translate(NE_DIG))
        ext = lambda u, t, cls="": f'<a{cls} href="{e(u)}" rel="noopener" target="_blank">{e(t)}</a>'
        cards, guides = {}, []
        for x in self.services:
            pk = self.pick
            O = self.options.get(x["id"])
            parts = [f'<p class="svc-sum"{self.opt_only(O, "fees")}>{e(pk(x["sum"]))}</p>']  # once a kind is chosen, its price and time come first
            only = lambda k: self.opt_only(O, k)  # a part of the card that goes with some of its options only
            if O:
                parts.append(self.opt_html(x, O, ext, host))
            if x.get("start"):
                parts.append(f'<p class="svc-go"{only("start")}><a class="btn primary" href="{e(x["start"])}" rel="noopener" target="_blank">{icon("ext")}{e(pk(x["start_t"]) if x.get("start_t") else s("sv_open"))}'
                             f'</a><span class="svc-host">{e(host(x["start"]))}</span></p>')
            if O and O.get("opts") and x["id"] == "driving-licence":  # its options hold the links of the seven provinces
                pass
            elif x.get("tabs"):  # what to do first, then the province; plain radio buttons, so it works without scripts
                parts.append(f'<div class="pvt"><div class="pvt-t" role="radiogroup" aria-label="{s("sv_what")}">'
                             + "".join(f'<label><input type="radio" name="pvt-{x["id"]}" value="{t["id"]}"{" checked" if i == 0 else ""}><span>{icon(t["icon"])}{e(pk(t["t"]))}</span></label>' for i, t in enumerate(x["tabs"])) + "</div>"
                             + "".join(f'<div class="pvt-p" data-p="{t["id"]}"><h3 class="pvt-n">{e(pk(t["t"]))}</h3><p>{e(pk(t["p"]))}</p><h4>{s("sv_pick_pv")}</h4><p class="svc-links">'
                                       + "".join(ext(l["u"] + t["path"], pk(l["t"]), ' class="btn line sm"') for l in x["links"]) + "</p></div>" for t in x["tabs"])
                             + "".join(f'<p class="pvt-m">{ext(m["u"], pk(m["t"]))}<small>{e(pk(m["p"]))}</small></p>' for m in x.get("more_links", [])) + "</div>")
            elif x.get("links"):
                parts.append(f'<h3>{s("sv_links")}</h3><p class="svc-links">' + "".join(ext(l["u"], pk(l["t"]) + " · " + host(l["u"]), ' class="btn line sm"') for l in x["links"]) + "</p>")
            if x["steps"]:
                what = self.opt_what(O)
                parts.append(f'<div{only("steps")}><h3>{s("sv_steps")}{what}</h3><ol class="svc-steps">' + "".join(f"<li>{e(pk(t))}</li>" for t in x["steps"]) + "</ol></div>")
            else:
                parts.append(f'<h3>{s("sv_steps")}</h3><p class="muted">{s("sv_nosteps")}</p>')
            for y in x.get("lists", []):
                parts.append(f'<h3>{e(pk(y["h"]))}</h3><ul class="svc-list">' + "".join(f"<li>{e(pk(t))}</li>" for t in y["li"]) + "</ul>")
            if x.get("needs"):
                parts.append(f'<div{only("needs")}><h3>{s("sv_needs")}</h3><ul class="svc-list">' + "".join(f"<li>{e(pk(t))}</li>" for t in x["needs"]) + "</ul></div>")
            if x.get("fees"):
                f = x["fees"]
                rows = "".join(f'<tr><th scope="row">{e(pk(r[0]))}</th>' + "".join(f"<td>{money(v, f.get('cur', 'NPR'))}</td>" for v in r[1:]) + "</tr>" for r in f["rows"])
                parts.append(f'<div{only("fees")}><h3>{s("sv_fee")}</h3><div class="svc-tw"><table class="svc-fee"><thead><tr><td></td>' + "".join(f'<th scope="col">{e(pk(c))}</th>' for c in f["cols"])
                             + f'</tr></thead><tbody>{rows}</tbody></table></div><p class="svc-src">{s("sv_fee_src")} {", ".join(ext(u, host(u)) for u in (f["src"], f.get("src2")) if u)}</p></div>')
            elif x.get("fee") and not O:
                parts.append(f'<h3>{s("sv_fee")}</h3><p>{e(pk(x["fee"]))}</p>')
            if x.get("notes"):
                parts.append(f'<div{only("notes")}><h3>{s("sv_notes")}</h3><ul class="svc-list">' + "".join(f"<li>{e(pk(t))}</li>" for t in x["notes"]) + "</ul></div>")
            if x.get("gap"):
                parts.append(f'<p class="svc-gap">{icon("clock")}<span><b>{s("sv_gap")}:</b> {e(pk(x["gap"]))}</span></p>')
            parts.append(f'<p class="svc-src">{e(s("sv_src").format(date=self.date(x.get("read_on") or self.svc_read)))} {ext(x["src"], host(x["src"]))}</p>')
            ok = x.get("confirmed") == "yes"
            html = (f'<article class="sp" id="svc-{x["id"]}" data-sp-t="{e(pk(x["title"]))}"><header class="sp-h">{self.svc_photo(x["id"])}<div class="sp-ht">'
                    f'<h2 class="dlg-h">{e(pk(x["title"]))}</h2><p class="dlg-sub">{e(pk(x["office"]))}</p>'
                    f'<span class="svc-st {"ok" if ok else "part"}">{icon("check" if ok else "list")}{s("sv_ok" if ok else "sv_part")}</span></div></header>'
                    f'<div class="svc-b">{"".join(parts)}</div></article>')
            guides.append(html)
            cards[x["id"]] = {"pid": "svc-" + x["id"], "art": self.svc_photo(x["id"]),
                              "q": x.get("kw", "") + " " + x["title"]["en"] + " " + x["title"]["ne"] + " " + x["office"]["en"] + " " + x["office"]["ne"]}
            self.index.append(["services", pk(x["title"]), pk(x["office"]), x.get("start") or x["src"], x.get("kw", "") + " " + x["title"]["en"] + " " + x["title"]["ne"], "svc-" + x["id"]])
        direct = self.direct_cards()
        direct.append({"id": "postal", "pid": "dx-postal", "art": self.svc_photo("postal"), "html": self.postal_box(),
                       "q": "postal code post code postcode zip pin code hulak kod हुलाक कोड पोस्टल कोड जिप कोड ठेगाना"})
        for c in direct:
            cards[c["id"]] = c
        assert set(cards) == set(SVC_TILE), ("every service needs a tile title, hint and group in strings.SVC_TILE", set(cards) ^ set(SVC_TILE))
        groups = []
        for gid in SVC_GROUPS:
            tiles = ""
            for sid, (grp, title, hint) in SVC_TILE.items():
                if grp != gid:
                    continue
                c = cards[sid]
                q = " ".join((title[0], title[1], hint[0], hint[1], c["q"]))
                tiles += (f'<a class="sgt" href="#{c["pid"]}" data-sp="{c["pid"]}" data-q="{e(q)}">{c["art"]}'
                          f'<span class="sg-t"><b>{e(title[self.L])}</b><small>{e(hint[self.L])}</small></span>{icon("arrow", "i sg-go")}</a>')
            groups.append(f'<section class="sg-grp"><h2 class="sg-h">{s("sg_" + gid)}</h2><div class="sg n{tiles.count('class="sgt"')}">{tiles}</div></section>')
        def faq_box(g):
            f = self.faq_html("services", "faq-in", only=g)
            return (f'<details class="sg-faq"><summary>{icon("chat")}<span>{s("faq_" + g + "_h")}</span><i class="n">{self.num(f.count('<details class="fq">'))}</i>{icon("chev", "i chev")}</summary>{f}</details>') if f else ""
        faq = faq_box("services") + faq_box("border")
        head = self.page_head("services", s("sv_title"), s("sv_other"), s("sv_blurb"), with_filter=False)
        body = f'''<div class="wrap pb">
<div class="sg-find"><label class="sr" for="sg-q">{s("sg_find")}</label>{icon("search")}<input id="sg-q" type="search" data-sp-filter autocomplete="off" spellcheck="false" placeholder="{s("sg_ph")}"></div>
{self.menu_item("forms", "services", "mi mc sg-forms")}
<p class="sg-none" hidden>{s("sg_none")} <a href="{self.link("home", cur="services")}">{s("sg_none_a")}</a></p>
{"".join(groups)}
<div class="sp-store" data-sp-store><section id="direct">{"".join(c["html"] for c in direct)}</section><section id="guides">{"".join(guides)}</section></div><script>document.currentScript.previousElementSibling.hidden=true</script>
{faq}
<p class="sg-note">{icon("alert")}<span>{s("sv_safe")}</span></p>
<p class="sg-note">{icon("info")}<span>{s("sv_photo_note")} <a href="{self.link("about", "photos", "services")}">{s("ab_photo_h")}</a></span></p>
<p class="cta"><a class="btn line" data-nav="contact" href="{self.link("contact", cur="services")}">{icon("chat")}{s("suggest")}</a></p>
{self.more("services")}</div>'''
        return self.view("services", head + body)

    def brand_view(self):
        """Logos, colours, type and the rules of use. The files are in assets/brand/, copied from the logo pack."""
        s = self.s
        head = self.page_head("brand", s("br_title"), s("br_other"), s("br_blurb"), with_filter=False)
        b = self.base + "assets/brand/govtech-nepal-"

        def tile(f, label, dark=False):
            return (f'<figure class="bp-tile{" dark" if dark else ""}"><div class="bp-art"><img src="{b}{f}.svg?v=p1" alt="" loading="lazy"></div>'
                    f'<figcaption><b>{s(label)}</b><span><a href="{b}{f}.svg" download>SVG</a> · <a href="{b}{f}.png" download>PNG</a></span></figcaption></figure>')

        a = self.base + "assets/"
        logo = (tile("logo-wide-colour", "br_wide") + tile("logo-wide-reversed", "br_wide_d", True) + tile("logo-stacked-colour", "br_stack")
                + tile("logo-stacked-reversed", "br_stack_d", True) + tile("logo-wide-blue", "br_wide_b") + tile("logo-wide-white", "br_wide_w", True)
                + tile("mark-colour", "br_mark") + tile("mark-reversed", "br_mark_d", True)
                + tile("mark-blue", "br_mark_b") + tile("mark-white", "br_mark_w", True)
               + f'<figure class="bp-tile"><div class="bp-art"><img src="{a}favicon.svg" alt="" loading="lazy"></div><figcaption><b>{s("br_icon")}</b>'
                 f'<span><a href="{a}favicon.svg" download>SVG</a> · <a href="{a}favicon.ico" download>ICO</a></span></figcaption></figure>'
               + f'<figure class="bp-tile"><div class="bp-art"><img src="{a}icon-192.png" alt="" loading="lazy"></div><figcaption><b>{s("br_app")}</b>'
                 f'<span><a href="{a}apple-touch-icon.png" download>180</a> · <a href="{a}icon-192.png" download>192</a> · <a href="{a}icon-512.png" download>512</a></span></figcaption></figure>')
        sws = "".join(f'<li><i style="background:{h}"></i><span><b>{s(k)}</b><code>{h}</code><small>{s(k + "_u")}</small></span></li>'
                      for k, h in (("br_c1", "#003893"), ("br_c2", "#DC143C"), ("br_c6", "#FF5C77"), ("br_c3", "#0B1530"), ("br_c4", "#FFFFFF"), ("br_c5", "#EEF2FA")))
        types = (f'<div><small>Inter · {s("br_t1")}</small><p class="bp-inter" lang="en">GovTech Nepal</p></div>'
                 f'<div><small>Khand · {s("br_t2")}</small><p class="bp-khand" lang="ne">गभटेक नेपाल</p></div>'
                 f'<div><small>Mukta · {s("br_t3")}</small><p class="bp-mukta" lang="ne">सरकारी कार्यालय १३०७</p></div>')
        rules = "".join(f'<li>{s("br_u%d" % i)}</li>' for i in range(1, 7))
        body = f'''<div class="wrap pb">
<h2 class="sec-h">{icon("star")}{s("br_logo_h")}</h2><p class="sec-lead wide">{s("br_logo_p")}</p><div class="bp-grid">{logo}</div>
<h2 class="sec-h">{icon("swatch")}{s("br_col_h")}</h2><ul class="bp-sws">{sws}</ul>
<h2 class="sec-h">{icon("doc")}{s("br_type_h")}</h2><p class="sec-lead wide">{s("br_type_p")}</p><div class="bp-type">{types}</div>
<h2 class="sec-h">{icon("info")}{s("br_name_h")}</h2><p class="sec-lead wide">{s("br_name_p")}</p>
<h2 class="sec-h">{icon("check")}{s("br_use_h")}</h2><ul class="bp-rules">{rules}</ul>
{self.more("brand")}</div>'''
        return self.view("brand", head + body)

    # ---- chart parts: drawn as plain HTML and one small SVG, in three steps of the GovTech blue (c1 strongest); the exact figures stand in a table under each set
    def short(self, n):
        """A rounded figure for a tight spot: 26.9M in English, २.६९ करोड in Nepali."""
        if self.lang == "en":
            return f"{n / 1e6:.2f}M" if n < 1e7 and n >= 1e6 else f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.0f}K" if n >= 1e4 else f"{n:,}"
        v = f"{n / 1e7:.2f} करोड" if n >= 1e7 else f"{n / 1e5:.1f} लाख" if n >= 1e5 else str(n)
        return v.translate(NE_DIG)

    def ch_cols(self, c, small=False):
        """Columns for the same count at several dates, from zero. A year that is not over is drawn lighter and says so."""
        pk, top, n = self.pick, max(r["v"] for r in c["rows"]), len(c["rows"])
        out, main = [], max(i for i, r in enumerate(c["rows"]) if not r.get("part"))
        for i, r in enumerate(c["rows"]):
            up = f' style="bottom:calc({100 * top / r["v"]:.1f}% + .2rem)"' if small else ""  # clear of a taller neighbour
            lab = "" if small and i != main else f'<b{up}>{self.short(r["v"])}</b>'
            cls = " ".join(k for k, y in (("on", i == main), ("part", r.get("part"))) if y)
            tick = "" if small and n > 3 and i not in (0, main) else e(pk(r["s"]))
            out.append(f'<li{f' class="{cls}"' if cls else ""} data-tip="{e(pk(r["t"]))}: {self.big(r["v"])}">'
                       f'<span class="cc-p"><i style="height:{100 * r["v"] / top:.1f}%">{lab}</i></span><span class="cc-x">{tick}{f"<small>{e(pk(r["part"]))}</small>" if r.get("part") and not small else ""}</span></li>')
        return f'<ul class="cc{" sm" if small else ""}">{"".join(out)}</ul>'

    def ch_split(self, c, small=False):
        """One whole in its parts: a single bar, and under it each part with its own figure."""
        pk, tot = self.pick, sum(r["v"] for r in c["rows"])
        tr = (lambda v: v) if self.lang == "en" else (lambda v: v.translate(NE_DIG))
        bar = "".join(f'<i class="c{r["c"]}" style="flex-grow:{100 * r["v"] / tot:.2f}" data-tip="{e(pk(r["t"]))}: {self.big(r["v"])}"></i>' for r in c["rows"])
        keep = [r for r in c["rows"] if not small or r["v"] * 100 > tot]
        li = "".join(f'<li><span class="k c{r["c"]}"></span><span class="pd-l">{e(pk(r["t"]))}</span><span class="pd-v">{self.short(r["v"]) if small else self.big(r["v"])}{f"<small>{tr(r["pct"])}%</small>" if r.get("pct") else ""}</span></li>' for r in keep)
        return f'<div class="cs{" sm" if small else ""}"><div class="cs-b" aria-hidden="true">{bar}</div><ul>{li}</ul></div>'

    def ch_steps(self, c, small=False):
        """Steps out of one total, all on the scale of the first."""
        pk, top = self.pick, c["rows"][0]["v"]
        return f'<ul class="pd-rows ct{" sm" if small else ""}">' + "".join(
            f'<li><span class="pd-l">{e(pk(r["s"] if small else r["t"]))}</span><span class="pd-v">{self.short(r["v"]) if small else self.big(r["v"])}</span>'
            f'<span class="pd-bar" aria-hidden="true"><i class="c{r["c"]}" style="width:{100 * r["v"] / top:.1f}%"></i></span></li>' for r in c["rows"]) + "</ul>"

    def ch_meter(self, c, small=False):
        """Shares of 100 as progress bars: the pale track is the whole, always 100. The figure is the source's own."""
        assert all(0 <= r["v"] <= 100 for r in c["rows"]), "a progress bar ends at 100"
        return '<ul class="pd-rows ct">' + "".join(
            f'<li><span class="pd-l">{e(self.pick(r["t"]))}</span><span class="pd-v">{self.pct(r["v"])}</span>'
            f'<span class="pd-bar" aria-hidden="true"><i{f" class=c{r['c']}" if r.get("c") else ""} style="width:{r["v"]}%"></i></span></li>' for r in c["rows"]) + "</ul>"

    def pct(self, v):
        return f"{v}%" if self.lang == "en" else f"{v}%".translate(NE_DIG)

    def ch_rows(self, c):
        pk, top = self.pick, max(r["v"] for r in c["rows"])
        return '<ul class="pd-rows">' + "".join(
            f'<li><span class="pd-l">{e(pk(r["t"]))}</span><span class="pd-v">{self.big(r["v"])}</span><span class="pd-bar" aria-hidden="true"><i{" class=c1" if r["v"] == top else ""} style="width:{100 * r["v"] / top:.1f}%"></i></span></li>' for r in c["rows"]) + "</ul>"

    def ch_pair(self, c):
        """The same month in two years, two bars to a row, all on one scale."""
        pk, top = self.pick, max(v for r in c["rows"] for v in r["v"])
        key = "".join(f'<span><i class="k c{k}"></i>{e(pk(n))}</span>' for n, k in zip(c["names"], (3, 1)))
        return f'<p class="ck">{key}</p><ul class="cp">' + "".join(
            f'<li><span class="pd-l">{e(pk(r["t"]))}</span>' + "".join(f'<span class="cp-r"><span class="cp-b"><i class="c{k}" style="width:{100 * v / top:.1f}%"></i></span><span class="pd-v">{self.big(v)}</span></span>' for v, k in zip(r["v"], (3, 1)))
            + "</li>" for r in c["rows"]) + "</ul>"

    def ch_line(self, c):
        """Running totals over time, placed by month so that a shorter gap looks shorter; each line is named at its end."""
        pk, xs = self.pick, c["x"]
        end, top = xs[-1]["at"], max(v for r in c["series"] for v in r["v"]) * 1.04
        X, Y = (lambda i: 100 * xs[i]["at"] / end), (lambda v: 100 - 100 * v / top)
        when = lambda i: (f'{pk(xs[i]["m"])} {xs[i]["y"]}' if self.lang == "en" else f'{self.num(xs[i]["y"])} {pk(xs[i]["m"])}')
        lines = "".join(f'<polyline class="l{r["c"]}" points="{" ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(r["v"]))}"/>' for r in c["series"])
        grid = "".join(f'<line x1="0" x2="100" y1="{y}" y2="{y}"/>' for y in (0, 50, 100))
        dots = "".join(f'<i class="d c{r["c"]}" style="left:{X(i):.1f}%;top:{Y(v):.1f}%" data-tip="{e(pk(r["t"]))}, {e(when(i))}: {self.big(v)}"></i>' for r in c["series"] for i, v in enumerate(r["v"]))
        ends, low = "", -99
        for r in sorted(c["series"], key=lambda r: -r["v"][-1]):  # names at the line ends keep apart, so no two run into each other
            low = max(Y(r["v"][-1]), low + 22)
            ends += f'<span class="cl-e" style="top:{low:.1f}%">{e(pk(r["t"]))}<b>{self.short(r["v"][-1])}</b></span>'
        near = lambda i: 0 < i < len(xs) - 1 and X(i + 1) - X(i) < 20  # left out on a phone, where it would touch the last one
        ticks = "".join(f'<span{" class=nr" if near(i) else ""} style="left:{X(i):.1f}%">{e(pk(t["m"]))}<br>{self.num(t["y"])}</span>' for i, t in enumerate(xs))
        return (f'<div class="cl"><div class="cl-p"><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><g class="g">{grid}</g>{lines}</svg>{dots}{ends}</div>'
                f'<div class="cl-x" aria-hidden="true">{ticks}</div></div>')

    def exact(self, x):
        """Every figure of a set, unrounded, in one closed table."""
        s, pk = self.s, self.pick
        row = lambda a, *v: f'<tr><th scope="row">{e(a)}</th>{"".join(f"<td>{self.big(n)}</td>" for n in v)}</tr>'
        when = lambda t: (f'{pk(t["m"])} {t["y"]}' if self.lang == "en" else f'{self.num(t["y"])} {pk(t["m"])}')
        out = []
        for c in x["charts"]:
            if c["k"] in ("line", "pair"):
                heads = [pk(r["t"]) for r in c["series"]] if c["k"] == "line" else [pk(n) for n in c["names"]]
                body = "".join(row(when(t), *(r["v"][i] for r in c["series"])) for i, t in enumerate(c["x"])) if c["k"] == "line" else "".join(row(pk(r["t"]), *r["v"]) for r in c["rows"])
                out.append(f'<table><caption>{e(pk(c["t"]))}</caption><thead><tr><td></td>{"".join(f"<th scope=col>{e(h)}</th>" for h in heads)}</tr></thead><tbody>{body}</tbody></table>')
            elif c["k"] == "cols":
                out.append(f'<table><caption>{e(pk(c["t"]))}</caption><tbody>{"".join(row(pk(r["t"]), r["v"]) for r in c["rows"])}</tbody></table>')
        return f'<details class="pd-x"><summary>{icon("grid")}{s("dt_exact")}{icon("chev")}</summary><div class="pd-xt">{"".join(out)}</div></details>' if out else ""

    def nu(self, n):
        """A rounded figure as number and unit: ("२.६९", "करोड"), ("26.9", "million")."""
        if self.lang == "en":
            return (f"{n / 1e6:.1f}" if n >= 1e7 else f"{n / 1e6:.2f}", "million") if n >= 1e6 else (f"{n:,}", "")
        v = self.short(n).split(" ")
        return v[0], v[1] if len(v) > 1 else ""

    def pv_map(self, rows, own=True):
        """The seven provinces in steps of blue by count, the largest in red. The second map on a page reuses the shapes of the first and names each province."""
        pk, top = self.pick, max(r["v"] for r in rows)
        by = {r["t"]["en"]: r for r in rows}
        step = lambda n: .12 + .88 * (by[n]["v"] / top) ** 2
        if own:
            assert set(by) == {p["name"] for p in self.map["provinces"]}, "one figure for every province"
            thin = lambda d: re.sub(r"\d+\.\d+", lambda x: str(round(float(x.group()))), d)
            paths = "".join(f'<path{" class=top" if by[p["name"]]["v"] == top else ""} d="{thin(p["d"])}" fill-opacity="{step(p["name"]):.2f}"><title>{e(pk(by[p["name"]]["t"]))}: {self.big(by[p["name"]]["v"])}</title></path>' for p in self.map["provinces"])
            body = f'<g id="pvm">{paths}</g>'
        else:
            at = PV_AT
            body = '<use href="#pvm"/>' + "".join(f'<text x="{at[n][0]}" y="{at[n][1]}"{" class=top" if by[n]["v"] == top else " class=hi" if step(n) > .5 else ""}>{e(pk(by[n]["t"]))}</text>' for n in by)
        return f'<svg class="pvm" viewBox="0 0 {self.map["w"]} {self.map["h"]}" role="img" aria-label="{self.s("dt_map")}">{body}</svg>'

    def bento(self, cur):
        """The dashboard tiles, on the Data page and on the home page: one topic, one large number, one chart, the date and who published it.
        A tile opens its set (the pd-<id> card of data_view) in the pop-up; from the home page it leads to the Data page with that card open."""
        s, pk, by = self.s, self.pick, {x["id"]: x for x in self.stats["sets"]}
        ch = lambda i, n: by[i]["charts"][n]["rows"]
        def bars(rows, name, top, fig=None):
            return '<ul class="bt-bars">' + "".join(
                f'<li><span>{e(pk(name(r)))}</span><b>{(fig if fig and i else self.short)(v)}</b><i><u class="c{(1, 2, 3)[i] if len(rows) > 2 else (1, 3)[i] if fig else (3, 1)[i]}" style="width:{100 * v / top:.1f}%"></u></i></li>' for i, (r, v) in enumerate(rows)) + "</ul>"
        def cols(rows, main):
            top = max(r["v"] for r in rows)
            return '<ul class="bt-cols" aria-hidden="true">' + "".join(
                f'<li{" class=on" if i == main else " class=part" if r.get("part") else ""} data-tip="{e(pk(r["t"]))}: {self.big(r["v"])}"><i style="--h:{r["v"] / top:.3f}"></i><small>{e(pk(r["s"])) if i in (0, main) or len(rows) < 4 else ""}</small></li>' for i, r in enumerate(rows)) + "</ul>"
        def shares(rows):  # progress bars: the track is always 100
            return '<ul class="bt-bars">' + "".join(f'<li><span>{t}</span><b>{self.pct(v)}</b><i><u class="c{k}" style="width:{v}%"></u></i></li>' for t, v, k in rows) + "</ul>"
        def split(rows, key):
            return ('<div class="bt-split" aria-hidden="true">' + "".join(f'<i class="c{k}" style="flex-grow:{r["v"] / 1e5:.1f}"></i>' for r, k in zip(rows, (1, 2, 3))) + '</div><ul class="bt-key">'
                    + "".join(f'<li><i class="k c{k}"></i>{e(pk(r["t"]))} <b>{self.short(r["v"])}</b></li>' for r, k in zip(rows[:key], (1, 2))) + "</ul>")
        nid, pas, lic, fib, four, vot = ch("nid", 0), ch("passport", 0), by["licence"]["tiles"], ch("telecom", 1), ch("telecom", 2), ch("voters", 1)
        use, who, pan, civ = ch("internet", 0)[0]["v"], ch("internet", 1), ch("pan", 0), ch("civil", 0)
        tw = ch("coverage", 1)
        towers = '<ul class="bt-bars">' + "".join(f'<li><span>{s("bt_tower").format(o=e(pk(r["t"])))}</span><b>{self.big(r["v"])}</b><i><u class="c{k}" style="width:{100 * r["v"] / tw[0]["v"]:.1f}%"></u></i></li>' for r, k in zip(tw, (1, 2))) + "</ul>"
        main = max(i for i, r in enumerate(pas) if not r.get("part"))
        qr, ibf, cip, dem, acc = ch("payments", 0), ch("payments", 1), ch("nchl", 0), ch("shares", 0), by["payments"]["tiles"]
        bn = lambda v: f"{v / 1e3:,.0f}B" if self.lang == "en" else f"{v / 1e5:.1f} खर्ब".translate(NE_DIG)  # the source counts in million rupees
        T = [("int", "internet", "hd_int", self.pct(use), s("bt_int"), shares([(s("bt_int1"), use, 1), (e(pk(who[2]["t"])), who[2]["v"], 2), (e(pk(who[3]["t"])), who[3]["v"], 3)]), "hd_nso"),
             ("nid", "nid", "hd_nid", nid[0]["v"], s("bt_nid"), bars([(r, r["v"]) for r in nid], lambda r: r["s"], nid[0]["v"]), "hd_don"),
             ("vot", "voters", "hd_vot", by["voters"]["tiles"][0]["v"], s("bt_vot"), self.pv_map(vot, own=MULTI or cur == "home"), "hd_ec"),
             ("g4", "telecom", "hd_4g", by["telecom"]["tiles"][1]["v"], s("bt_sub"), split(four, 2), "hd_nta"),
             ("fib", "telecom", "hd_ftth", fib[-1]["v"], s("bt_sub"), cols(fib, len(fib) - 1), "hd_nta"),
             ("cov", "coverage", "hd_cov", by["coverage"]["tiles"][0]["v"], s("bt_cov"), towers, "hd_ntc"),
             ("pas", "passport", "hd_pas", pas[main]["v"], s("bt_pas").format(y=pk(pas[main]["t"])), cols(pas, main), "hd_es"),
             ("lic", "licence", "hd_lic", lic[0]["v"], s("bt_lic"), bars([(s("bt_lic1"), lic[0]["v"]), (s("bt_lic2"), lic[1]["v"])], lambda t: {"en": t, "ne": t}, lic[0]["v"], self.big), "hd_es"),
             ("pan", "pan", "hd_pan", by["pan"]["tiles"][0]["v"], s("bt_pan"), split(pan, 2), "hd_es"),
             ("civ", "civil", "hd_civ", by["civil"]["tiles"][0]["v"], s("bt_civ"), bars([(r, r["v"]) for r in civ[:3]], lambda r: r["t"], civ[0]["v"]), "hd_don"),
             ("qr", "payments", "hd_qr", qr[-1]["v"], s("bt_qr"), cols(qr, len(qr) - 1), "hd_nrb3"),
             ("cip", "nchl", "hd_cip", cip[-1]["v"], s("bt_cip"), cols(cip, len(cip) - 1), "hd_nchl"),
             ("ibf", "payments", "hd_ibf", (("NPR " if self.lang == "en" else "रु. ") + bn(ibf[0]["v"]).rstrip("B").replace(" खर्ब", ""), "billion" if self.lang == "en" else "खर्ब"), s("bt_ibf"),
              '<ul class="bt-bars">' + "".join(f'<li><span>{e(pk(r["t"]))}</span><b>{bn(r["v"])}</b><i><u class="c{k}" style="width:{100 * r["v"] / ibf[0]["v"]:.1f}%"></u></i></li>' for r, k in zip(ibf[:2], (1, 2))) + "</ul>", "hd_nrb2"),
             ("mob", "payments", "hd_mob", acc[0]["v"], s("bt_mob"), bars([(r, r["v"]) for r in acc[:3]], lambda r: r["t"], acc[0]["v"]), "hd_nrb"),
             ("dem", "shares", "hd_dem", dem[0]["v"], s("bt_dem"), bars([(r, r["v"]) for r in dem], lambda r: r["s"], dem[0]["v"]), "hd_cdsc")]
        if cur == "home":  # the home page keeps to one large row and one small one
            T = [x for x in T if x[0] in ("int", "nid", "vot", "g4", "pas", "lic", "qr")]
        li = []
        for k, (cls, sid, t, n, cap, vis, src) in enumerate(T):
            v, unit = n if isinstance(n, tuple) else (n[:-1], "%") if isinstance(n, str) else self.nu(n)
            sp = "" if cur == "home" and MULTI else f' data-sp="pd-{sid}"'
            li.append(f'<li class="bt bt-{cls}{" t-k" if cls in ("int", "g4", "cip") else " t-r" if cls == "pas" else ""}" style="--i:{k}"><a href="{self.link("data", "pd-" + sid, cur)}"{sp}>'
                      f'<span class="bt-t">{s(t)}{icon("arrow")}</span><div class="bt-h"><b class="bt-n">{v}{(("" if unit == "%" else " ") + f"<small>{unit}</small>") if unit else ""}</b><span class="bt-c">{e(cap)}</span></div>'
                      f'<div class="bt-v">{vis}</div><span class="bt-s">{s(src)}</span></a></li>')
        return f'<ul class="bt-g{" bt-full" if cur == "data" else ""}" data-rise>{"".join(li)}</ul>'

    def data_view(self):
        """Public figures (data/stats.json) as a dashboard: tiles first; each set, with every figure, note and source, is a card that opens in the pop-up."""
        s, pk, d = self.s, self.pick, self.stats
        ext = lambda u, t: f'<a href="{e(u)}" rel="noopener" target="_blank">{t}</a>'
        tr = (lambda v: v) if self.lang == "en" else (lambda v: v.translate(NE_DIG))
        known = {o["id"] for o in self.d["offices"]}

        def office(x):
            if x.get("office_id") in known:
                return f' <a class="pd-oc" href="{self.office_href({"id": x["office_id"]})}">{icon("federal")}{s("dt_office")}</a>'
            return ""

        def rows(g):  # voters by province: the map beside the list
            return f'<div class="pd-map">{self.pv_map(g["rows"], own=False)}{self.ch_rows(g)}</div>' if g["t"]["en"] == "Voters by province" else self.ch_rows(g)

        draw = {"cols": self.ch_cols, "split": self.ch_split, "steps": self.ch_steps, "rows": rows, "pair": self.ch_pair, "line": self.ch_line, "meter": self.ch_meter}
        cards = []
        for x in d["sets"]:
            pick = "".join(f'<a href="#pd-{y["id"]}" data-sp="pd-{y["id"]}"{" aria-current=true" if y is x else ""}>{e(pk(y["title"]))}</a>' for y in d["sets"])
            tiles = "".join(f'<li><b>{self.big(t["v"])}</b><span>{e(pk(t["t"]))}</span></li>' for t in x["tiles"])
            tiles = f'<ul class="pd-tiles">{tiles}</ul>' if tiles else ""
            th = f'<p class="pd-th">{e(pk(x["tiles_h"]))}</p>' if x.get("tiles_h") else ""
            groups = []
            for g in x["charts"]:
                tab = g.get("tab")
                tab = pk(tab) if isinstance(tab, dict) else s("dt_tab").format(n=tr(tab)) if tab else ""
                wide = g.get("wide") or g["k"] in ("line", "steps", "rows") or x["id"] in ("passport", "voters")  # one alone in its row takes the full width
                groups.append(f'<section class="pd-g{" wide" if wide else ""}"><h3>{e(pk(g["t"]))}{f" <small>{e(tab)}</small>" if tab else ""}</h3>{draw[g["k"]](g)}</section>')
            news = f'<p class="pd-news"><b>{icon("chat")}{e(pk(x["news"]["by"]))}</b>{e(pk(x["news"]["p"]))}</p>' if x.get("news") else ""
            notes = "".join(f'<p class="pd-note">{e(pk(n))}</p>' for n in x.get("notes", []))
            meta = [ext(x["src"], e(pk(x["doc"])) + icon("ext"))]
            if x.get("published"):
                meta.append(s("dt_pub").format(date=self.date(x["published"])))
            meta.append(s("dt_read").format(date=self.date(d["read_on"])))
            more = "".join(f'<span>{ext(k["u"], e(pk(k["t"])) + icon("ext"))}</span>' for k in x.get("links", []))
            url = f'{CANON}{"" if self.lang == "en" else "ne/"}data.html#pd-{x["id"]}'
            cards.append(f"""<article class="sp pd" id="pd-{x["id"]}" data-sp-t="{e(pk(x["title"]))}">
<nav class="pd-pick" aria-label="{s("dt_jump")}">{pick}</nav>
<header class="pd-h"><span class="ico">{icon(x["icon"])}</span><div class="pd-ht"><h2 class="dlg-h">{e(pk(x["title"]))}</h2><p class="pd-of">{e(pk(x["office"]))}{office(x)}</p></div><span class="pd-when">{icon("clock")}{e(pk(x["when"]))}</span></header>
{th}{tiles}
{f'<div class="pd-groups">{"".join(groups)}</div>' if groups else ""}
{news}{notes}{self.exact(x)}
<p class="pd-src"><b>{s("dt_src")}:</b> <span>{" · ".join(meta)}</span>{more}</p>
<p class="pd-sh"><button type="button" class="btn line sm" data-copy-link="{e(url)}">{icon("link")}<span>{s("sh_link")}</span></button><button type="button" class="btn line sm" data-share-link="{e(url)}" data-share-t="{e(pk(x["title"]))} · {s("dt_title")}" hidden>{icon("share")}<span>{s("sh_native")}</span></button></p>
</article>""")
            self.index.append(["data", pk(x["title"]), pk(x["office"]), "", x["kw"] + " " + x["title"]["en"] + " " + x["office"]["en"], "pd-" + x["id"]])
        gaps = "".join(f'<li><b>{e(pk(g["title"]))}</b><span>{e(pk(g["office"]))}{office(g)}</span><p>{e(pk(g["why"]))}</p></li>' for g in d["gaps"])
        head = self.page_head("data", s("dt_title"), "", s("dt_sub"), with_filter=False)
        body = f"""<div class="wrap pb">
{self.bento("data")}
<div class="sp-store" data-sp-store="{s("dt_title")}">{"".join(cards)}</div><script>document.currentScript.previousElementSibling.hidden=true</script>
<p class="sg-note">{icon("info")}<span>{s("dt_lead")}</span></p>
<details class="pd-gapx" id="pd-gaps"><summary>{icon("clock")}<span>{s("dt_gap_h")}</span><i class="n">{self.num(len(d["gaps"]))}</i>{icon("chev", "i chev")}</summary>
<p>{s("dt_gap_p")}</p><ul class="pd-gaps">{gaps}</ul>
<p class="cta"><a class="btn line" data-nav="contact" href="{self.link("contact", cur="data")}">{icon("chat")}{s("dt_tell")}</a></p></details>
{self.more("data")}</div>"""
        return self.view("data", head + body)

    def postal_words(self):
        """One entry per row of the postal list: title, line under it, worked-out local level (or empty) and the words a search looks in."""
        en = self.lang == "en"
        dmap = {x["name"]: x for x in self.map["districts"]}
        pvn = lambda p: p if en else PROVINCE_NE[p]
        dn = lambda n: n if en else dmap[n]["ne"]
        KIND, TYPE = POSTAL_KIND, POSTAL_TYPE
        rows = self.postal["rows"]
        # worked out by us, not printed in the list: the local level behind an office named by district only
        towns = {t["lcode"]: t for t in self.postal_towns["towns"]}
        assert all(x["kind"] != "po" for x in rows if x["lcode"] in towns) and len(towns) == sum(x["lcode"] in towns for x in rows)
        out = []
        for x in rows:
            kind, where = KIND[x["kind"]][self.L], f'{dn(x["district"])}, {pvn(x["prov"])}'
            if x["kind"] == "po":
                title, sub = f'{x["place"]} {TYPE[x["type"]][self.L]}', f"{kind} · {where}"
            else:
                title, sub = kind, where
            key = " ".join([x["name"], x["place"], TYPE[x["type"]][0] if x["type"] else "", TYPE[x["type"]][1] if x["type"] else "", KIND[x["kind"]][0], KIND[x["kind"]][1],
                            x["district"], dmap[x["district"]]["ne"], x["prov"], PROVINCE_NE[x["prov"]], x["lcode"], x["pcode"]]).lower()
            name, t = "", towns.get(x["lcode"])
            if t:
                name = f'{t["en"] if en else t["ne"]} {TYPE[t["type"]][self.L]}'
                key += " " + " ".join([t["en"], t["ne"], *TYPE[t["type"]]]).lower()
            out.append({"title": title, "sub": sub, "town": name, "key": key})
        return out

    # the subjects of the forms page, in the order they are shown: section heading in English, address, icon
    FORM_SUBJECTS = [
        (("People and family", "नागरिक र परिवार"), [("Citizenship", "citizenship", "user"), ("National ID and passport", "national-id", "card"), ("Birth, marriage and death registration", "vital", "cal"), ("Ward letters and certificates", "ward", "local"), ("Allowances, disability and relief", "allowances", "users"), ("Health insurance", "health", "plus"), ("Voter roll", "voter", "list"), ("Certifying and protection", "certifying", "authority")]),
        (("Land, vehicles, tax and work", "जग्गा, सवारी, कर र काम"), [("Land and survey", "land", "province"), ("Vehicles and licences", "vehicles", "card"), ("Public transport", "transport", "bus"), ("PAN and tax", "tax", "budget"), ("Employment", "work", "users")]),
        (("Business and permits", "व्यवसाय र अनुमति"), [("Industry", "industry", "wrench"), ("Cooperatives", "cooperatives", "users"), ("Organisations and non-resident Nepalis", "organisations", "globe"), ("Hotels and tourism", "tourism", "home"), ("Medicines", "medicines", "pill"), ("Education consultancies", "consultancies", "cap"), ("Press and broadcasting", "press", "notice"), ("Agriculture: seeds and pesticides", "agriculture", "leaf"), ("Water resources", "water", "swatch"), ("Wildlife and hunting", "wildlife", "paw"), ("Arms licences", "arms", "alert"), ("Visas and trekking", "visas", "globe")]),
        (("Courts, complaints and information", "अदालत, उजुरी र सूचना"), [("Courts", "courts", "commission"), ("Victims and domestic violence", "victims", "phone"), ("Complaints and legal aid", "complaints", "mail"), ("Asking for information", "information", "info")])]
    # the office buttons: the ones most people need stay in sight, the rest open from one button, by kind
    FORM_OFFICES = (["dao", "ward", "malpot", "yatayat", "napi"], [
        (("Near you", "नजिकका कार्यालय"), ["palika", "aao", "kar", "esc", "police", "election", "lac", "industry", "coop", "water", "any"]),
        (("Departments and ministries", "विभाग, मन्त्रालय र आयोग"), ["dotm", "tourism", "dda", "sqcc", "pqpmc", "dnpwc", "moest", "doi", "moics", "dcscp", "dofe", "dol", "doim", "mission", "hib", "nic", "doib"]),
        (("Courts", "अदालत र सरकारी वकिल"), ["dcourt", "hcourt", "scourt", "prosecutor"])])

    def forms_view(self):
        """Application forms: the list and its script come from data/forms/ (made by the forms' own build), the head and the foot are the site's."""
        s, pk = self.s, self.pick
        t = (DATA / "forms" / f"forms-{self.lang}.html").read_text(encoding="utf-8")
        a = t.index('<div class="wrap fm"')
        body, tail = t[a:].rsplit("</div></section>", 1)
        tail = tail.split("</main>")[0].rstrip()  # a whole page was handed over: its foot is not ours to repeat
        assert tail.count("<script") == 2 and "<footer" not in tail
        body = re.sub(r'<button type="button" class="pc-chip" data-office="[a-z]+"[^>]*>[^<]*<small>[0०]</small></button>', "", body)  # an office with no form yet
        chips = re.findall(r'<button type="button" class="pc-chip" data-office="[a-z]*"[^>]*>[^<]*<small>[^<]*</small></button>', body)
        by = {re.search(r'data-office="([a-z]*)"', c).group(1): c for c in chips}
        top, groups = self.FORM_OFFICES
        known = top + [o for _, os in groups for o in os]
        others = sum(1 for f in self.forms if set(f["offices"]) - set(top))  # forms, as on the other buttons
        assert set(by) - {""} <= set(known) and len(known) == len(set(known)), set(by) - set(known)
        rest = "".join(f'<div class="fm-og"><h3>{e(pk(dict(en=h[0], ne=h[1])))}</h3><div class="pc-chips">{"".join(by[o] for o in os if o in by)}</div></div>' for h, os in groups)
        assert len(chips) > 10 and "".join(chips) in body and 'data-office=""' in chips[0]
        body = body.replace("".join(chips), "".join(by[o] for o in [""] + top) + f'<details class="fm-more"><summary class="pc-chip">{s("fm_more")} <small>{self.num(others)}</small>{icon("chev", "i chev")}</summary><div class="fm-ogs">{rest}</div></details>')
        # subject cards: each opens its own section; without the script every section shows, as before
        en = (DATA / "forms" / "forms-en.html").read_text(encoding="utf-8")
        SEC = r'<section class="fm-sec" data-forms-sec><h2 class="fm-h">([^<]*)</h2>'
        heads, names = [html.unescape(x) for x in re.findall(SEC, en)], re.findall(SEC, body)
        slug = {h: (a, i) for _, l in self.FORM_SUBJECTS for h, a, i in l}
        assert set(heads) == set(slug) and len(heads) == len(names) == body.count("data-forms-sec"), set(heads) ^ set(slug)
        name, counts, parts = dict(zip(heads, names)), {}, body.split('<section class="fm-sec" data-forms-sec>')
        for h, x in zip(heads, parts[1:]):
            counts[h] = len(re.findall(r'data-form="(?!online")', x))
        assert sum(counts.values()) == len(self.forms)
        body = parts[0] + "".join(f'<section class="fm-sec" data-forms-sec="{slug[h][0]}">{x}' for h, x in zip(heads, parts[1:]))
        cards = "".join(
            f'<h2 class="fm-h">{e(pk(dict(en=g[0], ne=g[1])))}</h2><div class="fm-subs n{len(l)}">' + "".join(
                f'<a class="fm-sub" href="forms.html?subject={a}" data-subject="{a}">{icon(i)}<span><b>{name[h]}</b><small>{self.num(counts[h])} {s("fm_one") if counts[h] == 1 else s("fm_many")}</small></span></a>' for h, a, i in l) + "</div>"
            for g, l in self.FORM_SUBJECTS)
        # small signs only this page needs
        own = {"bus": '<rect x="4.5" y="4" width="15" height="13.5" rx="2.5"/><path d="M4.5 11.5h15M12 4v7.5M7.500 14.500h.01M16.500 14.500h.01M7 17.500v2.500M17 17.500v2.500"/>',
               "leaf": '<path d="M5.500 18.500c-1.500-8 3.500-13 14-13 0 10.500-5.500 15.500-13 13z"/><path d="M4 20.500c2.500-5 6-8 10.500-10"/>',
               "paw": '<path d="M12 12.500c2.500 0 5 2.800 5 5 0 1.700-1.300 2.500-2.700 2.200-1.600-.4-3-.4-4.600 0C8.300 20 7 19.200 7 17.500c0-2.200 2.500-5 5-5z"/><ellipse cx="5.500" cy="11.500" rx="1.500" ry="2"/><ellipse cx="9.300" cy="6.700" rx="1.500" ry="2.100"/><ellipse cx="14.700" cy="6.700" rx="1.500" ry="2.100"/><ellipse cx="18.500" cy="11.500" rx="1.500" ry="2"/>',
               "pill": '<rect x="2.500" y="8" width="19" height="8" rx="4" transform="rotate(-45 12 12)"/><path d="M9.200 9.200l5.600 5.600"/>',
               "cap": '<path d="M2.500 9.500 12 5l9.500 4.500L12 14z"/><path d="M6.500 11.500V16c1.500 1.600 3.300 2.300 5.500 2.300s4-.7 5.500-2.300v-4.500M21.500 9.500V15"/>'}
        assert not set(own) & set(SYM)
        cards = '<svg style="position:absolute;width:0;height:0;overflow:hidden" aria-hidden="true">' + "".join(f'<symbol id="i-{k}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{v}</symbol>' for k, v in own.items()) + "</svg>" + cards
        body = body.replace('"#i-map"', '"#i-province"')  # the set's name for the map sign
        used = set(re.findall(r'href="#i-([a-z0-9-]+)"', body + cards))
        assert used <= set(SYM) | set(own), used - set(SYM) - set(own)
        mark = '<p class="fm-n" data-forms-n role="status">'
        assert body.count(mark) == 1
        body = body.replace(mark, f'<p class="fm-back" data-forms-back hidden><a class="btn line" href="forms.html">{icon("back")}{s("fm_back")}</a></p>' + mark)
        first = body.index('<section class="fm-sec"')
        body = body[:first] + f'<nav class="fm-cats" data-forms-cats aria-label="{s("fm_subjects")}">{cards}</nav><script>(function(c){{c.add("fm-js");setTimeout(function(){{c.remove("fm-js")}},5000)}})(document.currentScript.parentNode.classList)</script>' + body[first:]
        assert body.count('data-form="') == len(self.forms) + body.count('data-form="online"')  # and the online registration of births and the like
        body = re.sub(r' data-v="[0-9a-f]+"', f' data-v="{asset_v("forms.js")}"', body)
        tail = re.sub(r'((?:\.\./)?)(forms\.js|assets/forms/forms-data\.js)\?v=[0-9a-f]+', lambda m: f"{m[1]}{m[2]}?v={asset_v(m[2])}", tail)
        head = self.page_head("forms", s("fm_title"), s("fm_other"), s("fm_blurb"), count=len(self.forms), with_filter=False)
        self.index.append(["forms", s("fm_title"), s("fm_idx"), "", "application form forms nibedan nivedan niwedan phaaram faram anusuchi schedule template print निवेदन फाराम फारम अनुसूची ढाँचा"])
        words = dict(re.findall(r'data-form="([a-z0-9-]+)" data-offices="[^"]*" data-s="([^"]*)"', t))
        for f in self.forms:
            office = f["office_name"] if f.get("office_name") else None
            self.index.append(["forms", pk(f["title"]), pk(office) if office else pk(f["use"]), f["id"], "form nibedan फाराम निवेदन " + html.unescape(words[f["id"]])])
        return self.view("forms", head + body + self.more("forms") + "</div>") + tail

    def postal_view(self):
        """Postal code finder over the list in data/postal.json. Office names and codes stay as the list prints them."""
        s, pd = self.s, self.postal
        en = self.lang == "en"
        dmap = {x["name"]: x for x in self.map["districts"]}
        pvn = lambda p: p if en else PROVINCE_NE[p]
        dn = lambda n: n if en else dmap[n]["ne"]
        slug = lambda n: re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
        TYPE, towns, words = POSTAL_TYPE, self.postal_towns["towns"], {}
        rows = pd["rows"]
        for x, w in zip(rows, self.postal_words()):
            words[x["lcode"]] = w

        def card(x):
            w = words[x["lcode"]]
            title, sub, key = w["title"], w["sub"], w["key"]
            town = f'<p class="pc-town">{icon("district")}<span><b>{e(w["town"])}</b> <small>{s("pc_worked")}</small></span></p>' if w["town"] else ""
            flag = f'<p class="pc-flag">{icon("info")}<span>{s("pc_flag")}</span></p>' if x.get("flag") else ""
            return (f'<article class="pzc" data-pc="{x["pcode"]}" data-d="{slug(x["district"])}" data-k="{e(key)}">'
                    f'<div class="pc-t"><b>{e(title)}</b><span>{e(sub)}</span></div>{town}'
                    f'<p class="pc-code"><span class="pc-num" aria-label="{s("pc_code")} {x["pcode"]}">{x["pcode"][:5]}<i>{x["pcode"][5:]}</i></span>'
                    f'<button type="button" class="pc-copy" data-copy="{x["pcode"]}" aria-label="{s("pc_copy")} {x["pcode"]}">{icon("copy")}<span>{s("pc_copy")}</span></button></p>'
                    f'<p class="pc-meta">{s("pc_lcode")} <b>{x["lcode"]}</b> · {s("pc_ward")} <b>{x["ward"]}</b></p>{flag}</article>')

        provs, dists, store = [], [], []
        for pv in PROVINCES:
            prs = [x for x in rows if x["prov"] == pv]
            provs.append(f'<button type="button" class="pc-chip" data-pc-pv="{pv}" aria-pressed="false">{e(pvn(pv))}<small>{self.num(len(prs))}</small></button>')
            order = []
            for x in prs:
                if x["district"] not in order:
                    order.append(x["district"])
            blocks = []
            for d in order:
                drs = [x for x in prs if x["district"] == d]
                dists.append(f'<button type="button" class="pc-chip" data-pc-d="{slug(d)}" data-pv="{pv}" aria-pressed="false" hidden>{e(dn(d))}<small>{self.num(len(drs))}</small></button>')
                blocks.append(f'<h3 class="pc-dh" id="pc-{slug(d)}">{e(dn(d))} <small>{self.num(len(drs))}</small></h3><div class="pc-grid">{"".join(card(x) for x in drs)}</div>')
            store.append(f'<section><h2 class="sec-h">{icon("district")}{e(pvn(pv))} <small>{self.num(len(prs))}</small></h2>{"".join(blocks)}</section>')
        assert len(dists) == 77 and len(rows) == 753

        ex = rows[0]
        assert ex["kind"] == "po" and ex["pcode"][:5] == ex["lcode"]
        seg = [(ex["pcode"][0], s("pc_seg_p"), pvn(ex["prov"])), (ex["pcode"][1:3], s("pc_seg_d"), dn(ex["district"])),
               (ex["pcode"][3:5], s("pc_seg_l"), f'{ex["place"]} {TYPE[ex["type"]][self.L]}'), (ex["pcode"][5:], s("pc_seg_w"), f'{s("pc_ward")} {ex["ward"]}')]
        how = (f'<section class="pc-how"><h2 class="sg-h">{s("pc_how_h")}</h2><p>{s("pc_how_p").format(code=ex["pcode"])}</p>'
               f'<ol class="pc-seg">{"".join(f"<li><b>{a}</b><span>{e(b)}</span><small>{e(c)}</small></li>" for a, b, c in seg)}</ol></section>')
        doc = pd["doc"]
        src = s("pc_src_p").format(title=e(doc["title"]), pages=self.num(doc["pages"]), made=self.date(doc["file_made"]), got=self.date(doc["received"]))
        dept = ""
        if any(o["id"] == "o-postalservice" for o in self.d["offices"]):
            dept = f' <a class="pd-oc" href="{self.office_href({"id": "o-postalservice"})}">{icon("federal")}{s("pc_dept")}</a>'
        note_en = "" if en else f'<p class="sg-note">{icon("info")}<span>{s("pc_en_note")}</span></p>'
        head = self.page_head("postal", s("pc_title"), s("pc_other"), s("pc_blurb"), count=len(rows), with_filter=False)
        body = f'''<div class="wrap pb pc-page" data-pc-root data-l-n="{s("pc_l_n")}" data-l-more="{s("pc_l_more")}" data-l-none="{s("pc_l_none")}" data-l-near="{s("pc_l_near")}" data-l-pick="{s("pc_l_pick")}" data-l-in="{s("pc_l_in")}">
<div class="sg-find pc-find"><label class="sr" for="pc-q">{s("pc_find")}</label>{icon("search")}<input id="pc-q" type="search" data-pc-filter autocomplete="off" spellcheck="false" placeholder="{s("pc_ph")}"></div>
<div class="pc-browse" data-pc-browse hidden><p class="sg-h">{s("pc_browse")}</p><div class="pc-chips" data-pc-provs>{"".join(provs)}</div><div class="pc-chips sub" data-pc-dists hidden>{"".join(dists)}</div></div>
<p class="pc-line" data-pc-line role="status" hidden></p>
<div class="pc-grid" data-pc-out hidden></div>
<div class="pc-store" data-pc-store>{"".join(store)}</div><script>(function(r){{r.querySelector('[data-pc-store]').hidden=true;r.querySelector('[data-pc-browse]').hidden=false}})(document.currentScript.parentNode)</script>
{how}
<p class="pd-src"><b>{s("c_source")}:</b> <span>{src}</span>{dept}</p>
<p class="sg-note">{icon("info")}<span>{s("pc_town_note").format(n=self.num(len(towns)))}</span></p>
{note_en}
<p class="cta"><a class="btn line" data-nav="contact" href="{self.link("contact", cur="postal")}">{icon("chat")}{s("pc_tell")}</a></p>
{self.more("postal")}</div>'''
        self.index.append(["postal", s("pc_title"), s("pc_idx"), "", "postal code postal codes post code postcode zip code zip pin code post office hulak code हुलाक कोड पोस्टल कोड जिप कोड पोस्ट कोड हुलाक कार्यालय"])
        return self.view("postal", head + body)

    def impact_view(self):
        s = self.s
        head = self.page_head("impact", s("imp_title"), s("imp_other"), s("imp_blurb"), with_filter=False)
        inotes = ""
        if self.impact.get("notes"):
            inotes = '<ul class="i-notes">' + "".join(
                f'<li>{icon("check")}<span>{e(self.pick(n["text"]))} <a href="{e(n["url"])}" rel="noopener" target="_blank">{e(self.pick(n["link"]))}</a></span></li>'
                for n in self.impact["notes"]) + "</ul>"
        body = f'''<div class="wrap pb">
<section class="impact" id="impact"><h2 class="sec-h">{icon("star")}{s("im_h2")}</h2><p class="sec-lead">{s("im_lead")}</p>
<ul class="i-stats">{self.impact_stats()}</ul>{inotes}</section>
<h2 class="sec-h">{icon("federal")}{s("imp_cat_h")}</h2><div class="levels">{self.level_tiles("impact")}</div>
<p class="cta"><a class="btn line" href="{self.link("get-involved", "next", "impact")}">{icon("clock")}{s("imp_next")}</a></p>
{self.more("impact")}</div>'''
        return self.view("impact", head + body)

    def contact_view(self):
        s = self.s
        head = self.page_head("contact", s("ct_title"), s("ct_other"), s("ct_blurb"), with_filter=False)
        it, lines = SUGGEST["websites"]
        links = [("federal", "ct1", issue(it, lines)),
                 ("plus", "ct2", issue("Suggest an entry", ["What is it (website, organisation, initiative, policy, budget line, open source project):", "Name:", "Official page:"])),
                 ("chat", "ct3", issue("Feedback on the site", ["What were you trying to do:", "What happened:", "Phone or computer, and browser:"]))]
        ways = PL.way(self, icon) + "".join(f'<li><a class="way" href="{e(u)}" rel="noopener" target="_blank"><span class="ico">{icon(ic)}</span><span><b>{s(k + "_b")}</b>'
                       f'<span class="d">{s(k + "_p")}</span><span class="go">{s("ct_go")} {icon("arrow")}</span></span></a></li>' for ic, k, u in links)
        ways += (f'<li><a class="way" href="https://github.com/nirajbhusal" rel="noopener" target="_blank"><span class="ico">{icon("user")}</span><span><b>{s("ct4_b")}</b>'
                 f'<span class="d">{s("ct4_p")}</span><span class="go">{s("ct4_go")} {icon("arrow")}</span></span></a></li>')
        hello = next((o for o in self.d["offices"] if o["id"] == "hello-sarkar"), None)
        hbtn = f'<a class="btn line" href="{self.office_href(hello)}" data-card data-id="hello-sarkar">{icon("card")}{s("ct_gov_hello")}</a>' if hello else ""
        body = f'''<div class="wrap pb">
<div class="feature-you"><div><h3>{s("ct_gov_b")}</h3><p>{s("ct_gov_p")}</p></div>
<p class="fy-btns"><a class="btn primary" data-nav="websites" href="{self.link("websites", cur="contact")}">{icon("search")}{s("ct_gov_find")}</a>{hbtn}</p></div>
<h2 class="sec-h">{icon("chat")}{s("ct_h")}</h2>
<ul class="ways">{ways}</ul>
<p class="how-note">{PL.note(self)}</p>
{self.more("contact")}</div>'''
        return self.view("contact", head + body)

    def how_search_view(self):
        """How search works: what is searched, in what order, a few searches to try, and what to do when something is missing."""
        from urllib.parse import quote
        s, pid = self.s, "how-search-works"
        head = self.page_head(pid, s("hs_title"), s("hs_other"), s("hs_blurb"), with_filter=False)
        stats = "".join(f'<li><a href="{self.link(c, cur=pid)}" data-nav="{c}"><b>{self.num(self.counts[c])}</b><span>{s("hs_" + c)}</span>{icon("arrow", "i hs-go")}</a></li>'
                        for c in GLANCE if self.counts[c])
        n = self.num(len(all_needs()))
        cards = "".join(f'<li><b>{s(f"hs{i}_b")}</b><span>{s(f"hs{i}_p").replace("{n}", n)}</span></li>' for i in (1, 2, 3))
        home = self.link("home", cur=pid)
        tries = ["kisan bargikaran", "pay electricity bill", "नाता प्रमाणित", "nagarikta palpa", "swasthya bima"]
        chips = "".join(f'<a class="btn line sm" href="{home}?q={quote(t)}">{icon("search")}{t}</a>' if MULTI else "" for t in tries)
        tried = f'<h2 class="sec-h">{icon("search")}{s("hs_try_h")}</h2><p class="svc-links" style="margin-top:.7rem">{chips}</p>' if MULTI else ""
        body = f'''<div class="wrap pb">
<h2 class="sec-h">{icon("list")}{s("hs_order_h")}</h2><ul class="hw">{cards}</ul>
{tried}
<h2 class="sec-h">{icon("grid")}{s("hs_what_h")}</h2><p class="sec-lead wide">{s("hs_what_p")}</p><ul class="h-stats flat">{stats}</ul>
<h2 class="sec-h">{icon("info")}{s("hs_not_h")}</h2><p class="sec-lead wide">{s("hs_not_p")}</p>
<p class="cta"><a class="btn primary" data-nav="contact" href="{self.link("contact", cur=pid)}">{icon("chat")}{s("suggest")}</a>
<a class="btn line" href="https://github.com/govtechnepal/govtechnepal.github.io/tree/main/src/home/data" rel="noopener" target="_blank">{icon("code")}{s("hs_code")}</a></p>
<p class="svc-safe" style="margin-top:1rem">{icon("check")}<span>{s("hs_priv") if not (LIVE and MULTI and COUNT.get("worker")) else s("hs_priv2") + ' <a href="' + self.link("about", "counts", pid) + '">' + s("pv_h") + "</a>"}</span></p></div>'''
        return self.view(pid, head + body)

    def section_cards(self, cur):
        s, num = self.s, self.num
        cards = []
        for p in PAGE_IDS:
            if p in ("home", "directory", "how-search-works"):
                continue
            _, ic, tone, label, short = MEN[p]
            title = s(PLAIN[p][0]) if p in PLAIN else s("gi_title") if p == "get-involved" else COL[p][1][self.L]
            blurb = s(PLAIN[p][2]) if p in PLAIN else s("hc_p") if p == "get-involved" else COL[p][4][self.L]
            n = self.counts.get(p)
            cnt = f'<span class="x-n">{num(n)}</span>' if n is not None else ""
            cards.append(f'<a class="xc" href="{self.link(p, cur=cur)}"><span class="x-art">{ART[p]}</span><span class="x-top"><span class="ico {tone}">{icon(ic)}</span>{cnt}</span>'
                         f'<b>{e(title)}</b><span class="x-p">{e(blurb)}</span><span class="x-go">{s("open")} {icon("arrow")}</span></a>')
        return "".join(cards)

    def directory_view(self):
        """The section boxes alone: the page the home page hands over to."""
        label = MEN["directory"][3]
        head = self.page_head("directory", label[self.L], label[1 - self.L], self.s("dir_blurb"), with_filter=False)
        return self.view("directory", f'{head}<div class="wrap pb"><div class="xg">{self.section_cards("directory")}</div></div>')

    def home_data(self):
        """Public figures on the home page: the dashboard tiles of the Data page in a lighter grid."""
        s = self.s
        return (f'<div class="hd"><div class="hd-h"><h2 class="sv-h">{s("dt_title")}</h2><a data-nav="data" href="{self.link("data", cur="home")}">{s("hd_all")}{icon("arrow")}</a></div>'
                f'{self.bento("home")}</div>')

    def home_view(self):
        s, num = self.s, self.num
        tries = "".join(f'<button type="button">{e(x)}</button>' for x in self.entries["try"][self.lang])
        hero_stats = "".join(f'<li><a href="{self.link(c, cur="home")}"><b><i>{num(self.counts[c])}</i></b><span>{s("hs_" + c)}</span>{icon("arrow", "i hs-go")}</a></li>'
                             for c in GLANCE if self.counts[c])
        more = "".join(f'<a data-nav="{p}" href="{self.link(p, cur="home")}">{icon(MEN[p][1])}{e(MEN[p][3][self.L])}</a>' for p in ("systems", "data", "about", "impact", "get-involved", "contact") if p in PAGE_IDS)
        more = more.replace(f'<a data-nav="data"', f'<a href="{self.link("websites", "cat-tech", "home")}">{icon("org")}{s("w_tech")}</a><a data-nav="data"', 1)
        return self.view("home", f'''<section class="hero"><div class="wrap hero-in">
  <div class="hero-text">
    <h1 data-typed>{s("h1")}</h1>
    <p class="tagline">{s("tagline")}</p>
    <form class="search" role="search" id="search-form" action="{self.link("websites", cur="home") if MULTI else "#websites"}">
      <label class="ask" for="q">{s("ask")}</label>
      <div class="s-box">{icon("search", "i s-ico")}
        <input id="q" name="q" type="search" autocomplete="off" spellcheck="false" placeholder="{s("search_ph")}" aria-controls="s-pop" aria-expanded="false">
        <button type="submit" class="s-go">{s("search_btn")}</button>
      </div>
      <div class="s-pop" id="s-pop" hidden></div>
    </form>
    <p class="try"><span>{s("try")}</span>{tries}</p>
  </div>
  {self.hero_map()}
</div></section>
{HL.home_box(self, icon, asset_v) if MULTI else ""}
{NT.home_box(self, icon, asset_v) if MULTI else ""}
<section class="sec s-stats"><div class="wrap"><h2 class="sv-h hs-h">{s("hs_h")}</h2><ul class="h-stats">{hero_stats}</ul>{self.home_data()}</div></section>
{self.forms_box()}
{self.svc_row()}
{SY.home_box(self, icon, asset_v) if MULTI else ""}
<section class="sec s-stats"><div class="wrap"><p class="home-go"><a class="btn line" data-nav="directory" href="{self.link("directory", cur="home")}">{icon("grid")}{s("explore_h")}{icon("arrow")}</a></p>
  <nav class="home-links" aria-label="{s("home_links")}">{more}</nav>
</div></section>
<section class="sec s-faq"><div class="wrap">{self.faq_html("home")}</div></section>''')

    # ---------------------------------------------------------------- shell
    def js_strings(self, cur, up=""):
        """Words and addresses the script needs. `up` leads from the page back to the pages' folder (the page of an office sits one level down)."""
        s = self.s
        lk = lambda p: up + self.link(p, cur=cur) if MULTI else self.link(p, cur=cur)
        keys = [k for k in STR if k.startswith(("c_", "tk_t", "sh_", "dlg_", "pl_", "f_", "s_"))]
        v = ("?v=" + asset_v("offices.js")) if LIVE else ""
        va = ("?v=" + asset_v("ask.js")) if LIVE else ""
        vp = ("?v=" + asset_v("postal.js")) if LIVE else ""
        js = {"ne": self.lang == "ne", "multi": MULTI, "result1": s("js_result1"), "resultN": s("js_resultN"),
              "shown1": s("js_shown1"), "shownN": s("js_shownN"), "seeAll": s("js_seeall"), "map1": s("js_map1"), "mapN": s("js_mapN"),
              "pages": {p: {"t": (s(PLAIN[p][0]) if p in PLAIN else s("gi_title") if p == "get-involved" else (COL[p][1][self.L] if p in COL else MEN[p][3][self.L])), "u": lk(p),
                            "i": MEN[p][1], "tone": MEN[p][2]} for p in PAGE_IDS},
              "titles": {p: self.title(p) for p in PAGE_IDS},
              "c": {k: s(k) for k in keys}, "st": {k: s("st_" + k) for k in ST_ICON}, "std": {**{k: s("st_" + k + "_d") for k in ST_ICON}, **{k: OF.part_text(k, self.lang == "ne") for k in sorted({OF.part(o) for o in self.d["offices"]} - {""})}},
              "levels": {k: LEVELS[k][self.L] for k in LEVELS}, "noneH": s("none_h"), "noneP": s("none_p"), "suggest": s("suggest"),
              "data": up + self.base + "offices.js" + v, "ask": up + self.base + "ask.js" + va, "postal": up + self.base + "postal.js" + vp, "askIcon": up + self.base + "assets/favicon.svg", "askTry": [[g, q[self.L]] for g, q in ask_kb.START],
              "share": CANON + ("" if self.lang == "en" else "ne/"),
              "o": (up + "o/") if MULTI else CANON + ("" if self.lang == "en" else "ne/") + "o/", "dir": "https://govtechnepal.com/websites.html", "issues": ISSUES,
              "read": s("read"), "mon": MON_EN if self.lang == "en" else MON_NE, "nosite": s("w_nosite"), "all": s("d_all")}
        return js

    def og_img(self, name):
        """Address of a share picture. The stamp changes when the picture does, so apps that keep a picture by its address fetch the new one."""
        import hashlib
        f = f"{name}-{self.lang}.png"
        for base in (ROOT / "assets" / "og", ROOT.parent / "assets" / "og"):
            if (base / f).exists():
                return f"{CANON}assets/og/{f}?v=" + hashlib.sha1((base / f).read_bytes()).hexdigest()[:8]
        return f"{CANON}assets/og/{f}"

    def lang_js(self, ne_url):
        """Live English pages only: Nepali is the default view. A reader who has not picked English (the switch's ?lang=en,
        kept in the browser) is taken to the Nepali page; link-preview readers and search robots are left alone."""
        if not (LIVE and MULTI) or self.lang != "en":
            return ""
        return ("<script>(function(){try{var k='gtn-lang',m=/[?&]lang=(en|ne)(?:&|$)/.exec(location.search),v=m?m[1]:localStorage.getItem(k);"
                "if(m)localStorage.setItem(k,v);"
                "if(v!=='en'&&!/bot|crawl|spider|slurp|preview|facebookexternalhit|whatsapp|telegram|embedly|pinterest|vkshare|validator/i.test(navigator.userAgent))"
                "{window.gtnGo=1;location.replace(" + json.dumps(ne_url) + "+location.search+location.hash)}}catch(e){}})();</script>\n")

    def social(self, title, desc, url, url_en, url_ne, image, kind="website"):
        """Tags a link preview and a search engine read."""
        loc, alt = ("en_US", "ne_NP") if self.lang == "en" else ("ne_NP", "en_US")
        return (f'<link rel="canonical" href="{url}"><link rel="alternate" hreflang="en" href="{url_en}"><link rel="alternate" hreflang="ne" href="{url_ne}"><link rel="alternate" hreflang="x-default" href="{url_ne}">'
                f'<meta name="robots" content="index,follow,max-image-preview:large">'
                f'<meta property="og:site_name" content="GovTech Nepal"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">'
                f'<meta property="og:type" content="{kind}"><meta property="og:url" content="{url}"><meta property="og:locale" content="{loc}"><meta property="og:locale:alternate" content="{alt}">'
                f'<meta property="og:image" content="{image}"><meta property="og:image:secure_url" content="{image}"><meta property="og:image:type" content="image/png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(title)}">'
                f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{image}"><meta name="twitter:image:alt" content="{e(title)}"><link rel="image_src" href="{image}">')

    def shell(self, cur, views, with_index):
        s = self.s
        nav, cta, tabbar = self.nav(cur)
        read_on = self.meta["read_on"]
        desc = self.pdesc(cur) if MULTI else s("desc")
        tail = "" if cur == "home" else cur + ".html"
        meta = ('<meta name="claude:search" content="Design preview of the GovTech Nepal site as a directory of Nepal\'s government technology, in English and Nepali. '
                'A home page with a typed greeting, one search box that answers under it and a district map leads to pages for government offices by category, tech organisations, '
                'initiatives, policies and laws, projects the government highlighted, the technology lines of the 2083/84 budget, open source projects, about, impact, contact and ways to get involved. '
                'Every office opens as a pop-up card in one format that can be copied and shared. Light civic design in blue and crimson, with a dark option.">')
        if not LIVE:
            meta += '<meta name="robots" content="noindex">'
        if LIVE:
            url = CANON + ("" if self.lang == "en" else "ne/") + tail
            ld = {"@context": "https://schema.org", "@graph": [
                {"@type": "Organization", "@id": CANON + "#org", "name": "GovTech Nepal", "alternateName": "गभटेक नेपाल", "url": CANON, "logo": CANON + "assets/icon-512.png", "sameAs": [REPO]},
                {"@type": "WebSite", "@id": CANON + "#site", "url": CANON, "name": "GovTech Nepal", "inLanguage": ["en", "ne"], "publisher": {"@id": CANON + "#org"},
                 "potentialAction": {"@type": "SearchAction", "target": {"@type": "EntryPoint", "urlTemplate": CANON + ("" if self.lang == "en" else "ne/") + "?q={search_term_string}"},
                                     "query-input": "required name=search_term_string"}},
                {"@type": {"about": "AboutPage", "contact": "ContactPage", "home": "WebPage"}.get(cur, "CollectionPage"), "@id": url, "url": url, "name": self.title(cur), "description": desc,
                 "inLanguage": self.lang, "isPartOf": {"@id": CANON + "#site"}, "dateModified": read_on}]}
            if cur == "home":
                ld["@graph"].append({"@type": "FAQPage", "@id": url + "#faq", "inLanguage": self.lang, "mainEntity": [
                    {"@type": "Question", "name": x["q"], "acceptedAnswer": {"@type": "Answer", "text": x["a"]}} for x in self.faq_items() if x["home"]]})
            if cur != "home":
                ld["@graph"].append({"@type": "BreadcrumbList", "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": s("nav_home"), "item": CANON + ("" if self.lang == "en" else "ne/")},
                    {"@type": "ListItem", "position": 2, "name": self.title(cur).split(" · ")[0], "item": url}]})
            meta = (self.social(self.title(cur), desc, url, CANON + tail, CANON + "ne/" + tail, self.og_img(cur))
                    + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>"
                    + f'<link rel="manifest" href="{self.base}site.webmanifest"><meta name="mobile-web-app-capable" content="yes">'
                    f'<meta name="apple-mobile-web-app-title" content="GovTech Nepal">')
        js = self.js_strings(cur)
        if LIVE and MULTI:
            js["sw"] = self.base + "sw.js"  # offline copy, see write_pwa()
        index = ""
        if with_index:
            index = '<script type="application/json" id="gtn-index">' + json.dumps(self.index, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>"
        rep = {
            "LANG": self.lang, "BASE": self.base, "SITE": self.site, "OTHER_URL": e(self.lang_link(cur) + (("?lang=" + self.other) if LIVE and MULTI else "")), "OTHER_LANG": self.other, "LANGJS": self.lang_js(self.lang_link(cur)),
            "TITLE": e(self.title(cur)), "DESC": e(desc), "META": meta, "MODE": "multi" if MULTI else "single", "PAGE": cur,
            "VIEWPORT": APP.VIEWPORT, "APPHEAD": APP.head(LIVE and cur == "home" and self.lang == "ne", cur == "home"), "INTRO": APP.intro() + "\n" if cur == "home" else "", "ICONS": sprite(), "HOME": self.link("home", cur=cur), "HOME_ICON": icon("home"), "HOME_CUR": ' aria-current="page"' if cur == "home" else "", "NAV": nav, "CTA": cta, "TABBAR": tabbar, "VIEWS": "\n".join(views),
            "INVOLVED": self.link("get-involved", cur=cur),
            "PREVIEW_BAR": "" if LIVE else f'<p class="preview">{e(s("preview").format(date=self.date(read_on)))}</p>',
            "FOOT": self.footer(), "INDEX": index,
            "JS_STRINGS": json.dumps(js, ensure_ascii=False).replace("</", "<\\/"),
        }
        tpl = (HERE / "template.html").read_text(encoding="utf-8")
        for k in STR:
            tpl = tpl.replace("{{s." + k + "}}", STR[k][self.L])
        for k, v in rep.items():
            tpl = tpl.replace("{{" + k + "}}", v)
        assert "{{s." not in tpl, "unfilled token: " + tpl[tpl.index("{{s."):tpl.index("{{s.") + 40]
        if LIVE:
            for name in ("home.css", "home.js", "app.css", "app.js"):
                assert tpl.count(self.base + name + '"') == 1, name
                tpl = tpl.replace(self.base + name + '"', f'{self.base}{name}?v={asset_v(name)}"')
        if LIVE and MULTI and COUNT.get("worker"):
            tpl = tpl.replace("</body>", f'<script src="{self.base}count.js{APP.COUNT}" defer></script>\n</body>', 1)
        if cur in ("systems", "home"):
            tpl = tpl.replace("</head>", f'<link rel="stylesheet" href="{self.base}systems.css?v={asset_v("systems.css")}">\n</head>', 1)
        if cur == "policies":
            tpl = tpl.replace("</head>", f'<link rel="stylesheet" href="{self.base}policies.css?v={asset_v("policies.css")}">\n</head>', 1)
        if cur in ("holidays", "home"):
            tpl = tpl.replace("</head>", f'<link rel="stylesheet" href="{self.base}holidays.css?v={asset_v("holidays.css")}">\n</head>', 1)
        if cur in ("notices", "home"):
            tpl = tpl.replace("</head>", f'<link rel="stylesheet" href="{self.base}notices.css?v={asset_v("notices.css")}">\n</head>', 1)
        if cur == "websites":
            tpl = tpl.replace("</head>", f'<link rel="stylesheet" href="{self.base}places.css?v={asset_v("places.css")}">\n</head>', 1)
        if cur == "forms":  # after home.css, which it builds on
            tpl = tpl.replace("</head>", f'<link rel="stylesheet" href="{self.base}forms.css?v={asset_v("forms.css")}">\n</head>', 1)
        return tpl

    def build(self):
        views = {}
        for cid in COL:
            views[cid] = self.collection_view(cid)
        views["get-involved"] = self.involved_view()
        views["about"], views["impact"], views["contact"] = self.about_view(), self.impact_view(), self.contact_view()
        views["brand"] = self.brand_view()
        views["how-search-works"] = self.how_search_view()
        views["services"] = self.services_view()
        views["data"] = self.data_view()
        views["postal"] = self.postal_view()
        if MULTI:
            views["forms"] = self.forms_view()
            views["systems"] = SY.view(self, icon, asset_v)
            views["policies"] = self.policies_view()
            views["holidays"] = HL.view(self, icon, asset_v, dslug, PROVINCES, PROVINCE_NE)
            views["notices"] = NT.view(self, icon, asset_v)
        views["directory"] = self.directory_view()
        views["home"] = self.home_view()  # last: it carries the search index of everything above
        outdir = OUT if self.lang == "en" else OUT / "ne"
        outdir.mkdir(parents=True, exist_ok=True)
        sizes = {}
        if MULTI:
            for pid in PAGE_IDS:
                doc = self.shell(pid, [views[pid]], with_index=(pid == "home"))
                name = "index.html" if pid == "home" else pid + ".html"
                (outdir / name).write_text(doc, encoding="utf-8")
                sizes[name] = len(doc.encode())
        else:
            doc = self.shell("home", [views[p] for p in PAGE_IDS], with_index=True)
            (outdir / "index.html").write_text(doc, encoding="utf-8")
            sizes["index.html"] = len(doc.encode())
        if MULTI:
            sizes["office pages"] = self.office_pages(outdir)
            sizes["system pages"] = SY.pages(self, outdir, icon, asset_v, CANON, LIVE)
            sizes["policy pages"] = PM.pages(self, outdir, icon, asset_v, CANON, LIVE, STAGES, TAGS, APP, ART)
            sizes["holiday calendar files"] = HL.files(self, outdir)
        return self.counts, sizes

    def office_pages(self, outdir):
        """One small page per office: the same card as plain HTML, its own title, description and preview tags, so a shared card lands on the office."""
        s = self.s
        od = outdir / "o"
        od.mkdir(exist_ok=True)
        keep = {"t.js"}
        up = "../"                # from o/ to the pages of this language
        ab = "../" + self.base     # from o/ to the site root, where styles, script and pictures are
        css, hjs = (("?v=" + asset_v("home.css")), ("?v=" + asset_v("home.js"))) if LIVE else ("", "")
        av = lambda f: ("?v=" + asset_v(f)) if LIVE else ""
        tjs = "window.GTN=" + json.dumps(self.js_strings("office", up), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";document.body.insertAdjacentHTML('afterbegin'," + json.dumps(sprite()) + ");\n"
        (od / "t.js").write_text(tjs, encoding="utf-8")
        import hashlib
        tv = "?v=" + hashlib.sha1(tjs.encode()).hexdigest()[:8]
        none = f'<span class="oc-none">{s("c_none")}</span>'
        ic = lambda n, cls="i": f'<svg class="{cls}" aria-hidden="true" focusable="false"><use href="#i-{n}"/></svg>'
        total = 0
        sample = ("president", "hello-sarkar", "kathmandu", "lg-sirijanghamun") if "--sample-offices" in sys.argv else None
        for o in self.d["offices"]:
            if sample and o["id"] not in sample:
                continue
            x = self.comp[o["id"]]
            first, second, fl = self.names(o)
            place = self.place(o)
            when = self.date(o.get("read_on") or self.meta["read_on"])
            tt = e(s("tk_t" + (x.get("kt") or "p") if x.get("k") == 2 else "tk_t").format(date=when))
            tk = f' <span class="tk" role="img" aria-label="{tt}" title="{tt}">{ic("tick")}</span>' if x.get("k") else ""
            rows = OF.static_fields(x, s, place, when, OF.part_text(x["pl"], self.lang == "ne") if x.get("pl") else s("st_" + o["status"] + "_d"), self.lang)
            dl = "".join(f"<div><dt>{e(k)}</dt><dd>{v or none}</dd></div>" for k, v in rows)
            bits = []
            if x.get("ph"):
                bits.append(f'{s("c_phone").lower() if self.lang == "en" else s("c_phone")} {x["ph"][0][1]}')
            if x.get("em"):
                bits.append(f'{s("c_email").lower() if self.lang == "en" else s("c_email")} {x["em"][0][1]}')
            if x.get("w") and not x.get("wn"):
                bits.append(f'{s("c_web").lower() if self.lang == "en" else s("c_web")} {OF.host(x["w"])}')
            dx = self.dist_of(o)
            where = self.pname(o["province"]) if (dx and self.dname(dx) in first and o.get("province") in PROVINCE_NE) else place  # the name of a local level already ends with its district
            desc = (s("op_desc") if bits else s("op_desc0")).format(name=first, place=(", " + where) if where else "", bits=", ".join(bits), date=when)
            title = f'{first}: {s("op_title")} · {s("title_site")}'
            name = f'{o["id"]}.html'
            url_en, url_ne = f"{CANON}o/{name}", f"{CANON}ne/o/{name}"
            url = url_en if self.lang == "en" else url_ne
            ld = OF.ld_office(x, first, second, self.dname(dx) if dx else "", self.pname(o["province"]) if o.get("province") in PROVINCE_NE else "", url)
            data = json.dumps({"o": x, "gl": self.glabel(o), "pl": place}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
            kind = " · ".join(v for v in (LEVELS[o["cat"]][self.L], self.glabel(o) if o["cat"] in ("local", "district", "province", "office") else "") if v)
            more = f'<a class="btn line" href="{up}websites.html#cat-{o["cat"]}">{ic(o["cat"])}{s("op_all")}</a>'
            if dx and o["cat"] in ("district", "local"):
                more += f'<a class="btn line" href="{up}websites.html?d={dslug(dx["name"])}">{ic("district")}{e(s("op_dist").format(d=self.dname(dx)))}</a>'
            more += f'<a class="btn line" href="{up}">{ic("search")}{s("op_search")}</a>'
            doc = f'''<!DOCTYPE html>
<html lang="{self.lang}">
<head>
<meta charset="utf-8">
{APP.VIEWPORT}
{self.lang_js("../ne/o/" + name)}<title>{e(title)}</title>
{self.social(title, desc, url, url_en, url_ne, self.og_img("cat-" + o["cat"]), "article") if LIVE else '<meta name="robots" content="noindex">'}
<meta name="description" content="{e(desc)}">
{APP.head()}
<link rel="icon" href="{ab}assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{ab}assets/apple-touch-icon.png">
<link rel="stylesheet" href="{ab}home.css{css}">
{APP.css(ab, av)}
<script type="application/ld+json">{ld}</script>
</head>
<body data-mode="multi" data-page="office">
<a class="skip" href="#main">{s("skip")}</a>
<header class="top"><div class="wrap bar">
  <a class="brand" href="{up}" aria-label="GovTech Nepal"><img class="logo l-light" src="{ab}assets/logo-wide-colour.svg" width="156" height="36" alt="GovTech Nepal"><img class="logo l-dark" src="{ab}assets/logo-wide-reversed.svg" width="156" height="36" alt="" aria-hidden="true"></a>
  <div class="tools"><a class="home-btn" href="{up}" aria-label="{s("nav_home")}" title="{s("nav_home")}">{ic("home")}<span>{s("nav_home")}</span></a>
  <a class="lang" href="{"../ne/o/" + name if self.lang == "en" else "../../o/" + name}{("?lang=" + self.other) if LIVE and MULTI else ""}" lang="{self.other}">{s("other_lang")}</a></div>
</div></header>
<main id="main"><div class="wrap op">
<p class="crumbs"><a href="{up}">{ic("home")}{s("nav_home")}</a><span aria-hidden="true">/</span><a href="{up}websites.html">{e(MEN["websites"][3][self.L])}</a><span aria-hidden="true">/</span><a href="{up}websites.html#cat-{o["cat"]}">{e(LEVELS[o["cat"]][self.L])}</a></p>
<article class="oc oc-page" data-office-page><script type="application/json" id="oc-data">{data}</script>
<div class="oc-static">{self.office_logo(o, "ico", up) if o["id"] in OF.LOGO else ""}<p class="oc-kind">{e(kind)}</p><h1{(' lang="' + fl + '"') if fl != self.lang else ""}>{e(first)}{tk}</h1>{('<p class="oc-alt">' + e(second) + "</p>") if second else ""}
<dl class="oc-dl">{dl}</dl></div></article>
<p class="op-more">{more}</p>
</div></main>
{self.footer(up, ab)}
<script src="t.js{tv}"></script>
{APP.js(ab, av)}
<script src="{ab}home.js{hjs}" defer></script>
</body>
</html>
'''
            (od / name).write_text(doc, encoding="utf-8")
            keep.add(name)
            total += len(doc.encode())
        if not sample:  # an office whose record was merged into another: its old address forwards to the one that is kept
            for old, new in MOVED.items():
                if new + ".html" in keep and old + ".html" not in keep:
                    to = f"{CANON}{'' if self.lang == 'en' else 'ne/'}o/{new}.html" if LIVE else new + ".html"
                    (od / (old + ".html")).write_text(f'<!DOCTYPE html><html lang="{self.lang}"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
                                                      f'<link rel="canonical" href="{to}"><meta http-equiv="refresh" content="0; url={new}.html"><title>GovTech Nepal</title></head>'
                                                      f'<body><p><a href="{new}.html">{e(s("c_page"))}</a></p></body></html>\n', encoding="utf-8")
                    keep.add(old + ".html")
        if not sample:
            for old, frag in CLOSED.items():
                if old + ".html" not in keep:
                    to = f"{CANON}{'' if self.lang == 'en' else 'ne/'}websites.html"
                    (od / (old + ".html")).write_text(f'<!DOCTYPE html><html lang="{self.lang}"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
                                                      f'<link rel="canonical" href="{to}"><meta http-equiv="refresh" content="0; url=../websites.html#{frag}"><title>GovTech Nepal</title></head>'
                                                      f'<body><p><a href="../websites.html#{frag}">{e(MEN["websites"][3][self.L])}</a></p></body></html>\n', encoding="utf-8")
                    keep.add(old + ".html")
        for f in od.iterdir():  # pages of offices that are no longer in the data
            if f.name not in keep and f.suffix == ".html":
                f.unlink()
        return total


def all_needs():
    """The needs of needs.json with the extra key words and the further needs of needs_more.json."""
    raw = lambda f: json.loads((DATA / f).read_text(encoding="utf-8"))
    base = raw("needs.json")["needs"]
    if not (DATA / "needs_more.json").exists():
        return base
    more = raw("needs_more.json")
    if not MULTI:  # the one-file preview has no page of its own for the holidays
        more["needs"] = [n for n in more["needs"] if n["to"].get("page", "home") in PAGE_IDS]
    ids = [n["id"] for n in base + more["needs"]]
    assert len(ids) == len(set(ids)), "a need is written twice"
    assert set(more["more"]) <= {n["id"] for n in base}, "extra words for a need that does not exist"
    return [{**n, "k": n["k"] + ", " + more["more"][n["id"]]} if n["id"] in more["more"] else n for n in base] + more["needs"]


def opt_need(en, ne, to):
    """For a search that leads to a service: its options as [id, title, key words, weight, line with price and time], or the line alone when it has none."""
    O = en.options.get(to.get("svc"))
    if not O:
        return {}
    if not O.get("opts"):
        return {"ln": [en.opt_line(O), ne.opt_line(O)]}
    return {"n": [O["n"]["en"], O["n"]["ne"]], "op": [[o["id"], [o["t"]["en"], o["t"]["ne"]], o["k"], o["p"], [en.opt_line(o), ne.opt_line(o)]] for o in O["opts"]]}


def build_data(en, ne):
    """offices.js for the pop-up cards, once for both languages. Returns each office as the cards read it."""
    groups, gix, comp = [], {}, []
    # a department or body stands under the ministry that the official source names (data/office-links.json), also where another ministry's website links to it
    links = {x["id"]: x for x in json.loads((DATA / "office-links.json").read_text(encoding="utf-8"))["links"]}
    by = {o["id"]: o for o in en.d["offices"]}
    for o in en.d["offices"]:
        top = o["id"]
        while top in links and links[top]["parent"] in by:
            top = links[top]["parent"]
        if o["cat"] == "office" and top != o["id"] and by[top]["cat"] == "federal" and not o.get("group", "").endswith(" " + by[top]["name_en"]) and not o.get("group", "").startswith("Nepal's missions"):
            new = "Under the " + by[top]["name_en"]
            for s in (en, ne):
                next(y for y in s.d["offices"] if y["id"] == o["id"])["group"] = new
    for o in en.d["offices"]:
        key = (o["cat"] == "office", o.get("group", ""))
        if key not in gix:
            gix[key] = len(groups)
            groups.append([en.glabel(o), ne.glabel(o), o.get("group", "")])
            if o["cat"] == "district":  # the order people need them in, and the name in the address of the list of that kind
                kk = en.district_kinds()
                groups[-1] += [kk.index(o["group"]), dslug(o["group"])]
        x = en.dist_of(o)
        comp.append(OF.compact(o, dslug(x["name"]) if x else "", gix[key]))
    places = {"pv": [[p, en.pname(p), ne.pname(p)] for p in PROVINCES],
              "d": [[dslug(x["name"]), en.dname(x), ne.dname(x), PROVINCES.index(x["prov"])] for x in en.map["districts"]]}
    needs, needsx = [], []  # needsx: kinds of target that older copies of home.js (the browser extension) do not know; they skip that list
    form_ids = {f["id"] for f in json.loads((DATA / "forms" / "forms.json").read_text(encoding="utf-8"))["forms"]} if (DATA / "forms" / "forms.json").exists() else set()
    if (DATA / "needs.json").exists():
        ids = {x["i"] for x in comp}
        svc = {x["id"] for x in en.services}
        for n in all_needs():
            to = n["to"]
            assert "o" not in to or to["o"] in ids, ("need points to an office that is not in the directory", n["id"])
            assert "svc" not in to or to["svc"] in svc, ("need points to a missing service card", n["id"])
            assert "direct" not in to or to["direct"] in {c["id"] for c in en.direct_data()["cards"]}, ("need points to a missing direct card", n["id"])
            assert "data" not in to or to["data"] in {""} | {x["id"] for x in en.stats["sets"]}, ("need points to a missing data set", n["id"])
            assert "form" not in to or to["form"] in form_ids, ("need points to a missing form", n["id"])
            assert "page" not in to or to["page"] in PAGE_IDS, ("need points to a missing page", n["id"])
            assert "u" not in to or (to["u"].startswith("https://") and n.get("src")), ("an official page outside the directory needs the page it was read on", n["id"])
            assert set(to) <= {"o", "svc", "direct", "data", "dao", "find", "local", "postal", "form", "page", "u", "site", "ask"}, ("need has a target the page script does not know", n["id"], to)
            assert "\u2014" not in n["t"][0] + n["t"][1], n["id"]
            (needsx if set(to) & {"form", "page", "u", "ask"} else needs).append({"id": n["id"], "t": n["t"], "k": n["k"], "to": to, "al": [a for a in n.get("also", []) if a in ids], **({"sub": n["sub"]} if n.get("sub") else {}), **opt_need(en, ne, to)})
    under = TR.for_cards(DATA, comp, places)
    en.under = ne.under = under
    size = OF.write_data(OUT, comp, places, groups, en.meta["read_on"] + "-" + str(len(comp)), needs, needsx, under)
    en.comp = ne.comp = en.under_x = ne.under_x = {x["i"]: x for x in comp}
    fed = {x["i"]: x["n"][0] for x in comp if x["c"] == "federal" and x["i"] in under["u"]}
    en.under_top = ne.under_top = {g[2]: i for i, n in fed.items() for g in groups if g[2] in ("Under the " + n, "Linked by the " + n)}
    return size


def build_ask(en, ne):
    """ask.js for the helper, once for both languages: the common questions and the service cards, as the pages show them."""
    fe, fn = en.faq_items(), ne.faq_items()
    assert len(fe) == len(fn)
    svc = {x["id"]: x for x in en.services}
    faq = []
    for a, b in zip(fe, fn):
        go = next((l[1] for l in a["links"] if l[0] == "svc"), "")
        kw = ((svc[go]["kw"] if go in svc else "") + " " + a.get("kw", "")).strip()
        faq.append({"q": [a["q"], b["q"]], "a": [a["a"], b["a"]], "kw": kw, "go": go, "on": a.get("read_on", ""),
                    "src": [[x["label"], y["label"], x["url"]] for x, y in zip(a.get("sources") or [], b.get("sources") or [])]})
    sv = [{"id": x["id"], "t": [x["title"]["en"], x["title"]["ne"]], "s": [x["sum"]["en"], x["sum"]["ne"]], "kw": x["kw"]} for x in en.services]
    raw = lambda name: json.loads((DATA / name).read_text(encoding="utf-8"))
    top = ask_kb.build(raw("services.json")["services"], raw("direct.json")["cards"], raw("stats.json")["sets"], raw("budget.json"), raw("needs.json")["needs"] + [n for n in all_needs() if "u" in n["to"]], raw("faq.json"), len(en.comp), json.loads((DATA / "forms" / "forms.json").read_text(encoding="utf-8"))["forms"], en.options)
    ids = set(en.comp)
    for t in top:
        for o in [t.get("o")] + t.get("al", []) + [a.get("of") for a in t.get("A", {}).values()]:
            assert not o or o in ids, ("the helper points to an office that is not in the directory", t["id"], o)
    known = {t["id"] for t in top}
    for a in ask_kb.AMBIG:
        assert {o.split(":")[0] for o in a["o"]} <= known, a
    assert {x[0].split(":")[0] for x in ask_kb.START} <= known
    # policies, projects, initiatives and bodies: the name, who it is by, what the page says of it and its official page
    lst = [[{"highlighted": "initiatives"}.get(x["c"], x["c"]), x["name"], x.get("name_ne") or x["name"], x.get("by") or "", x.get("by_ne") or x.get("by") or "", x["url"], x.get("summary") or "", x.get("summary_ne") or x.get("summary") or ""] for x in raw("entries.json")["entries"] if x["c"] != "policies"]
    lst += [["policies", x["name"], x.get("name_ne") or x["name"], " \u00b7 ".join(v for v in (STAGES[x["stage"]][0], x.get("by")) if v), " \u00b7 ".join(v for v in (STAGES[x["stage"]][1], x.get("by_ne") or x.get("by")) if v), x["url"]] for x in raw("policies.json")["entries"]]
    # the government's own systems and apps
    lst += [["systems", x["name"], x["name_ne"] or x["name"], x["office"]["en"], x["office"]["ne"] or x["office"]["en"], x["url"] or x["android"] or x["ios"] or (SY.SRC["url"] + "/" + x["sdoc"] if x["sdoc"] else x["src"]), x["what"]["en"], x["what"]["ne"], "|".join([x["name"], x["name_ne"], *SY.ALIAS.get(x["slug"], [])]), x["kw"]] for x in SY.SYS]
    kb = {"faq": faq, "svc": sv, "top": top, "asp": ask_kb.ASPECTS, "noun": ask_kb.NOUN, "amb": ask_kb.AMBIG, "start": ask_kb.START, "ui": ask_kb.UI, "lst": lst}
    js = ("/* GovTech Nepal: what the helper answers from. Written by scripts/build.py, do not edit by hand. */\n"
          "window.GTN_ASK=" + json.dumps(kb, ensure_ascii=False, separators=(",", ":")) + ";\n")
    assert "\u2014" not in json.dumps([top, ask_kb.ASPECTS, ask_kb.AMBIG, ask_kb.START, ask_kb.UI], ensure_ascii=False)
    (OUT / "ask.js").write_text(js, encoding="utf-8")
    return len(js.encode("utf-8"))


def build_postal(en, ne):
    """postal.js for the postal code box on the home page, once for both languages; fetched when the box is first used."""
    rows = []
    for x, a, b in zip(en.postal["rows"], en.postal_words(), ne.postal_words()):
        assert a["key"] == b["key"]
        rows.append([x["pcode"], x["lcode"], x["ward"], [a["title"], b["title"]], [a["sub"], b["sub"]], [a["town"], b["town"]] if a["town"] else 0, x["name"], 1 if x.get("flag") else 0])
    js = ("/* GovTech Nepal: the postal codes as the list prints them; a name worked out by us is in the sixth place. Written by scripts/build.py, do not edit by hand. */\n"
          "window.GTN_POSTAL=" + json.dumps(rows, ensure_ascii=False, separators=(",", ":")) + ";\n")
    (OUT / "postal.js").write_text(js, encoding="utf-8")
    return len(js.encode("utf-8"))


SHOTS = [("home", "गृहपृष्ठ"), ("services", "धेरै सोधिने सेवा"), ("data", "सार्वजनिक तथ्याङ्क")]  # shown by Chrome on Android before it installs the app


def write_pwa(out):
    """The live site as an installable app: site.webmanifest and sw.js in the site root.

    The service worker keeps the shell (styles, script, fonts, logos) and both home pages from the first visit,
    then quietly adds the other directory pages of the language being read. Pages are fetched fresh when online."""
    import hashlib
    hub = [p + ".html" for p in PAGE_IDS if p != "home"]
    css = (out / "home.css").read_text(encoding="utf-8")
    fonts = sorted(set(re.findall(r"url\((assets/fonts/[^)]+?\.woff2)\)", css)))
    core = ["./", "ne/", "home.css?v=" + asset_v("home.css"), "home.js?v=" + asset_v("home.js"), "app.css?v=" + asset_v("app.css"), "app.js?v=" + asset_v("app.js"), "offices.js?v=" + asset_v("offices.js"), "forms.css?v=" + asset_v("forms.css"), "forms.js?v=" + asset_v("forms.js"), "systems.css?v=" + asset_v("systems.css"), "policies.css?v=" + asset_v("policies.css"), "policies.js?v=" + asset_v("policies.js"), "systems.js?v=" + asset_v("systems.js"), "assets/forms/forms-data.js?v=" + asset_v("assets/forms/forms-data.js"), "site.webmanifest?v=p1", "assets/favicon.svg?v=p1", "assets/logo-wide-colour.svg?v=p1", "assets/logo-wide-reversed.svg?v=p1", "assets/logo-live-colour.svg?v=p1", "assets/logo-live-reversed.svg?v=p1",
            "assets/icon-192.png?v=p1", "assets/icon-512.png?v=p1"] + fonts + sorted("assets/logos/" + f.name for f in (out / "assets/logos").iterdir())
    core += [f + "?v=" + asset_v(f) for f in ("holidays.css", "holidays.js", "notices.css", "notices.js", "places.css", "places.js")]
    for f in core + hub + ["ne/" + p for p in hub] + ["assets/icon-maskable-192.png", "assets/icon-maskable-512.png"]:
        assert (out / (f.split("?")[0] + "index.html" if f.endswith("/") else f.split("?")[0])).exists() or f.startswith("site.webmanifest"), "missing for the app: " + f
    manifest = {
        "id": "./", "name": "GovTech Nepal", "short_name": "GovTech Nepal",
        "description": "नेपालका सरकारी कार्यालयको फोन, इमेल र वेबसाइट, धेरै सोधिने सेवा, निवेदन फाराम, वडासम्मको नक्सा र सार्वजनिक तथ्याङ्क। सामुदायिक परियोजना, सरकारी साइट होइन।",
        "lang": "ne", "dir": "ltr", "start_url": "ne/?src=app", "scope": "./", "display": "standalone", "background_color": "#FFFFFF", "theme_color": "#FFFFFF",  # the app opens in Nepali; app.py takes a reader who picked English on
        "categories": ["government", "reference", "utilities"],
        "icons": [
            {"src": "assets/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "assets/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "assets/icon-maskable-192.png", "sizes": "192x192", "type": "image/png", "purpose": "maskable"},
            {"src": "assets/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
            {"src": "assets/favicon.svg", "sizes": "any", "type": "image/svg+xml"}],
        "shortcuts": [{"name": n, "url": f"ne/{p}.html", "icons": [{"src": f"assets/start/s-{p}.png?v=p1", "sizes": "192x192", "type": "image/png"}]}
                      for p, n in (("services", "सरकारी सेवा"), ("forms", "निवेदन फाराम"), ("websites", "कार्यालय र नक्सा"))],
        "screenshots": [{"src": f"assets/start/shot-{k}.png?v=p1", "sizes": "1080x2160", "type": "image/png", "form_factor": "narrow", "label": n}
                        for k, n in SHOTS if (out / f"assets/start/shot-{k}.png").exists()],
    }
    if not manifest["screenshots"]:
        del manifest["screenshots"]
    (out / "site.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    h = hashlib.sha1()
    for f in core + hub + ["ne/" + p for p in hub]:
        h.update((out / (f.split("?")[0] + "index.html" if f.endswith("/") else f.split("?")[0])).read_bytes())
    # the service worker's own text is in sw.template.js; it keeps the pages by their clean addresses (no .html)
    pages = {"": [p[:-5] for p in hub], "ne/": ["ne/" + p[:-5] for p in hub]}
    tpl = (HERE / "sw.template.js").read_text(encoding="utf-8")
    h.update(tpl.encode())
    cu = HERE.parent / "clean_urls.py"  # it rewrites every page after this step, so a change there is a new version too
    if cu.exists():
        h.update(cu.read_bytes())
    sw = tpl.replace("{{TAG}}", h.hexdigest()[:10]).replace("{{CORE}}", json.dumps(core)).replace("{{PAGES}}", json.dumps(pages))
    assert "{{" not in sw
    (out / "sw.js").write_text(sw, encoding="utf-8")
    return len(core)


def main():
    if LIVE and MULTI and COUNT.get("worker"):
        count_js()
    en, ne = Site("en", arg("--ne-url", "ne/index.html")), Site("ne", arg("--en-url", "../index.html"))
    print("offices.js", build_data(en, ne), "bytes")
    print("ask.js", build_ask(en, ne), "bytes")
    print("postal.js", build_postal(en, ne), "bytes")
    print("en", en.build())
    print("ne", ne.build())
    if LIVE and MULTI:
        print("app files:", write_pwa(OUT), "in the first download")


if __name__ == "__main__":
    main()
