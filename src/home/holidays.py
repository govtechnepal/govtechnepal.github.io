"""Public holidays: the government's list for the year, with every date and scope as the Nepal Gazette prints it.

data/holidays.json is the one data file. `site` below is build.Site for one language.
  view(site, ...)      the page holidays.html
  home_box(site, ...)  the next holiday, for the home page
  files(site, out)     holidays/<id>.ics, one per dated holiday, and holidays/2083.ics with every nationwide one
Which holiday is next is worked out on the reader's device, by the date in Nepal, so nothing here goes stale between builds.
A holiday for some people or places only never stands without saying whose it is."""
import datetime
import html
import json
from pathlib import Path

import open_offices as OO  # noqa: E402

HERE = Path(__file__).resolve().parent
D = json.loads(next(p for p in (HERE / "data" / "holidays.json", HERE.parent / "data" / "holidays.json") if p.exists()).read_text(encoding="utf-8"))
SRC, YEAR = D["sources"], D["year"]
START = datetime.date.fromisoformat(D["starts"])
BS = (("Baisakh", "वैशाख"), ("Jestha", "जेठ"), ("Asar", "असार"), ("Shrawan", "साउन"), ("Bhadra", "भदौ"), ("Asoj", "असोज"),
      ("Kartik", "कात्तिक"), ("Mangsir", "मङ्सिर"), ("Poush", "पुस"), ("Magh", "माघ"), ("Falgun", "फागुन"), ("Chaitra", "चैत"))
WD = (("Sunday", "आइतबार"), ("Monday", "सोमबार"), ("Tuesday", "मङ्गलबार"), ("Wednesday", "बुधबार"), ("Thursday", "बिहीबार"), ("Friday", "शुक्रबार"), ("Saturday", "शनिबार"))
e = lambda s: html.escape(str(s or ""), quote=True)
W = {
    "next": ("Next public holiday", "अर्को सार्वजनिक बिदा"), "today": ("Holiday today", "आज बिदा"), "tomorrow": ("Holiday tomorrow", "भोलि बिदा"), "in": ("In {n} days", "{n} दिनपछि"),
    "over": ("The {y} list has ended. The next one will be here when the government publishes it.", "{y} सालको सूची सकियो। सरकारले नयाँ सूची निकालेपछि यहाँ आउनेछ।"),
    "all": ("Whole country", "देशभर"), "every": ("Everything", "सबै"), "dist": ("Your district", "आफ्नो जिल्ला"), "group": ("Your group", "आफ्नो समूह"), "any": ("Not chosen", "छानिएको छैन"),
    "find": ("Search holidays", "बिदा खोज्नुहोस्"), "ph": ("Dashain, Magh, Monday…", "दशैँ, माघ, सोमबार…"), "past": ("Show past holidays", "बितेका बिदा पनि देखाउनुहोस्"), "none": ("No holiday matches.", "मिल्ने बिदा भेटिएन।"),
    "cal": ("Add to calendar", "क्यालेन्डरमा राख्नुहोस्"), "cal_all": ("Whole year to my calendar", "वर्षभरिका बिदा क्यालेन्डरमा"), "share": ("Share", "सेयर गर्नुहोस्"), "copied": ("Copied", "कपी भयो"), "print": ("Print", "छाप्नुहोस्"),
    "work": ("Offices stay open", "कार्यालय खुल्छ"), "added": ("Added later", "पछि थपिएको"), "days": ("{n} days", "{n} दिन"),
    "week": ("Weekly holiday", "साप्ताहिक बिदा"), "week_v": ("Saturday and Sunday", "शनिबार र आइतबार"), "week_s": ("Government offices, public bodies and educational institutions", "सरकारी कार्यालय, सार्वजनिक निकाय र शैक्षिक संस्था"),
    "hours": ("Office hours", "कार्यालय समय"), "hours_v": ("9 am to 5 pm", "बिहान ९ देखि अपरान्ह ५ बजेसम्म"), "hours_s": ("Until 4 pm from 16 Kartik to 15 Magh. Does not apply to schools and colleges.", "कात्तिक १६ देखि माघ १५ सम्म अपरान्ह ४ बजेसम्म। शैक्षिक संस्थामा लागू हुँदैन।"),
    "rule": ("In force since 23 Chaitra 2082 (6 April 2026).", "२०८२ चैत २३ (सन् २०२६ अप्रिल ६) देखि लागू।"),
    "und": ("No date in the notice", "सूचनामा मिति नतोकिएका"), "und_p": ("The holiday falls on the day of the festival.", "पर्व परेकै दिन बिदा हुन्छ।"),
    "svc": ("What the government's rule says", "सरकारको नियमले के भन्छ"),
    "svc_p": ("The notice tells ministries and offices to arrange these services on nationwide holidays, except on {x}. Ask the office before you go.", "देशभरका बिदामा यी सेवा चलाउन सम्बन्धित मन्त्रालय र निकायले प्रबन्ध मिलाउनुपर्ने सूचनामा छ। यी बिदा बाहेक: {x}। जानुअघि कार्यालयमा सोध्नुहोस्।"),
    "svc_d": ("Hospitals, police, telecom, immigration, fire brigades, post and similar daily services run on every public holiday.", "अस्पताल, प्रहरी, दूरसञ्चार, अध्यागमन, दमकल, हुलाकजस्ता दैनिक सेवा हरेक सार्वजनिक बिदामा चल्छन्।"),
    "open": ("Services such as citizenship and passports should run; ask the office first", "नागरिकता, राहदानीजस्ता सेवा चल्नुपर्ने दिन, जानुअघि कार्यालयमा सोध्नुहोस्"),
    "closed": ("New Year, Labour Day, Constitution Day, Dashain, Tihar, Chhath and Holi", "नव वर्ष, मजदुर दिवस, संविधान दिवस, दशैँ, तिहार, छठ र होली"),
    "prov": ("A province can add up to 6 days a year. Madhesh's list is in; the other six provinces' lists are not in yet.", "प्रदेशले वर्षमा थप ६ दिनसम्म बिदा दिन सक्छ। मधेश प्रदेशको सूची यहाँ छ; अरू छ प्रदेशको सूची आउन बाँकी छ।"),
    "src": ("Sources", "स्रोत"), "chk": ("Checked on {d}. The Home Ministry announces later changes on its notices page.", "{d} मा जाँचिएको। पछिका हेरफेर गृह मन्त्रालयले आफ्नो सूचना पृष्ठमा निकाल्छ।"),
    "home_all": ("All holidays of {y} and offices that stay open", "{y} का बिदा र बिदामा खुल्ने कार्यालय"), "tell": ("Something wrong? Tell us", "केही मिलेन? हामीलाई भन्नुहोस्"),
}


