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
from strings import STR, LEVELS, TAGS, COLS, WAYS, PROVINCES, PROVINCE_NE, GROUPS, GROUP_ORDER, CAT_BLURB, MENU, BIG  # noqa: E402
from art import ART, HERO  # noqa: E402

ROOT = HERE.parent
DATA = HERE / "data" if (HERE / "data").exists() else ROOT / "data"
LIVE = "--live" in sys.argv
MULTI = "--multi" in sys.argv
DIRECTORY_URL = "https://nirajbhusal.github.io/GovTech/directory/"
ISSUES = "https://github.com/nirajbhusal/GovTech/issues/new"
REPO = "https://github.com/nirajbhusal/GovTech"
CANON = "https://govtechnepal.org/"
LOCAL_LEVELS = 753


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


OUT = Path(arg("--out", str(ROOT)))


def asset_v(name):
    """Short tag of a style or script file, so a changed file gets a new address on the live site."""
    import hashlib
    f = OUT / name if (OUT / name).exists() else ROOT / name
    return hashlib.sha1(f.read_bytes()).hexdigest()[:8]


SITE_ARG = arg("--site", "https://govtechnepal.github.io/")
ST_ICON = {"live": "check", "listed": "list", "unconfirmed": "alert"}
_dj = DATA / "directory.json"
DIR_JSON = Path(arg("--directory-json", str(_dj) if _dj.exists() else "/mnt/project-files/designs/nepal-government-directory/data/directory.json"))
e = lambda s: html.escape(str(s or ""), quote=True)
NE_DIG = str.maketrans("0123456789", "०१२३४५६७८९")
MON_EN = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
MON_NE = "जनवरी फेब्रुअरी मार्च अप्रिल मे जुन जुलाई अगस्ट सेप्टेम्बर अक्टोबर नोभेम्बर डिसेम्बर".split()
PAGE_IDS = [m[0] for m in MENU]
ART.setdefault("directory", ART["websites"])
COL = {c[0]: c for c in COLS}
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
    "code": '<path d="M8.5 7.5 4 12l4.5 4.5M15.5 7.5 20 12l-4.5 4.5"/><path d="M13.5 5.5l-3 13"/>',
    "wrench": '<path d="M14.5 6.5a4 4 0 0 0 5 5l-8 8a2.1 2.1 0 0 1-3-3z"/><path d="M14.5 6.5 17 4"/>',
    "phone": '<path d="M6.5 3.5h3l1.5 4-2 1.5a11 11 0 0 0 6 6l1.5-2 4 1.5v3a2 2 0 0 1-2 2A15.5 15.5 0 0 1 4.5 5.5a2 2 0 0 1 2-2z"/>',
    "chev": '<path d="M6 9.5l6 6 6-6"/>',
    "list": '<path d="M9 7h10M9 12h10M9 17h10"/><path d="M5 7v.01M5 12v.01M5 17v.01"/>',
    "alert": '<path d="M12 4 3.5 19h17z"/><path d="M12 10v4.5M12 16.8v.2"/>',
    "user": '<circle cx="12" cy="8.5" r="3.5"/><path d="M5 20a7 7 0 0 1 14 0"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    "doc": '<path d="M7 3h8l4 4v13a1 1 0 0 1-1 1H7a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z"/><path d="M15 3v4h4"/><path d="M12 10.5v6M9.5 14l2.5 2.5 2.5-2.5"/>',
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


