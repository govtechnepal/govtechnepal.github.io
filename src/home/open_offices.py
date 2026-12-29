"""Offices that serve people on public holidays, for the holidays page. Data: data/open_offices.json, one row per office,
each from the office's own page or notice. Which day comes next is worked out on the reader's device (holidays.js)."""
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = json.loads(next(p for p in (HERE / "data" / "open_offices.json", HERE.parent / "data" / "open_offices.json") if p.exists()).read_text(encoding="utf-8"))
ROWS = D["offices"]
FIRST = 6
e = lambda s: html.escape(str(s or ""), quote=True)
W = {
    "h": ("Offices open on public holidays", "बिदामा पनि खुल्ने कार्यालय"),
    "p": ("These offices say it themselves, on their own pages. Check with the office before you go.", "यी कार्यालयले आफ्नै सूचना वा साइटमा बिदामा पनि सेवा दिने भनेका छन्। जानुअघि कार्यालयमा सोध्नुहोस्।"),
    "all": ("All", "सबै"), "id": ("Citizenship and passport", "नागरिकता र राहदानी"), "health": ("Hospitals", "अस्पताल"), "other": ("Licence, airport, bank", "लाइसेन्स, विमानस्थल, बैंक"),
    "dist": ("District", "जिल्ला"), "any": ("All districts", "सबै जिल्ला"), "more": ("Show all {n}", "सबै {n} देखाउनुहोस्"),
    "days": ("Open on", "खुल्ने बिदा"), "eid": ("Eid al-Fitr", "इद उल फित्र"), "daily": ("Day and night, every day", "दिनरात, हरेक दिन"), "hours": ("Hours", "समय"),
    "none": ("No office in this list matches.", "यो सूचीमा मिल्ने कार्यालय छैन।"),
    "n": ("Notice of {d}", "सूचना, {d}"), "site": ("Read it: {s}", "मूल पृष्ठ: {s}"),
    "today": ("Open today", "आज खुल्छ"), "tomorrow": ("Open tomorrow", "भोलि खुल्छ"),
    "foot": ("Read on {d}. Citizenship and passport services are not on these offices' lists for Dashain, Tihar, Chhath and Holi. An office that is not here has not been confirmed yet.",
             "{d} मा पढिएको। दशैँ, तिहार, छठ र होलीमा नागरिकता र राहदानी सेवा यी कार्यालयको सूचीमा छैन। यहाँ नभएका कार्यालयको जानकारी पुष्टि हुन बाँकी छ।"),
}
assert len({x["id"] for x in ROWS}) == len(ROWS)
assert all(x["url"].startswith("https://") and (x["days"] or x.get("daily")) and (x.get("notice") or x.get("src")) for x in ROWS)


def section(site, icon, dslug, days, bs, bs_months):
    """days: the dated holidays by id, from holidays.py; bs: its date writer."""
    t = lambda k: W[k][site.L]
    names = {d["name"]: d for d in site.map["districts"]}
    cards = []
    for i, x in enumerate(ROWS):
        ds = sorted((days[k] for k in x["days"]), key=lambda h: h["a"])  # an id that is not a holiday stops the build
        chips = "".join(f'<span data-ho-b="{h["b"]}" title="{e(h["t"][site.L])}">{e(bs(site, h["m"], h["d"]))}</span>' for h in ds) + (f'<span>{t("eid")}</span>' if x.get("eid") else "")
        name = e(x["name"][site.L])
        if x.get("office"):
            name = f'<a href="o/{x["office"]}.html">{name}</a>'
        if x.get("notice"):
            m, d, *y = x["notice"]
            y = y[0] if y else 2083
            src = t("n").format(d=f"{d} {bs_months[m - 1][0]} {y}" if site.lang == "en" else f"{site.num(y)} {bs_months[m - 1][1]} {site.num(d)}")
        else:
            src = t("site").format(s=x["src"][site.L])
        rows = f'<p class="ho-s">{e(x["svc"][site.L])}</p>'
        rows += f'<p class="ho-d"><b>{t("days")}</b>{chips}</p>' if chips and not x.get("daily") else ""
        rows += f'<p class="ho-h"><b>{t("hours")}</b> {e(x["hours"][site.L])}</p>' if x.get("hours") else ""
        rows += f'<p class="ho-h">{e(x["note"][site.L])}</p>' if x.get("note") else ""
        pill = f'<span class="ho-p{" on" if x.get("daily") else ""}" data-ho-p>{t("daily") if x.get("daily") else ""}</span>'
        district = f'<span class="ho-l">{e(site.dname(names[x["dist"]]))}</span>' if x["dist"] and site.dname(names[x["dist"]]).replace("\u200d", "") not in x["name"][site.L].replace("\u200d", "") else ""
        cards.append(f'<li class="ho-i" data-k="{x["k"]}" data-d="{dslug(x["dist"]) if x["dist"] else ""}"{" data-daily" if x.get("daily") else ""} data-days="{" ".join(str(h["a"]) for h in ds)}">'
                     f'<h3>{name}</h3>{district}{rows}<p class="ho-f">{pill}<a href="{e(x["url"])}" target="_blank" rel="noopener">{src}</a></p></li>')
    have = sorted({x["dist"] for x in ROWS if x["dist"]}, key=lambda n: site.dname(names[n]))
    opts = "".join(f'<option value="{dslug(n)}">{e(site.dname(names[n]))}</option>' for n in have)
    chips = "".join(f'<button type="button" class="pc-chip" data-ho-k="{k}" aria-pressed="{"false" if k else "true"}">{t(k or "all")}</button>' for k in ("", "id", "health", "other"))
    words = json.dumps({k: t(k) for k in ("today", "tomorrow")}, ensure_ascii=False)
    site.index.append(["holidays", t("h"), t("p"), "open-offices", "open on holidays, open on public holiday, which office is open, open offices, bida ma khulne karyalaya, bidama khulne, bida ko din khula, khula karyalaya, passport open on holiday, nagarikta bida, बिदामा खुल्ने, बिदाको दिन खुला, खुला कार्यालय, सार्वजनिक बिदामा सेवा, "
                       + ", ".join(n for x in ROWS for n in x["name"]).lower()])
    return (f'<section class="ho" data-ho data-ho-first="{FIRST}" data-ho-w="{e(words)}"><h2 class="ho-t">{t("h")}</h2><p class="ho-lead">{t("p")}</p>'
            f'<div class="ho-bar"><div class="pc-chips" role="group" aria-label="{t("h")}">{chips}</div><label class="hl-sel"><span class="sr">{t("dist")}</span><select data-ho-dist><option value="">{t("any")}</option>{opts}</select></label></div>'
            f'<ul class="ho-g">{"".join(cards)}</ul><p class="none" data-ho-none hidden>{t("none")}</p>'
            f'<p class="hl-more"><button type="button" class="btn line" data-ho-all hidden>{icon("chev")}<span>{t("more").format(n=site.num(len(ROWS)))}</span></button></p>'
            f'<p class="sg-note">{icon("info")}<span>{t("foot").format(d=site.date(D["read_on"]))}</span></p></section>')