def ad(m, d):
    return START + datetime.timedelta(sum(D["months"][:m - 1]) + d - 1)


for _x in D["days"]:                         # every weekday the gazette prints must agree with the date worked out from it
    _a = ad(_x["m"], _x["d"])
    _b = ad(_x.get("m2", _x["m"]), _x.get("d2", _x["d"]))
    assert (_a.weekday() + 1) % 7 == _x["wd"] and (_b.weekday() + 1) % 7 == _x.get("wd2", _x["wd"]) and _b >= _a, _x["id"]
    _x["a"], _x["b"] = _a, _b
    _x["wide"] = not (_x.get("work") or _x.get("g") or _x.get("pv") or (_x.get("dl") and not _x.get("all")))
D["days"].sort(key=lambda x: (x["a"], not x["wide"]))
# the words "closed" name exactly the nationwide holidays that paragraph 10.1 leaves out
assert {x["id"] for x in D["days"] if x["wide"] and not x.get("open")} == {"new-year", "labour-day", "constitution-day", "dashain", "tihar", "chhath", "chhath-second-day", "holi-hills", "holi-terai"}
COUNT = sum(1 for x in D["days"] if not x.get("work"))


def words(site):
    return lambda k: W[k][site.L]


def bs(site, m, d, wd=None):
    s = f"{d} {BS[m - 1][0]}" if site.lang == "en" else f"{BS[m - 1][1]} {site.num(d)}"
    return s + (f", {WD[wd][site.L]}" if wd is not None else "")