class Site:
    """Everything for one language."""

    def __init__(self, lang, other_url):
        self.lang = lang
        self.L = 0 if lang == "en" else 1
        self.other = "ne" if lang == "en" else "en"
        self.other_url = other_url
        self.base = "" if lang == "en" else "../"
        self.site = SITE_ARG if SITE_ARG.startswith("./") else SITE_ARG + ("" if lang == "en" else "ne/")
        self.entries, self.budget, self.impact = load("entries.json"), load("budget.json"), load("impact.json")
        self.d = json.loads(DIR_JSON.read_text(encoding="utf-8"))
        self.meta = self.d["meta"]
        self.by = {}
        for x in self.entries["entries"]:
            self.by.setdefault(x["c"], []).append(x)
        self.counts = {"websites": self.meta["total"], "budget": sum(len(y.get("items", [])) for y in self.budget.get("years", []))}
        for cid in COL:
            self.counts.setdefault(cid, len(self.by.get(cid, [])))
        self.index = []
        self.map = load("map.json")
        self.map_names = {x["name"] for x in self.map["districts"]}
        assert len(self.map_names) == 77
        # numbers the text quotes, all read from the directory data
        c = self.meta["counts"]
        offices = self.d["offices"]
        with_min = {o.get("province") for o in offices if o.get("group") == "Provincial ministry"}
        self.no_min = [p for p in PROVINCES if p not in with_min]
        names = [PROVINCE_NE[p] if lang == "ne" else p for p in self.no_min]
        joined = (", ".join(names[:-1]) + (" र " if lang == "ne" else " and ") + names[-1]) if len(names) > 1 else "".join(names)
        self.f = {"total": self.num(self.meta["total"]), "n": self.num(self.meta["total"]), "live": self.num(sum(v["live"] for v in c.values())),
                  "listed": self.num(sum(v["listed"] for v in c.values())), "unc": self.num(sum(v["unconfirmed"] for v in c.values())),
                  "local": self.num(c["local"]["total"]), "all_local": self.num(LOCAL_LEVELS),
                  "dept": self.num(sum(1 for o in offices if o.get("group") == "Department and service")),
                  "date": self.date(self.meta["read_on"]), "names": joined,
                  "cats": self.num(sum(1 for k in LEVELS if c.get(k, {}).get("total"))), "offices": self.num(c.get("office", {}).get("total", 0)),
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
        return STR[k][self.L]

    def sf(self, k):
        return STR[k][self.L].format(**self.f)

    def num(self, n):
        return str(n) if self.lang == "en" else str(n).translate(NE_DIG)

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
            return "#" + (frag or pid)
        if cur == pid and frag:
            return "#" + frag
        return self.file(pid) + ("#" + frag if frag else "")

    def lang_link(self, cur):
        if not MULTI:
            return self.other_url
        f = self.file(cur)
        f = "" if f == "./" else f
        return ("ne/" + f) if self.lang == "en" else ("../" + f)

    def title(self, pid):
        if pid == "home":
            return self.s("title_live") if LIVE else self.s("title")
        t = self.s("gi_title") if pid == "get-involved" else MEN[pid][3][self.L] if pid == "directory" else COL[pid][1][self.L]
        return f'{t} · {self.s("title_site")}'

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

    def entry_card(self, x, cid):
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
        self.index.append([cid, primary, " · ".join(v for v in (tag_show, by) if v), x.get("url", ""), q])
        url = x.get("url", "")
        host = urlparse(url).netloc.replace("www.", "") if url else ""
        unc = x.get("status") == "unconfirmed"
        logo = f'<span class="org-logo has"><img src="{self.base}assets/logos/{x["logo"]}" width="64" height="64" alt="" loading="lazy"></span>' if x.get("logo") else ""
        pills = (f'<span class="pill">{e(tag_show)}</span>' if tag_show else "") + (f'<span class="st st-unconfirmed">{icon("alert")}{s("st_unconfirmed")}</span>' if unc else "")
        rows = []
        if by:
            key = "i_under" if cid == "organisations" else ("i_status" if x.get("by") in ("Live", "Early build") else "i_by")
            rows.append(f'<div><dt>{s(key)}</dt><dd>{e(by)}</dd></div>')
        for f in facts:
            v = e((f.get("v_ne") or f["v"]) if lang == "ne" else f["v"])
            if f.get("href"):
                ext = "" if f["href"].startswith(("tel:", "mailto:")) else ' rel="noopener" target="_blank"'
                v = f'<a href="{e(f["href"])}"{ext}>{v}</a>'
            rows.append(f'<div><dt>{s("i_" + f["k"])}</dt><dd>{v}</dd></div>')
        if x.get("meta"):
            rows.append(f'<div><dt>{s("i_repo")}</dt><dd>{e(x["meta"])}</dd></div>')
        if x.get("contrib"):
            who = s("nb_name") if x["contrib"] == "Niraj Bhusal" else x["contrib"]
            who = f'<a href="{e(x["contrib_url"])}" rel="noopener" target="_blank">{e(who)}</a>' if x.get("contrib_url") else e(who)
            rows.append(f'<div><dt>{s("i_contrib")}</dt><dd>{who}</dd></div>')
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
        return (f'<article class="card org{" feat" if x.get("featured") else ""}" data-tag="{e(tag_show)}" data-q="{e(q)}">'
                f'<div class="org-head">{logo}<div class="org-t"><div class="org-pills">{pills}</div><h3>{title}</h3>'
                + (f'<p class="ne" lang="{self.other}">{e(second)}</p>' if second else "") + "</div></div>"
                + (f'<p class="sum">{e(summary)}</p>' if summary else "") + dl + cta + chk + "</article>")

    def add_card(self, cid, label):
        t, lines = SUGGEST[cid]
        return (f'<div class="card add"><span class="ico sm">{icon("plus")}</span><p><b>{self.s("add_b")}</b> {self.s("add_p")}</p>'
                f'<a href="{e(issue(t, lines))}" rel="noopener" target="_blank">{e(label)} {icon("arrow")}</a></div>')

    def office_row(self, o, extra=""):
        lang, s = self.lang, self.s
        en, ne = o.get("name_en", ""), o.get("name_ne", "")
        generic = en.startswith(GENERIC_EN)
        if lang == "ne" or (generic and ne):
            first, second, first_lang = (ne or en), ("" if generic else en), "ne"
        else:
            first, second, first_lang = (en or ne), ne, "en"
        if second == first:
            second = ""
        second_lang = "en" if first_lang == "ne" else "ne"
        prov = o.get("province", "")
        w = o.get("website", "")
        host = urlparse(w).netloc.replace("www.", "") if w else ""
        g = GROUPS.get(o.get("group", ""), (o.get("group", ""), ""))
        q = " ".join([en, ne, prov, PROVINCE_NE.get(prov, ""), o.get("district", ""), g[0], g[1], o.get("group", ""), LEVELS[o["cat"]][0], LEVELS[o["cat"]][1], host,
                      str(o.get("keywords") or "")]).lower()
        q = " ".join(q.split())
        st = o["status"]
        self.index.append(["websites", first, " · ".join(v for v in (LEVELS[o["cat"]][self.L], host) if v), w, q])
        site = (f'<a class="o-site" href="{e(w)}" rel="noopener" target="_blank">{e(host)}{icon("ext")}</a>' if w
                else f'<span class="o-site none-yet">{s("w_nosite")}</span>')
        sec = f'<span lang="{second_lang}">{e(second)}</span>' if second else ""
        ex = f'<span class="o-x">{e(extra)}</span>' if extra else ""
        fl = f' lang="{first_lang}"' if first_lang != lang else ""
        # details under the card: what the directory read on the office's own site, and where
        dl = []
        if o.get("address"):
            dl.append((s("d_address"), e(o["address"])))
        ph = [p for p in (o.get("phones") or []) if p.get("number")][:2]
        if ph:
            dl.append((s("d_phone"), "<br>".join(e((p.get("label") + ": " if (p.get("label") and p.get("label").strip(" .:").lower() not in ("tel", "phone", "phone no", "telephone", "फोन", "फोन नं", "सम्पर्क")) else "") + p["number"]) for p in ph)))
        em = [m for m in (o.get("emails") or []) if m.get("email")][:1]
        if em:
            dl.append((s("d_email"), e(em[0]["email"])))
        place = " · ".join(v for v in (o.get("district", ""), (PROVINCE_NE.get(prov, prov) if lang == "ne" else prov)) if v)
        if place:
            dl.append((s("d_place"), e(place)))
        srcs = o.get("sources") or []
        src_host = urlparse(srcs[0]).netloc.replace("www.", "") if srcs else ""
        how = s("st_" + st + "_d")
        src_txt = (f'<a href="{e(srcs[0])}" rel="noopener" target="_blank">{e(src_host)}</a>, ' if src_host else "") + f'{how}, {s("read")} {e(self.date(o.get("read_on") or self.meta["read_on"]))}'
        dl.append((s("source"), src_txt))
        rows = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in dl)
        det = (f'<details class="o-d"><summary>{icon("info")}<span>{s("d_details")}</span>{icon("chev", "i chev")}</summary><dl>{rows}</dl>'
               f'<a class="o-c" href="{DIRECTORY_URL}?q={quote(en if not generic else ne)}" rel="noopener" target="_blank">{s("d_all")} {icon("ext")}</a></details>')
        dist = DIST_ALIAS.get(o.get("district", ""), o.get("district", ""))
        dd = f' data-dist="{dslug(dist)}"' if (o["cat"] in ("district", "local") and dist in self.map_names) else ""
        return (f'<li class="o-row" data-q="{e(q)}"{dd}><div class="o-head"><span class="ico sm">{icon(o["cat"])}</span><div class="o-name"><b{fl}>{e(first)}</b>{sec}{ex}</div></div>'
                f'<div class="o-meta">{site}<span class="st st-{st}">{icon(ST_ICON[st])}{s("st_" + st)}</span></div>{det}</li>')

    def subgroup(self, title, rows, extra=None):
        return (f'<div class="sub" data-sub><h3>{e(title)} <span class="n">{self.num(len(rows))}</span></h3>'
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
        """The live map in the home page's first section: hover names a district, a tap opens its offices."""
        s = self.s
        return (f'<div class="hero-map" data-hmap data-go="{self.link("websites", "map", "home")}">'
                f'<p class="hm-h">{s("map_h")}</p>'
                f'<div class="hm-fig">{self.map_svg(dots=False)}</div>'
                f'<p class="hm-live" aria-live="polite" data-hmap-live>{icon("province")}<span>{s("hm_hint")}</span></p>'
                f'<span class="sel"><select aria-label="{s("map_pick")}" data-hmap-select><option value="">{s("map_pick")}</option>{self.dist_opts()}</select>{icon("chev", "i chev")}</span></div>')

    def map_svg(self, dots=True):
        m = self.map
        dn = self.dist_counts()
        pi = {p: i + 1 for i, p in enumerate(PROVINCES)}
        paths = "".join(
            f'<path class="dt pv{pi[x["prov"]]}" fill="{self.PV_FILL[pi[x["prov"]] - 1]}" stroke="#6F8FD6" stroke-width=".7" d="{x["d"]}" data-d="{dslug(x["name"])}" data-n="{dn.get(dslug(x["name"]), 0)}" data-name="{e(self.dname(x))}" data-prov="{e(self.pname(x["prov"]))}">'
            f'<title>{e(self.dname(x))}, {e(self.pname(x["prov"]))}</title></path>' for x in m["districts"])
        dots = "".join(f'<circle cx="{x["cx"]}" cy="{x["cy"]}" r="3" fill="#DC143C"/>' for x in m["districts"]) if dots else ""
        return (f'<svg class="np" viewBox="0 0 {m["w"]} {m["h"]}" role="img" aria-label="{self.s("map_aria")}">{paths}'
                f'<g class="np-dots" aria-hidden="true">{dots}</g></svg>')

    def map_mini(self):
        m = self.map
        paths = "".join(f'<path class="pv{i + 1}" fill="{self.PV_FILL[i]}" stroke="#fff" stroke-width="2" d="{p["d"]}"/>' for i, p in enumerate(m["provinces"]))
        dots = "".join(f'<circle cx="{x["cx"]}" cy="{x["cy"]}" r="3.4" fill="#DC143C"/>' for x in m["districts"])
        return (f'<svg class="np mini" viewBox="0 0 {m["w"]} {m["h"]}" role="img" aria-label="{self.s("map_aria")}">{paths}'
                f'<g class="np-dots" aria-hidden="true">{dots}</g></svg>')

    def map_legend(self):
        return '<ul class="map-legend">' + "".join(f'<li><i class="sw pv{i + 1}" style="background:{self.PV_FILL[i]}"></i>{e(self.pname(p))}</li>' for i, p in enumerate(PROVINCES)) + "</ul>"

    def map_section(self):
        s = self.s
        opts = self.dist_opts()
        return (f'<section class="map" id="map" data-map data-rest><div class="map-top"><div><h2 class="w-h">{s("map_h")}</h2><p class="map-p">{s("map_p")}</p></div>'
                f'<div class="map-pick"><label for="map-sel">{s("map_pick")}</label><span class="sel"><select id="map-sel" data-map-select><option value="">{s("map_all")}</option>{opts}</select>{icon("chev", "i chev")}</span></div></div>'
                f'<div class="map-fig">{self.map_svg()}</div>{self.map_legend()}'
                f'<p class="map-hint" data-map-hint>{icon("info")}<span>{s("map_hint")}</span></p>'
                f'<div class="map-res" data-map-res hidden><div class="map-res-h"><div><h3 data-map-title></h3><p data-map-sub></p></div>'
                f'<button class="mini" type="button" data-map-clear>{icon("close")}{s("map_clear")}</button></div>'
                f'<ul class="o-list" data-map-list></ul><p class="none-map" data-map-none hidden>{s("map_none")}</p></div>'
                f'<p class="map-note">{s("map_note")}</p></section>')

    def level_tiles(self, cur):
        c = self.meta["counts"]
        return "".join(
            f'<a class="lv" href="{self.link("websites", "cat-" + k, cur)}" data-open="cat-{k}"><span class="ico">{icon(k)}</span>'
            f'<span><b>{LEVELS[k][self.L]}</b><i lang="{self.other}">{LEVELS[k][1 - self.L]}</i></span><span class="n">{self.num(c[k]["total"])}</span></a>'
            for k in LEVELS)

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

        cats = []
        for k in LEVELS:
            rows = [o for o in offices if o["cat"] == k]
            if not rows:
                continue
            subs = []
            if k in ("province", "district", "local"):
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
                        subs.append(self.subgroup(h, heads[h]))
                for g in ([] if k == "office" else GROUP_ORDER[k] + sorted({o.get("group", "") for o in rows} - set(GROUP_ORDER[k]))):
                    rr = [o for o in rows if o.get("group", "") == g]
                    if rr:
                        subs.append(self.subgroup(GROUPS.get(g, (g, g))[L], rr))
            assert sum(x.count('class="o-row"') for x in subs) == len(rows), k
            cats.append(
                f'<details class="cat" id="cat-{k}"{" open" if k == "federal" else ""}><summary><span class="ico">{icon(k)}</span>'
                f'<span class="c-t"><b>{LEVELS[k][L]} <i lang="{self.other}">{LEVELS[k][1 - L]}</i></b><small>{e(CAT_BLURB[k][L])}</small></span>'
                f'<span class="n">{num(len(rows))}</span>{icon("chev", "i chev")}</summary><div class="cat-body">{"".join(subs)}</div></details>')
        legend = "".join(f'<li><span class="st st-{k}">{icon(ST_ICON[k])}{s("st_" + k)}</span><span>{s("st_" + k + "_d")} ({num(sum(v[k] for v in c.values()))})</span></li>'
                         for k in ("live", "listed", "unconfirmed"))
        cta = (f'<p class="cta" data-rest><a class="btn primary" href="{DIRECTORY_URL}" rel="noopener" target="_blank">{icon("phone")}{s("w_open")}</a>'
               f'<a class="btn line" href="{DIRECTORY_URL}?view=phones" rel="noopener" target="_blank">{icon("list")}{s("w_phone_list")}</a>'
               f'<a class="btn line" href="{DIRECTORY_URL}data/directory.json" rel="noopener" target="_blank">{icon("code")}{s("w_data")}</a></p>')
        return (stats + f'<h2 class="w-h" data-rest>{s("w_cat_h")}</h2><div class="levels" data-rest>{self.level_tiles("websites")}</div>{self.map_section()}'
                f'<div class="w-bar"><h2 class="w-h">{self.sf("w_all_h")}</h2>'
                f'<button class="mini" type="button" data-cats-toggle data-open-label="{s("w_openall")}" data-close-label="{s("w_closeall")}" hidden>{s("w_openall")}</button></div>'
                f'<div class="cats">{"".join(cats)}</div><ul class="legend" data-rest>{legend}</ul><p class="w-names" data-rest>{s("w_names")}</p>' + cta +
                f'<p class="none" data-miss hidden>{s("miss_office")}</p>')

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
                            f'<p>{s("source")}: {e(dc["src"])}, {s("read")} {e(self.date(dc["read_on"]))}</p></div></div>')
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
        cnt = f' <span class="count">{self.num(count)}</span>' if count is not None else ""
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
        ids = [p for p in PAGE_IDS if p not in ("home", "directory")]
        i = ids.index(pid)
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

    def nav(self, cur):
        s = self.s
        mi = {"home": "home", "directory": "grid", "websites": "federal", "map": "province", "organisations": "org", "initiatives": "init", "policies": "policy",
              "highlighted": "star", "budget": "budget", "open-source": "code", "get-involved": "users"}
        big = "".join(
            f'<li><a class="ml"{(" data-nav=" + chr(34) + p + chr(34)) if not frag else ""} href="{self.link(p, frag, cur)}"{self.cur(p, cur) if not frag else ""}>'
            f'<span class="ml-i">{icon(mi[frag or p])}</span><span class="ml-t">{e(label[self.L])}</span></a></li>'
            for p, frag, label in BIG)
        small = (f'<li><a href="{self.site}about/">{s("nav_about")}</a></li><li><a href="{self.site}brand/">{s("nav_brand")}</a></li>'
                 f'<li><a href="https://github.com/nirajbhusal/GovTech" rel="noopener" target="_blank">GitHub</a></li>')
        menu = (f'<details class="menu" data-menu><summary class="menu-btn">{s("nav_menu")}</summary>'
                f'<div class="menu-panel"><div class="menu-top"><div class="seg" role="group" aria-label="{s("theme")}">'
                f'<button type="button" data-theme-set="light" aria-pressed="true" aria-label="{s("theme_light")}" title="{s("theme_light")}">{icon("sun")}</button>'
                f'<button type="button" data-theme-set="dark" aria-pressed="false" aria-label="{s("theme_dark")}" title="{s("theme_dark")}">{icon("moon")}</button></div>'
                f'<button type="button" class="menu-x" data-menu-close aria-label="{s("menu_close")}" title="{s("menu_close")}">{icon("close")}</button></div>'
                f'<ul class="menu-big">{big}</ul>'
                f'<button type="button" class="menu-install" data-install hidden>{icon("plus")}<span>{s("install")}</span></button>'
                f'<ul class="menu-small">{small}</ul></div></details>')
        return menu, ""
        quick = [("home", s("nav_home")), ("websites", s("nav_dir")), ("budget", s("nav_budget")), ("open-source", s("nav_projects"))]
        links = "".join(f'<a class="nl" data-nav="{p}" href="{self.link(p, cur=cur)}"{self.cur(p, cur)}>{icon(MEN[p][1])}<span>{e(t)}</span></a>' for p, t in quick)
        grid = "".join(self.menu_item(p, cur) for p in PAGE_IDS if p != "home")
        mega = (f'<details class="mega" data-menu><summary class="nl">{icon("grid")}<span>{s("nav_explore")}</span>{icon("chev", "i chev")}</summary>'
                f'<div class="mega-panel"><p class="mega-h">{s("menu_h")}</p><div class="mega-grid">{grid}</div></div></details>')
        tabs = "".join(f'<a class="tb" data-nav="{p}" href="{self.link(p, cur=cur)}"{self.cur(p, cur)}>{icon(MEN[p][1])}<span>{e(t)}</span></a>' for p, t in quick)
        sheet = (f'<details class="sheet" data-menu><summary class="tb">{icon("grid")}<span>{s("nav_menu")}</span></summary>'
                 f'<div class="sheet-panel"><p class="mega-h">{s("menu_h")}</p><div class="sheet-grid">{"".join(self.menu_item(p, cur) for p in PAGE_IDS)}</div>'
                 f'<a class="btn primary" href="{self.link("get-involved", cur=cur)}">{icon("plus")}{s("menu_cta")}</a></div></details>')
        return links + mega, tabs + sheet

    # ---------------------------------------------------------------- the pages
    def view(self, pid, inner):
        return f'<section class="view" data-view="{pid}" id="{pid}">{inner}</section>'

    def collection_view(self, cid):
        s = self.s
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
            body = (f'<div class="tags" data-tags></div><div class="grid">{"".join(self.entry_card(x, cid) for x in items)}{self.add_card(cid, label)}</div>'
                    f'<p class="none" data-miss hidden>{s("miss")}</p>')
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
        people = (f'<li class="person"><span class="av" aria-hidden="true">NB</span><span><b><a href="https://github.com/nirajbhusal" rel="noopener" target="_blank">{s("nb_name")}</a></b>'
                  f'<i>{s("contrib")}</i><small>{s("people_nb")}</small></span></li>'
                  f'<li class="person you"><span class="av" aria-hidden="true">{icon("plus")}</span><span><b>{s("people_you_b")}</b><small>{s("people_you_p")}</small></span></li>')
        it_o, lines_o = SUGGEST["open-source"]
        gen = e(issue("Suggest an entry", ["What is it (website, organisation, initiative, policy, budget line, open source project):", "Name:", "Official page:"]))
        inotes = ""
        if self.impact.get("notes"):
            inotes = '<ul class="i-notes">' + "".join(
                f'<li>{icon("check")}<span>{e(self.pick(n["text"]))} <a href="{e(n["url"])}" rel="noopener" target="_blank">{e(self.pick(n["link"]))}</a></span></li>'
                for n in self.impact["notes"]) + "</ul>"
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
<section class="impact" id="impact"><h2 class="sec-h">{icon("star")}{s("im_h2")}</h2><p class="sec-lead">{s("im_lead")}</p>
<ul class="i-stats">{self.impact_stats()}</ul>{inotes}</section>
<h2 class="sec-h">{icon("check")}{s("hw_kicker")}</h2>
<ul class="hw"><li><b>{s("hw1_b")}</b><span>{s("hw1_p")}</span></li><li><b>{s("hw2_b")}</b><span>{s("hw2_p")}</span></li><li><b>{s("hw3_b")}</b><span>{s("hw3_p")}</span></li></ul>
<p class="disc"><b>{s("disc_b")}</b> {s("disc_p")}</p>
{self.more("get-involved")}</div>'''
        return self.view("get-involved", head + body)

    def section_cards(self, cur):
        s, num = self.s, self.num
        cards = []
        for p in PAGE_IDS:
            if p in ("home", "directory"):
                continue
            _, ic, tone, label, short = MEN[p]
            title = s("gi_title") if p == "get-involved" else COL[p][1][self.L]
            blurb = s("hc_p") if p == "get-involved" else COL[p][4][self.L]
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

    def facts(self):
        """Key figures for the top of the home page, each one read from the data and linked to its page."""
        s, num, c = self.s, self.num, self.meta["counts"]
        money = [i for i in self.budget["years"][0]["items"] if i.get("amount_npr")]
        rows = [(num(self.counts["websites"]), s("hs_websites"), self.link("websites", cur="home"))]
        if money:
            rows.append((self.pick(money[0]["amount_text"]), self.pick(money[0]["label"]) + ", " + s("fx_budget"), self.link("budget", cur="home")))
        rows.append((num(c["local"]["total"]), s("fx_local_all") if self.local_all else self.sf("fx_local"), self.link("websites", "cat-local", "home")))
        if len(money) > 1:
            rows.append((self.pick(money[1]["amount_text"]), self.pick(money[1]["label"]) + ", " + s("fx_budget"), self.link("budget", cur="home")))
        rows.append((num(self.counts["policies"]), s("hs_policies"), self.link("policies", cur="home")))
        if len(money) > 2:
            rows.append((self.pick(money[2]["amount_text"]), self.pick(money[2]["label"]) + ", " + s("fx_budget"), self.link("budget", cur="home")))
        rows.append((num(77), s("fx_dist"), self.link("websites", "map", "home")))
        items = "".join(f'<a class="fx{" on" if i == 0 else ""}" href="{h}"><b>{e(a)}</b> <span>{e(b)}</span></a>' for i, (a, b, h) in enumerate(rows))
        return f'<div class="facts" data-facts role="group" aria-label="{s("fx_label")}"><i class="fx-dot" aria-hidden="true"></i>{items}</div>'

    def home_view(self):
        s, num = self.s, self.num
        tries = "".join(f'<button type="button">{e(t)}</button>' for t in self.entries["try"][self.lang])
        hero_stats = "".join(f'<li><a href="{self.link(c, cur="home")}"><b data-count="{self.counts[c]}">{num(self.counts[c])}</b><span>{s("hs_" + c)}</span>{icon("arrow", "i hs-go")}</a></li>'
                             for c in ("websites", "organisations", "initiatives", "policies", "budget", "open-source") if self.counts[c])
        gen = e(issue("Suggest an entry", ["What is it (website, organisation, initiative, policy, budget line, open source project):", "Name:", "Official page:"]))
        return self.view("home", f'''<section class="hero"><div class="wrap hero-in">
  <div class="hero-text">
    {self.facts()}
    <h1>{s("h1")}</h1>
    <p class="tagline">{s("tagline")}</p>
    <form class="search" role="search" id="search-form" action="#home">
      <label class="ask" for="q">{s("ask")}</label>
      <div class="s-box">{icon("search", "i s-ico")}
        <input id="q" name="q" type="search" autocomplete="off" spellcheck="false" placeholder="{s("search_ph")}">
        <button type="submit" class="s-go">{s("search_btn")}</button>
      </div>
    </form>
    <p class="try"><span>{s("try")}</span>{tries}</p>
    <p class="lead">{s("lead")}</p>
  </div>
  {self.hero_map()}
