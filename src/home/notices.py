"""Public notices that affect many people, each read on the issuing office's own site.

data/notices.json is the one data file; its note says what each field means. `site` below is build.Site for one language.
  view(site, ...)      the page notices.html
  home_box(site, ...)  the few to look at now, under the next holiday on the home page
A notice leaves the home page and the current list on the reader's device, by the date in Nepal, the day after its "home" date.
To add one: read it on the office's own site, write it in our own words in both languages, give it a "home" date, change read_on, build."""
import html
import json
from pathlib import Path

import holidays as HL

HERE = Path(__file__).resolve().parent
D = json.loads(next(p for p in (HERE / "data" / "notices.json", HERE.parent / "data" / "notices.json") if p.exists()).read_text(encoding="utf-8"))
e = lambda s: html.escape(str(s or ""), quote=True)
W = {
    "find": ("Search notices", "सूचना खोज्नुहोस्"), "ph": ("Tax, exam, bank…", "कर, परीक्षा, बैंक…"), "every": ("All", "सबै"), "none": ("No notice matches.", "मिल्ने सूचना भेटिएन।"),
    "read": ("Read the notice", "सूचना पढ्नुहोस्"), "share": ("Share", "सेयर गर्नुहोस्"), "copied": ("Copied", "कपी भयो"),
    "past": ("Show older notices", "पुराना सूचना पनि देखाउनुहोस्"), "over": ("Time is over", "समय सकियो"),
    "today": ("today", "आजै"), "tomorrow": ("tomorrow", "भोलि"), "in": ("in {n} days", "{n} दिनपछि"), "left": ("{n} days left", "{n} दिन बाँकी"), "last": ("last day today", "आज अन्तिम दिन"), "one": ("1 day left", "१ दिन बाँकी"),
    "home": ("Public notices", "सार्वजनिक सूचना"), "all": ("All notices", "सबै सूचना"), "empty": ("There is no current notice here just now.", "अहिले यहाँ कुनै चालु सूचना छैन।"),
    "chk": ("Each notice was read on the office's own site {d} and is put here in our own words. The office's notice is the one that counts.", "हरेक सूचना {d} सम्बन्धित कार्यालयकै साइटमा पढेर आफ्नै शब्दमा राखिएको हो। मान्य सूचना कार्यालयकै हो।"),
    "tell": ("Seen a notice many people need? Tell us", "धेरैलाई चाहिने सूचना देख्नुभयो? हामीलाई भन्नुहोस्"),
}
TOPIC = {t[0]: t for t in D["topics"]}
for _x in D["notices"]:
    _x["a"], _x["z"] = HL.ad(_x["m"], _x["d"]), HL.ad(*_x["home"])
    _x["u"] = HL.ad(*_x["until"]) if _x.get("until") else None
    assert _x["topic"] in TOPIC and _x["url"].startswith("https://") and _x["a"] <= _x["z"] and bool(_x["u"]) == bool(_x.get("kind")), _x["id"]
    _x["rows"] = [(HL.ad(a, b), a, b, w) for a, b, *w in _x.get("rows", ())]
    assert not _x["u"] or _x["u"] <= _x["z"], _x["id"]                          # never off the list before its own last day
assert len({x["id"] for x in D["notices"]}) == len(D["notices"])
# what has a last day comes first, the nearest on top; then the newest
D["notices"].sort(key=lambda x: (x["u"] is None, x["u"].toordinal() if x["u"] else -x["a"].toordinal()))
COUNT = len(D["notices"])


def words(site):
    return lambda k: W[k][site.L]


def due(site, x):
    if not x["u"]:
        return ""
    k, d = D["kinds"][x["kind"]][site.L], HL.bs(site, *x["until"])
    s = f"{d} {k}" if x["kind"] == "open" and site.lang == "ne" else f"{k} {d}" if site.lang == "en" else f"{k}: {d}"
    return f'<span class="nt-due" data-nt-due data-u="{x["u"]}" data-k="{x["kind"]}">{e(s)}<i data-nt-left></i></span>'


def dated(site, x):
    return f'{HL.bs(site, x["m"], x["d"])}'


def card(site, x, icon):
    t, T = words(site), x["t"][site.L]
    kw = " ".join([*x["t"], *x["office"], *x["s"], x.get("kw", ""), *TOPIC[x["topic"]][1:]]).lower()
    return (f'<li class="nt-i" data-id="{x["id"]}" data-z="{x["z"]}" data-p="{x["topic"]}" data-s="{e(kw)}">'
            f'<p class="nt-o">{e(x["office"][site.L])}<span>{e(dated(site, x))}</span></p><h2 class="nt-t">{e(T)}</h2>{due(site, x)}<p class="nt-s">{e(x["s"][site.L])}</p>{rows(site, x)}'
            f'<p class="nt-acts"><a class="btn line" href="{e(x["url"])}" target="_blank" rel="noopener" aria-label="{t("read")}: {e(T)}">{icon("doc")}{t("read")}</a>'
            f'<button type="button" class="nt-sh" data-nt-share hidden aria-label="{t("share")}: {e(T)}">{icon("share")}<span>{t("share")}</span></button></p></li>')