def when(site, x):
    """The two dates as one line each: the Nepali calendar with the weekday, and the international one."""
    span = (lambda p, q: f"{p} to {q}") if site.lang == "en" else (lambda p, q: f"{p}देखि {q}सम्म")
    a, b = bs(site, x["m"], x["d"], x["wd"]), site.date(x["a"].isoformat())
    if x["a"] != x["b"]:
        a, b = span(a, bs(site, x["m2"], x["d2"], x["wd2"])), site.date(x["b"].isoformat())
        b = f'{site.date(x["a"].isoformat())} to {b}' if site.lang == "en" else f'{site.date(x["a"].isoformat())} देखि {b.split(" ", 1)[1]} सम्म'
    return a, b


def who(site, x):
    if x.get("work"):
        return W["work"][site.L]
    if x.get("who"):
        return x["who"][site.L]
    if x.get("g"):
        return ", ".join(g[1 + site.L] for g in D["groups"] if g[0] in x["g"])
    if x.get("pv"):
        return f'{x["pv"]} Province' if site.lang == "en" else {"Madhesh": "मधेश प्रदेश"}[x["pv"]]
    return W["all"][site.L]


def districts(site, x, slug):
    """Slugs of the districts a holiday is limited to, or an empty list."""
    if x.get("pv"):
        return [slug(d["name"]) for d in site.map["districts"] if d["prov"] == x["pv"]]
    if x.get("not"):
        return [slug(d["name"]) for d in site.map["districts"] if d["name"] not in D[x["not"]]]
    return [slug(n) for n in D[x["dl"]]] if x.get("dl") else []


def row(site, x, icon, slug):
    t = words(site)
    a, b = when(site, x)
    n = (x["b"] - x["a"]).days + 1
    line = f'<span class="hl-w">{WD[x["wd"]][site.L]}, {e(b)}</span>' if n == 1 else f'<span class="hl-w">{e(a)}</span><span class="hl-ad">{e(b)}</span>'
    tags = f'<span class="hl-who{"" if x["wide"] and not x.get("who") else " some"}">{e(who(site, x))}</span>'
    if n > 1:
        tags += f'<span class="hl-tag">{t("days").format(n=site.num(n))}</span>'
    if x.get("added"):
        tags += f'<span class="hl-tag">{t("added")}</span>'
    kw = " ".join([*x["t"], x.get("kw", ""), BS[x["m"] - 1][0], BS[x["m"] - 1][1], *WD[x["wd"]], who(site, x), a, b]).lower()
    at = f' data-g="{" ".join(x["g"])}"' if x.get("g") else ""
    dl = districts(site, x, slug)
    at += f' data-d="{" ".join(dl)}"' if dl else ""
    at += ' data-all' if x["wide"] else ""
    at += ' data-work' if x.get("work") else ""
    cal = "" if x.get("work") else (f'<a class="hl-cal" href="holidays/{x["id"]}.ics" download aria-label="{t("cal")}: {e(x["t"][site.L])}" title="{t("cal")}">{icon("cal")}</a>')
    return (f'<li class="hl-i{" work" if x.get("work") else ""}" data-a="{x["a"]}" data-b="{x["b"]}" data-id="{x["id"]}" data-s="{e(kw)}"{at}>'
            f'<span class="hl-d" aria-hidden="true"><b>{site.num(x["d"])}</b><small>{BS[x["m"] - 1][site.L]}</small></span>'
            f'<span class="hl-t"><b>{e(x["t"][site.L])}</b>{line}<span class="hl-tags">{tags}</span></span>{cal}</li>')


def payload(site, home):
    """What the script needs to name a holiday: first day, last day, name, both dates, whose it is, its id, key services, nationwide."""
    return [[str(x["a"]), str(x["b"]), x["t"][site.L], *when(site, x), who(site, x), x["id"], 1 if x.get("open") else 0, 1 if x["wide"] else 0] for x in D["days"] if not x.get("work") and (x["wide"] or not home)]


def js_words(site):
    return {k: W[k][site.L] for k in ("next", "today", "tomorrow", "in", "copied", "open")} | {"over": W["over"][site.L].format(y=site.num(YEAR))}