</div></section>
<section class="results" id="results" hidden><div class="wrap">
  <div class="r-head"><h2 id="result-line">{s("sr_h")}</h2><button class="mini" type="button" id="r-clear">{icon("close")}{s("sr_clear")}</button></div>
  <div id="r-list"></div>
  <div class="empty-all" id="no-results" hidden><h3>{s("none_h")}</h3><p>{s("none_p")}</p>
  <p><a class="btn primary" href="{gen}" rel="noopener" target="_blank">{icon("plus")}{s("suggest")}</a></p></div>
</div></section>
<div data-home-rest>
<section class="sec s-stats"><div class="wrap"><ul class="h-stats">{hero_stats}</ul>
  <p class="home-go"><a class="btn line" data-nav="directory" href="{self.link("directory", cur="home")}">{icon("grid")}{s("explore_h")}{icon("arrow")}</a></p>
</div></section>
</div>''')

    # ---------------------------------------------------------------- shell
    def shell(self, cur, views, with_index):
        s = self.s
        nav, tabbar = self.nav(cur)
        read_on = self.meta["read_on"]
        desc = s("desc")
        tail = "" if cur == "home" else cur + ".html"
        meta = ('<meta name="claude:search" content="Design preview of the GovTech Nepal site as a directory of Nepal\'s government technology, in English and Nepali. '
                'A home page with a greeting, one search box and illustrated section cards leads to separate pages for government websites by category, tech organisations, '
                'initiatives, policies and laws, projects the government highlighted, the technology lines of the 2083/84 budget, open source projects and ways to get involved. '
                'A menu with icons switches pages. Light civic design in blue and crimson, with a dark option.">')
        if LIVE:
            url = CANON + ("" if self.lang == "en" else "ne/") + tail
            meta = (f'<link rel="canonical" href="{url}"><link rel="alternate" hreflang="en" href="{CANON}{tail}"><link rel="alternate" hreflang="ne" href="{CANON}ne/{tail}">'
                    f'<meta property="og:site_name" content="GovTech Nepal"><meta property="og:title" content="{e(self.title(cur))}"><meta property="og:description" content="{e(desc)}">'
                    f'<meta property="og:type" content="website"><meta property="og:url" content="{url}"><meta property="og:image" content="{CANON}og-image.png">'
                    f'<meta name="twitter:card" content="summary_large_image">'
                    f'<link rel="manifest" href="{self.base}site.webmanifest"><meta name="mobile-web-app-capable" content="yes">'
                    f'<meta name="apple-mobile-web-app-title" content="GovTech Nepal">')
        js = {"ne": self.lang == "ne", "multi": MULTI, "result1": s("js_result1"), "resultN": s("js_resultN"),
              "shown1": s("js_shown1"), "shownN": s("js_shownN"), "seeAll": s("js_seeall"), "map1": s("js_map1"), "mapN": s("js_mapN"),
              "pages": {p: {"t": (s("gi_title") if p == "get-involved" else (COL[p][1][self.L] if p in COL else s("nav_home"))), "u": self.link(p, cur=cur),
                            "i": MEN[p][1], "tone": MEN[p][2]} for p in PAGE_IDS},
              "titles": {p: self.title(p) for p in PAGE_IDS}}
        if LIVE and MULTI:
            js["sw"] = self.base + "sw.js"  # offline copy, see write_pwa()
        index = ""
        if with_index:
            index = '<script type="application/json" id="gtn-index">' + json.dumps(self.index, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>"
        foot_links = "".join(f'<a href="{self.link(p, cur=cur)}">{e(MEN[p][3][self.L])}</a>' for p in PAGE_IDS if p != "home")
        rep = {
            "LANG": self.lang, "BASE": self.base, "SITE": self.site, "OTHER_URL": e(self.lang_link(cur)), "OTHER_LANG": self.other,
            "TITLE": e(self.title(cur)), "DESC": e(desc), "META": meta, "MODE": "multi" if MULTI else "single", "PAGE": cur,
            "ICONS": sprite(), "HOME": self.link("home", cur=cur), "HOME_ICON": icon("home"), "HOME_CUR": ' aria-current="page"' if cur == "home" else "", "NAV": nav, "TABBAR": tabbar, "VIEWS": "\n".join(views),
            "INVOLVED": self.link("get-involved", cur=cur),
            "PREVIEW_BAR": "" if LIVE else f'<p class="preview">{e(s("preview").format(date=self.date(read_on)))}</p>',
            "FOOT_LINKS": foot_links, "FOOT_READ": e(s("foot_read").format(date=self.date(read_on))), "INDEX": index,
            "JS_STRINGS": json.dumps(js, ensure_ascii=False).replace("</", "<\\/"),
        }
        tpl = (HERE / "template.html").read_text(encoding="utf-8")
        for k in STR:
            tpl = tpl.replace("{{s." + k + "}}", STR[k][self.L])
        for k, v in rep.items():
            tpl = tpl.replace("{{" + k + "}}", v)
        assert "{{s." not in tpl, "unfilled token: " + tpl[tpl.index("{{s."):tpl.index("{{s.") + 40]
        if LIVE:
            for name in ("home.css", "home.js"):
                assert tpl.count(self.base + name + '"') == 1, name
                tpl = tpl.replace(self.base + name + '"', f'{self.base}{name}?v={asset_v(name)}"')
        return tpl

    def build(self):
        views = {}
        for cid in COL:
            views[cid] = self.collection_view(cid)
        views["get-involved"] = self.involved_view()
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
        return self.counts, sizes


def write_pwa(out):
    """The live site as an installable app: site.webmanifest and sw.js in the site root.

    The service worker keeps the shell (styles, script, fonts, logos) and both home pages from the first visit,
    then quietly adds the other directory pages of the language being read. Pages are fetched fresh when online."""
    import hashlib
    hub = [p + ".html" for p in PAGE_IDS if p != "home"]
    css = (out / "home.css").read_text(encoding="utf-8")
    fonts = sorted(set(re.findall(r"url\((assets/fonts/[^)]+?\.woff2)\)", css)))
    core = ["./", "ne/", "home.css?v=" + asset_v("home.css"), "home.js?v=" + asset_v("home.js"), "site.webmanifest", "assets/favicon.svg", "assets/logo-wide-colour.svg", "assets/logo-wide-reversed.svg", "assets/logo-live-colour.svg", "assets/logo-live-reversed.svg",
            "assets/icon-192.png", "assets/icon-512.png"] + fonts + sorted("assets/logos/" + f.name for f in (out / "assets/logos").iterdir())
    for f in core + hub + ["ne/" + p for p in hub] + ["assets/icon-maskable-192.png", "assets/icon-maskable-512.png"]:
        assert (out / (f.split("?")[0] + "index.html" if f.endswith("/") else f.split("?")[0])).exists() or f == "site.webmanifest", "missing for the app: " + f
    manifest = {
        "id": "./", "name": "GovTech Nepal", "short_name": "GovTech Nepal",
        "description": "Directory of Nepal's government websites, tech bodies, initiatives, policies and budget lines. A community project, not a government site.",
        "lang": "en", "dir": "ltr", "start_url": "./", "scope": "./", "display": "standalone", "background_color": "#FFFFFF", "theme_color": "#003893",
        "categories": ["government", "reference", "utilities"],
        "icons": [
            {"src": "assets/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "assets/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "assets/icon-maskable-192.png", "sizes": "192x192", "type": "image/png", "purpose": "maskable"},
            {"src": "assets/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
            {"src": "assets/favicon.svg", "sizes": "any", "type": "image/svg+xml"}],
        "shortcuts": [
            {"name": "Government websites", "short_name": "Websites", "url": "websites.html", "icons": [{"src": "assets/icon-192.png", "sizes": "192x192"}]},
            {"name": "District map", "short_name": "Map", "url": "websites.html#map", "icons": [{"src": "assets/icon-192.png", "sizes": "192x192"}]},
            {"name": "Tech budget", "short_name": "Budget", "url": "budget.html", "icons": [{"src": "assets/icon-192.png", "sizes": "192x192"}]},
            {"name": "Open source", "short_name": "Open source", "url": "open-source.html", "icons": [{"src": "assets/icon-192.png", "sizes": "192x192"}]}],
    }
    (out / "site.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    h = hashlib.sha1()
    for f in core + hub + ["ne/" + p for p in hub]:
        h.update((out / (f.split("?")[0] + "index.html" if f.endswith("/") else f.split("?")[0])).read_bytes())
    sw = """/* GovTech Nepal: an offline copy of the directory pages. Written by src/home/build.py, do not edit by hand. */
const CACHE = 'gtn-%s';
const CORE = %s;
const PAGES = { '': %s, 'ne/': %s };
const put = (req, res) => { if (res && res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); } return res; };
const warm = (lang) => caches.open(CACHE).then((c) => Promise.all(PAGES[lang].map((u) => c.match(u).then((m) => m || c.add(u).catch(() => {})))));
self.addEventListener('install', (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE)).then(() => self.skipWaiting())); });
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k.indexOf('gtn-') === 0 && k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (req.mode === 'navigate') {
    const home = new URL('./', self.registration.scope).pathname;
    const rest = url.pathname.indexOf(home) === 0 ? url.pathname.slice(home.length) : '';
    const hub = rest === '' || rest === 'ne/' || PAGES[''].indexOf(rest) >= 0 || PAGES['ne/'].indexOf(rest) >= 0;
    if (hub) e.waitUntil(warm(rest.indexOf('ne/') === 0 ? 'ne/' : ''));
    e.respondWith(fetch(req).then((res) => (hub ? put(req, res) : res))
      .catch(() => caches.match(req, { ignoreSearch: true }).then((m) => m || caches.match(rest.indexOf('ne/') === 0 ? 'ne/' : './'))));
    return;
  }
  if (req.destination === 'style' || req.destination === 'script') {
    e.respondWith(fetch(req).then((res) => put(req, res)).catch(() => caches.match(req).then((m) => m || caches.match(req, { ignoreSearch: true }))));
    return;
  }
  e.respondWith(caches.match(req).then((m) => { const net = fetch(req).then((res) => put(req, res)).catch(() => m); return m || net; }));
});
""" % (h.hexdigest()[:10], json.dumps(core), json.dumps(hub), json.dumps(["ne/" + p for p in hub]))
    (out / "sw.js").write_text(sw, encoding="utf-8")
    return len(core)


def main():
    print("en", Site("en", arg("--ne-url", "ne/index.html")).build())
    print("ne", Site("ne", arg("--en-url", "../index.html")).build())
    if LIVE and MULTI:
        print("app files:", write_pwa(OUT), "in the first download")


if __name__ == "__main__":
    main()