def rows(site, x):
    """The days of a timetable, one line each."""
    if not x["rows"]:
        return ""
    return '<ul class="nt-rows">' + "".join(f'<li><b>{e(HL.bs(site, m, d))}</b><i>{e(HL.WD[(a.weekday() + 1) % 7][site.L])}</i><span>{e(w[site.L])}</span></li>' for a, m, d, w in x["rows"]) + "</ul>"


def read_span(site):
    ds = sorted({D["read_on"], *(x.get("r", D["read_on"]) for x in D["notices"])})
    a, z = site.date(ds[0]), site.date(ds[-1])
    if ds[0] == ds[-1]:
        return f"on {a}" if site.lang == "en" else f"{a} मा"
    return f"between {a} and {z}" if site.lang == "en" else f"{a} देखि {z} सम्म"


def blob(site):
    keys = ("today", "tomorrow", "in", "left", "last", "one", "over", "copied")
    return '<script type="application/json" data-nt-data>' + json.dumps({"w": {k: W[k][site.L] for k in keys}, "ne": site.lang == "ne"}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>"


def view(site, icon, asset_v):
    t = words(site)
    used = [x["topic"] for x in D["notices"]]
    chips = "".join(f'<button type="button" class="pc-chip" data-nt-pick="{k[0]}" aria-pressed="false">{e(k[1 + site.L])}</button>' for k in D["topics"] if k[0] in used)
    body = (f'<div class="wrap pb nt" data-nt>{blob(site)}'
            f'<div class="nt-bar"><label class="sg-find">{icon("search")}<span class="sr">{t("find")}</span><input type="search" data-nt-q placeholder="{t("ph")}" autocomplete="off" spellcheck="false"></label>'
            f'<div class="pc-chips" role="group" aria-label="{t("find")}"><button type="button" class="pc-chip" data-nt-pick="" aria-pressed="true">{t("every")}</button>{chips}</div></div>'
            f'<ul class="nt-list">{"".join(card(site, x, icon) for x in D["notices"])}</ul><p class="none" data-nt-none hidden>{t("none")}</p>'
            f'<p class="nt-more"><button type="button" class="btn line" data-nt-past aria-pressed="false" hidden>{icon("clock")}<span>{t("past")}</span></button></p>'
            f'<p class="sg-note">{icon("info")}<span>{t("chk").format(d=read_span(site))}</span></p>'
            f'<p class="cta"><a class="btn line" href="{site.link("contact", cur="notices")}">{icon("chat")}{t("tell")}</a></p>')
    for x in D["notices"]:
        site.index.append(["notices", x["t"][site.L], f'{x["office"][site.L]} · {dated(site, x)}', x["id"], " ".join([*x["t"], x.get("kw", ""), "notice suchana soochana सूचना"]).lower()])
    head = site.page_head("notices", site.s("nt_title"), site.s("nt_other"), site.s("nt_blurb"), with_filter=False)
    return site.view("notices", head + body + site.more("notices") + "</div>") + f'<script src="{site.base}notices.js?v={asset_v("notices.js")}" defer></script>'


def home_box(site, icon, asset_v):
    """Three at a time: the script shows the first three that are still current. Without it, three that stand longest."""
    t, to = words(site), site.link("notices", cur="home")
    still = {x["id"] for x in sorted(D["notices"], key=lambda x: x["z"], reverse=True)[:3]}
    first = sorted(D["notices"], key=lambda x: not x.get("pin"))                # the pinned one on top, then as in the list
    rows = "".join(f'<li data-z="{x["z"]}"{"" if x["id"] in still else " hidden"}><a data-nt-go="{x["id"]}" data-nav="notices" href="{to}"><span class="nt-ht"><b>{e(x["t"][site.L])}</b><small>{e(x["office"][site.L])}</small></span>{due(site, x)}{icon("arrow")}</a></li>' for x in first)
    return (f'<section class="sec s-nt" id="notices-home"><div class="wrap" data-nt-home>{blob(site)}<div class="sv-head"><h2 class="sv-h">{t("home")}</h2><a class="nt-all" data-nav="notices" href="{to}">{t("all")}{icon("arrow")}</a></div>'
            f'<ul class="nt-home">{rows}</ul></div><script src="{site.base}notices.js?v={asset_v("notices.js")}" defer></script></section>')