def blob(site, home):
    return ('<script type="application/json" data-hl-data>' + json.dumps({"w": js_words(site), "l": payload(site, home), "ne": site.lang == "ne"}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>")


def next_card(site, icon, home):
    """An empty frame that the script fills. Without the script it is a plain link to the list, never a holiday that may have passed."""
    t = words(site)
    acts = "" if home else (f'<p class="hl-acts"><a class="btn" data-hl-cal href="holidays/{YEAR}.ics" download>{icon("cal")}<span>{t("cal")}</span></a>'
                            f'<button type="button" class="btn" data-hl-share hidden>{icon("share")}<span>{t("share")}</span></button></p>')
    title = site.s("hl_title")
    inner = (f'<p class="hl-k" data-hl-k>{t("next")}</p><p class="hl-n" data-hl-n>{e(title)}</p><p class="hl-bs" data-hl-bs></p><p class="hl-ad2" data-hl-ad></p><p class="hl-f" data-hl-f></p>{"" if home else '<p class="hl-s" data-hl-s></p>'}{acts}')
    if home:
        return f'<a class="hl-next" data-hl-next data-nav="holidays" href="{site.link("holidays", cur="home")}">{inner}<span class="hl-go">{t("home_all").format(y=site.num(YEAR))}{icon("arrow")}</span></a>'
    return f'<section class="hl-next" data-hl-next aria-live="polite">{inner}</section>'


def view(site, icon, asset_v, dslug, provinces, moved_ne):
    t, num = words(site), site.num
    ne = site.lang == "ne"
    months = []
    for m in range(1, 13):
        rows = [x for x in D["days"] if x["m"] == m]
        if not rows:
            continue
        a, b = ad(m, 1), ad(m, D["months"][m - 1])
        mon = lambda d: site.date(d.isoformat()).split(" ")[1]
        months.append(f'<section class="hl-m"><h2 class="hl-mh">{BS[m - 1][site.L]} <small>{mon(a)} · {mon(b)}</small></h2><ul>{"".join(row(site, x, icon, dslug) for x in rows)}</ul></section>')
    opts = "".join(f'<optgroup label="{e(p if not ne else moved_ne[p])}">' + "".join(f'<option value="{dslug(d["name"])}">{e(site.dname(d))}</option>' for d in site.map["districts"] if d["prov"] == p) + "</optgroup>" for p in provinces)
    gopts = "".join(f'<option value="{g[0]}">{e(g[1 + site.L])}</option>' for g in D["groups"])
    sel = lambda k, name, o: f'<label class="hl-sel"><span>{t(k)}</span><select data-hl-{name}><option value="">{t("any")}</option>{o}</select></label>'
    ext = lambda k: f'<a href="{e(SRC[k]["url"])}" target="_blank" rel="noopener">{e(SRC[k][site.lang])}</a>'
    und = "".join(f'<li><b>{e(x["t"][site.L])}</b><span>{e(x["who"][site.L])}</span></li>' for x in D["undated"])
    sv = "".join(f"<li>{e(x[site.L])}</li>" for x in D["open_services"])
    body = (f'<div class="wrap pb hl" data-hl>{blob(site, False)}'
            f'<div class="hl-top">{next_card(site, icon, False)}'
            f'<dl class="hl-rule"><div><dt>{icon("cal")}{t("week")}</dt><dd><b>{t("week_v")}</b><small>{t("week_s")}</small></dd></div>'
            f'<div><dt>{icon("clock")}{t("hours")}</dt><dd><b>{t("hours_v")}</b><small>{t("hours_s")}</small></dd></div>'
            f'<p class="hl-src">{t("rule")} {ext("hours")}</p></dl></div>'
            f'{OO.section(site, icon, dslug, {x["id"]: x for x in D["days"]}, bs, BS)}'
            f'<details class="fq hl-svc"><summary><span>{t("svc")}</span>{icon("chev", "i chev")}</summary><div class="fq-a"><p>{t("svc_p").format(x=t("closed"))}</p><ul>{sv}</ul><p>{t("svc_d")}</p></div></details>'
            f'<div class="hl-bar"><label class="sg-find">{icon("search")}<span class="sr">{t("find")}</span><input type="search" data-hl-q placeholder="{t("ph")}" autocomplete="off" spellcheck="false"></label>'
            f'<div class="pc-chips" role="group" aria-label="{t("find")}"><button type="button" class="pc-chip" data-hl-pick="wide" aria-pressed="true">{t("all")}</button><button type="button" class="pc-chip" data-hl-pick="" aria-pressed="false">{t("every")}</button></div>'
            f'<div class="hl-sels">{sel("dist", "dist", opts)}{sel("group", "group", gopts)}</div></div>'
            f'<div class="hl-list">{"".join(months)}</div><p class="none" data-hl-none hidden>{t("none")}</p>'
            f'<p class="hl-more"><button type="button" class="btn line" data-hl-past aria-pressed="false" hidden>{icon("clock")}<span>{t("past")}</span></button>'
            f'<a class="btn line" href="holidays/{YEAR}.ics" download>{icon("cal")}{t("cal_all")}</a>'
            f'<button type="button" class="btn line" data-hl-print hidden>{icon("doc")}{t("print")}</button></p>'
            f'<section class="hl-und"><h2 class="hl-mh">{t("und")}</h2><p>{t("und_p")}</p><ul>{und}</ul></section>'
            f'<p class="sg-note">{icon("info")}<span>{t("prov")}</span></p>'
            f'<p class="sg-note">{icon("doc")}<span>{t("src")}: {", ".join(ext(k) for k in ("gazette", "hours", "bakrid", "milad", "chhath", "madhesh"))}. {t("chk").format(d=site.date(D["read_on"]))}</span></p>'
            f'<p class="cta"><a class="btn line" href="{site.link("contact", cur="holidays")}">{icon("chat")}{t("tell")}</a></p>')
    for x in D["days"]:
        a, b = when(site, x)
        site.index.append(["holidays", x["t"][site.L], f"{a} · {who(site, x)}", x["id"], " ".join([*x["t"], x.get("kw", ""), "holiday bida बिदा", BS[x["m"] - 1][0], BS[x["m"] - 1][1]]).lower()])
    head = site.page_head("holidays", site.s("hl_title"), site.s("hl_other"), site.s("hl_blurb"), with_filter=False)
    return site.view("holidays", head + body + site.more("holidays") + "</div>") + f'<script src="{site.base}holidays.js?v={asset_v("holidays.js")}" defer></script>'


def home_box(site, icon, asset_v):
    """The next nationwide holiday on the home page."""
    return (f'<section class="sec s-hl" id="holidays-home"><div class="wrap" data-hl>{blob(site, True)}{next_card(site, icon, True)}</div>'
            f'<script src="{site.base}holidays.js?v={asset_v("holidays.js")}" defer></script></section>')


def fold(line):
    out, cur = [], b""
    for ch in line:
        c = ch.encode()
        if len(cur) + len(c) > 73:
            out.append(cur.decode())
            cur = b" "
        cur += c
    return "\r\n".join(out + [cur.decode()])


def ics(site, items):
    esc = lambda s: s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
    d = lambda x: x.strftime("%Y%m%d")
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//GovTech Nepal//Public holidays//" + site.lang.upper(), "CALSCALE:GREGORIAN", "METHOD:PUBLISH", "X-WR-CALNAME:" + esc(site.s("hl_title") + " " + site.num(YEAR))]
    for x in items:
        a, _ = when(site, x)
        name = x["t"][site.L] + ("" if x["wide"] and not x.get("who") else f" ({who(site, x)})")
        L += ["BEGIN:VEVENT", f"UID:{YEAR}-{x['id']}@govtechnepal.com", f"DTSTAMP:{D['read_on'].replace('-', '')}T000000Z", "DTSTART;VALUE=DATE:" + d(x["a"]), "DTEND;VALUE=DATE:" + d(x["b"] + datetime.timedelta(1)),
              "SUMMARY:" + esc(name), "DESCRIPTION:" + "\\n".join(esc(s) for s in (a, who(site, x), SRC[x.get("src", "gazette")][site.lang])), "TRANSP:TRANSPARENT", "END:VEVENT"]
    return "\r\n".join(fold(x) for x in L + ["END:VCALENDAR"]) + "\r\n"


def files(site, outdir):
    od = outdir / "holidays"
    od.mkdir(exist_ok=True)
    out = {x["id"]: [x] for x in D["days"] if not x.get("work")} | {str(YEAR): [x for x in D["days"] if x["wide"]]}
    for k, v in out.items():
        (od / (k + ".ics")).write_bytes(ics(site, v).encode("utf-8"))
    for f in od.glob("*.ics"):
        if f.stem not in out:
            f.unlink()
    return len(out)
