"""Office cards: the data file the pop-up cards read, and one small page per office for sharing and search engines.

Every office uses one card format, in this order: name, location, phone, email, website, spokesperson,
information officer, grievance contact. A field the directory has not read yet stays empty and says so.
The pop-up card is drawn by home.js from offices.js; the page of an office carries the same fields as plain
HTML, so it reads without the script and a link preview can show the office's name and contacts.
"""
import html
import json
import re
from pathlib import Path
from urllib.parse import urlparse

# the offices' own logos: {"logos": {key: {"for": [office ids], "w": , "h": , "src": , "en": , "ne": }}}, pictures in assets/off/<key>.webp
_L = next((p for p in (Path(__file__).resolve().parent / "data" / "office-logos.json", Path(__file__).resolve().parent.parent / "data" / "office-logos.json") if p.exists()), None)
LOGOS = json.loads(_L.read_text(encoding="utf-8"))["logos"] if _L else {}
LOGO = {i: k for k, v in LOGOS.items() for i in v["for"]}


def wide(v):
    """An office's header with its name beside the emblem needs a wide frame; a round or square mark sits in the square one."""
    return v["w"] > 1.6 * v["h"]


e = lambda s: html.escape(str(s or ""), quote=True)
NE_ASCII = str.maketrans("०१२३४५६७८९", "0123456789")
TRANS = re.compile(r"\{%\s*trans\s*'([^']*)'\s*%\s*\}")  # template leftovers some sites print in a label


def clean(s):
    return " ".join(TRANS.sub(r"\1", str(s or "")).split())


def whole(t):
    """The dial target of one whole number: a short code, a toll-free line, a mobile, a landline with its area code, or a foreign
    number with its country code; anything else gives "" (the directory's own rule, whole() in its scripts/merge.py)."""
    d = re.sub(r"[\s\-+.]", "", t)
    if not d.isdigit():
        return ""
    if d.startswith("00977"):
        t, d = "+" + d[2:], d[2:]
    if t.strip().startswith("+") or (d.startswith("977") and len(d) >= 10):
        d = re.sub(r"^9770", "977", d)
        if d.startswith("977"):
            return "+" + d if re.fullmatch(r"977([1-9]\d{7}|9[678]\d{8})", d) else ""
        return "+" + d if 9 <= len(d) <= 13 else ""
    return d if re.fullmatch(r"\d{3,5}|0[1-9]\d{7}|9[678]\d{8}|1(66|80|81)0\d{7}|16180[1-9]\d{7}", d) else ""


def tel_href(number, tel=None):
    """A tel: address. The directory's `tel` is used as it stands: where it is empty the number is shown and not linked,
    because it is not one whole number. Only a number that comes without that field is read here."""
    if tel is None:
        n = str(number or "").translate(NE_ASCII)
        tel = "" if re.search(r"[/,;(a-zA-Z\u0900-\u097F]", n) else whole(n)
    t = whole(str(tel).translate(NE_ASCII))
    return "tel:" + t if t else ""


def host(url):
    return urlparse(url).netloc.replace("www.", "") if url else ""


_wn = Path(__file__).resolve().parent / "data/website-notes.json"
_wn = _wn if _wn.exists() else Path(__file__).resolve().parents[1] / "data/website-notes.json"
WEB_NOTE = json.loads(_wn.read_text(encoding="utf-8"))["notes"] if _wn.exists() else {}  # a line beside an office's website link


def web_note(o):
    return o.get("website_note") or WEB_NOTE.get(o["id"])


NOT_OWN = {"koshi-ocmcm"}  # read on another page than the office's own site (the province's portal), so no tick


FROM_LIST = re.compile(r"\b(?:parent office's|official) list\b")  # part of the card came from a list, not from the office's own website, so no tick


PART = re.compile(r"The ([a-z, ]+?) on this card comes? from the (?:parent office's|official) list\.")
PART_W = (("office head", "c_head", "office head", "कार्यालय प्रमुख"), ("information officer", "io", "information officer", "सूचना अधिकारी"), ("phone", "ph", "phone", "फोन"), ("email", "em", "email", "इमेल"))


def part(o):
    """Which parts of a card read on the office's own site come from a list instead, as a short key ("ph.em"), or ""."""
    m = PART.search(o.get("note") or "") if o.get("status") == "live" else None
    return ".".join(k for w, k, _, _ in PART_W if w in m.group(1)) if m else ""


def part_text(key, ne):
    w = [x[3 if ne else 2] for x in PART_W if x[1] in key.split(".")]
    if ne:
        return "कार्यालयकै साइटमा पढिएको, " + (", ".join(w[:-1]) + " र " + w[-1] if len(w) > 1 else w[0]) + " आधिकारिक सूचीबाट"
    return "read on the office's own site, with the " + (", ".join(w[:-1]) + " and " + w[-1] if len(w) > 1 else w[0]) + " from an official list"


def ticked(o):
    """The blue tick: the card's details were read on the office's own website. Taken from the data: status live, the page read is on the
    office's own address, and there is something on the card to match (a contact, an address or a person)."""
    own = {host(u if isinstance(u, str) else u.get("url", "")) for u in o.get("sources") or []}
    return (o.get("status") == "live" and o["id"] not in NOT_OWN and o.get("own_site") is not False and not FROM_LIST.search(o.get("note") or "") and bool(o.get("read_on")) and host(o.get("website")) in own
            and any(o.get(k) for k in ("phones", "emails", "people", "address")))


PARENT = re.compile(r"\b[A-Z][A-Za-z.'-]*(?:[ ,&]+(?:of|and|the|for|[A-Z][A-Za-z.'-]*))*")
GROUP_KW = {"Customs Office": "customs bhansar bhansaar karyalaya भन्सार", "Inland Revenue Office": "inland revenue tax office taxpayer service kar karyalaya antarik aantarik rajaswa rajaswo pan vat karadata sewa iro ird कर कार्यालय करदाता सेवा",
            "Land Administration Office": "malpot malpod karyalaya maalpot bhumi prashasan jagga pass lalpurja lalpurza", "Survey Office": "napi naapi karyalaya kitta naksa", "Transport Management Office": "yatayat byabastha karyalaya license office trial bluebook naamsari",
            "District Court": "jilla adalat mudda", "High Court": "uchcha adalat", "Government Attorney Office": "sarkari wakil vakil karyalaya", "Police Office": "prahari karyalaya thana prahari chauki", "Traffic Police Office": "traffic prahari trafik", "Prison Office": "karagar jel jail",
            "Immigration Office": "adhyagaman karyalaya visa", "Post Office": "hulak karyalaya", "Election Office": "nirwachan nirbachan karyalaya voter card matdata", "Health Office": "swasthya karyalaya janaswasthya", "Hospital": "aspatal haspital", "Electricity Office": "bidyut bijuli karyalaya nea batti line", "Nepal Telecom Office": "telecom dursanchar ntc sim karyalaya", "Road Office": "sadak karyalaya",
            "Water Supply and Sewerage Office": "khanepani karyalaya dhal", "Urban Development Office": "sahari bikas bhawan karyalaya", "Division Forest Office": "ban karyalaya division", "Agriculture and livestock office": "krishi pashu sewa karyalaya kisan", "Industry and commerce office": "udyog banijya karyalaya gharelu", "Statistics Office": "tathyanka karyalaya",
            "District Treasury and Controller Office": "treasury controller kolenika koleni kosh tatha lekha niyantrak dtco कोलेनिका कोष", "Office under the Financial Comptroller General Office": "treasury fcgo kumarichowk कोष लेखा"}


# whose website it is: p a department, c the Supreme Court, u another parent office
SHARED = {"ird.gov.np": "p", "dor.gov.np": "p", "dnpwc.gov.np": "p", "supremecourt.gov.np": "c", "ag.gov.np": "u", "election.gov.np": "u", "fcgo.gov.np": "u", "npponepal.gov.np": "u", "ciaa.gov.np": "u", "nrb.org.np": "u", "koshi.nhrcnepal.org": "u", "lumbini.nhrcnepal.org": "u", "karnali.nhrcnepal.org": "u"}


def shared_site(o):
    """The office has a page of its own on its parent's website, not a website: the tick then says so."""
    return SHARED.get(host(o.get("website")), "") if o.get("cat") == "district" and urlparse(o.get("website") or "").path.strip("/") else ""


def compact(o, dist_slug, group_ix):
    """One office as the pop-up card needs it. Empty fields are left out to keep the file small."""
    x = {"i": o["id"], "c": o["cat"], "g": group_ix, "n": [o.get("name_en", ""), o.get("name_ne", "")], "s": o["status"]}
    if o.get("province"):
        x["p"] = o["province"]
    if dist_slug:
        x["d"] = dist_slug
    if o.get("website"):
        x["w"] = o["website"]
        if web_note(o):  # shown with a * on the link: [English, Nepali, the day it was seen]
            x["wn"] = [web_note(o)["en"], web_note(o)["ne"], web_note(o)["date"]]
    if o.get("about"):   # what the office does, with its source and the day it was read: [English, Nepali, [source, in Nepali, address], day, [[link, in Nepali, address]]]
        x["ab"] = [o["about"]["en"], o["about"]["ne"], o["about"]["src"], o["about"]["on"], o["about"]["links"]]
    if o.get("address"):
        x["a"] = clean(o["address"])
    ph = [[clean(p.get("label")), clean(p.get("number")), tel_href(p.get("number"), p.get("tel"))] for p in (o.get("phones") or []) if p.get("number")]
    if ph:
        x["ph"] = ph
    tf = [[clean(p.get("label")), clean(p.get("number")), tel_href(p.get("number"), p.get("tel"))] for p in (o.get("toll_free") or []) if p.get("number")]
    if tf:
        x["tf"] = tf
    if o.get("fax"):
        x["fx"] = clean(o["fax"])
    em = [[clean(m.get("label")), m["email"].strip()] for m in (o.get("emails") or []) if m.get("email")]
    if em:
        x["em"] = em
    pe = []
    for p in o.get("people") or []:
        q = {"r": p.get("roles") or []}
        for k, f in (("rw", "role_as_written"), ("n", "name"), ("t", "title"), ("p", "phone"), ("e", "email")):
            if p.get(f):
                q[k] = clean(p[f])
        th = tel_href(p.get("phone"), p.get("tel"))
        if th:
            q["th"] = th
        pe.append(q)
    if pe:
        x["pe"] = pe
    co = []
    for c in o.get("complaints") or []:
        q = {}
        for k, f in (("l", "label"), ("u", "url"), ("p", "phone"), ("e", "email")):
            if c.get(f) and "giwms-admin" not in c[f]:  # the address of a site's back office, not a page for people
                q[k] = clean(c[f])
        if q:
            co.append(q)
    if co:
        x["co"] = co
    if o.get("social"):
        x["so"] = o["social"]
    if o.get("whatsapp"):
        x["wa"] = clean(o["whatsapp"])
    if o.get("viber"):
        x["vb"] = clean(o["viber"])
    if o.get("sources"):
        x["src"] = o["sources"][0]
    if o.get("read_on"):
        x["ro"] = o["read_on"]
    if ticked(o):
        x["k"] = 2 if shared_site(o) else 1
        if shared_site(o) not in ("", "p"):
            x["kt"] = shared_site(o)
    if o["id"] in LOGO:
        x["lg"] = LOGO[o["id"]]
        if wide(LOGOS[x["lg"]]):
            x["lw"] = 1
    if o.get("note"):
        x["nt"] = clean(o["note"])
    if part(o):
        x["pl"] = part(o)
    kw = str(o.get("keywords") or "")
    if o["cat"] == "district" and kw:  # the parent body's name would make a search or a question for the parent lead to its offices
        kw = PARENT.sub(" ", kw).replace(str(o.get("name_ne") or "\0"), " ")
    kw = " ".join(dict.fromkeys(" ".join((kw, GROUP_KW.get(o.get("group"), ""))).split()))
    if kw:
        x["kw"] = kw
    return x


def write_data(out, offices, places, groups, version, needs=None, needsx=None, under=None):
    """offices.js: every office, the place names and the group labels, loaded by home.js when a card is first needed."""
    body = json.dumps({"v": version, "places": places, "groups": groups, "needs": needs or [], "needsx": needsx or [], "under": under or {}, "offices": offices}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    text = "/* GovTech Nepal: the offices behind the pop-up cards. Written by scripts/build.py from the directory data, do not edit by hand. */\nwindow.GTN_DATA=" + body + ";if(window.GTN_onData)window.GTN_onData();\n"
    (out / "offices.js").write_text(text, encoding="utf-8")
    return len(text.encode())


ROLE_FIELDS = (("c_spokes", ("spokesperson", "assistant_spokesperson")), ("c_info", ("information_officer",)), ("c_griev", ("grievance_officer",)))


def person_html(p, lang="ne"):
    bits = []
    if p.get("n"):
        bits.append(f"<b>{e(p['n'])}</b>")
    role = p.get("t") or (p.get("rw") if p.get("n") or len(p.get("r") or []) != 1 else "")  # without a name the row already says what the number is
    if role:
        bits.append(f"<span>{e(role)}</span>")
    if p.get("p"):
        bits.append(f'<a href="{e(p["th"])}">{e(digits(p["p"], lang))}</a>' if p.get("th") else f"<span>{e(digits(p['p'], lang))}</span>")
    if p.get("e"):
        bits.append(f'<a href="mailto:{e(p["e"])}">{e(p["e"])}</a>')
    return '<span class="oc-p">' + " ".join(bits) + "</span>"


def digits(t, lang):
    """A number as the page's language writes it; the link behind it stays as it is."""
    return str(t).translate(str.maketrans("0123456789", "०१२३४५६७८९") if lang == "ne" else str.maketrans("०१२३४५६७८९", "0123456789"))


def static_fields(x, s, place, date, how, lang="ne"):
    """The fixed card format as plain HTML rows: (label, html or '' when the field is not in yet)."""
    rows = []
    if x.get("ab"):
        ab, n = x["ab"], lang == "ne"
        rows.append((s("c_about"), e(ab[n]) + "".join(f'<br><a href="{e(l[2])}" rel="noopener">{e(l[n])}</a>' for l in ab[4]) + f'<small class="oc-as">{e(s("c_source"))}: <a href="{e(ab[2][2])}" rel="noopener">{e(ab[2][n])}</a></small>'))
    rows.append((s("c_location"), " ".join(v for v in ((e(x["a"]) + "<br>") if x.get("a") else "", e(place)) if v)))
    ph = []
    for lab, num, th in x.get("ph", []):
        num = digits(num, lang)
        t = f'<a href="{e(th)}">{e(num)}</a>' if th else e(num)
        ph.append((e(lab) + ": " if lab else "") + t)
    for lab, num, th in x.get("tf", []):
        num = digits(num, lang)
        t = f'<a href="{e(th)}">{e(num)}</a>' if th else e(num)
        ph.append(s("c_tollfree") + ": " + t)
    if x.get("fx"):
        ph.append(s("c_fax") + ": " + e(digits(x["fx"], lang)))
    rows.append((s("c_phone"), "<br>".join(ph)))
    rows.append((s("c_email"), "<br>".join((e(lab) + ": " if lab and lab.lower() not in ("email", "e-mail", "इमेल") else "") + f'<a href="mailto:{e(m)}">{e(m)}</a>' for lab, m in x.get("em", []))))
    rows.append((s("c_web"), f'<a href="{e(x["w"])}" rel="noopener{" nofollow" if x.get("wn") else ""}">{e(host(x["w"]))}{" *" if x.get("wn") else ""}</a>' + (f'<small class="oc-wn">* {e(x["wn"][lang == "ne"])}</small>' if x.get("wn") else "") if x.get("w") else ""))
    people = x.get("pe", [])
    for key, roles in ROLE_FIELDS:
        got = [person_html(p, lang) for p in people if any(r in roles for r in p["r"])]
        if key == "c_griev":
            for c in x.get("co", []):
                bits = []
                if c.get("l") and (c.get("u") or c["l"] != c.get("e")):
                    bits.append(f'<a href="{e(c["u"])}" rel="noopener">{e(c["l"])}</a>' if c.get("u") else f"<b>{e(c['l'])}</b>")
                elif c.get("u"):
                    bits.append(f'<a href="{e(c["u"])}" rel="noopener">{e(host(c["u"]))}</a>')
                if c.get("p"):
                    bits.append(e(digits(c["p"], lang)))
                if c.get("e"):
                    bits.append(f'<a href="mailto:{e(c["e"])}">{e(c["e"])}</a>')
                got.append('<span class="oc-p">' + " ".join(bits) + "</span>")
        rows.append((s(key), "".join(got)))
    heads = [person_html(p, lang) for p in people if "office_head" in p["r"]]
    if heads:
        rows.append((s("c_head"), "".join(heads)))
    rest = [person_html(p, lang) for p in people if not any(r == "office_head" or any(r in roles for _, roles in ROLE_FIELDS) for r in p["r"])]
    if rest:
        rows.append((s("c_other"), "".join(rest)))
    src = (f'<a href="{e(x["src"])}" rel="noopener{" nofollow" if x.get("wn") else ""}">{e(host(x["src"]))}{" *" if x.get("wn") else ""}</a>, ' if x.get("src") else "") + e(how) + ", " + e(s("read")) + " " + e(date)
    rows.append((s("c_source"), src))
    return rows


def ld_office(x, name, alt, place_d, place_p, url):
    ld = {"@context": "https://schema.org", "@type": "GovernmentOffice", "name": name, "mainEntityOfPage": url}
    if alt and alt != name:
        ld["alternateName"] = alt
    if x.get("w") and not x.get("wn"):
        ld["url"] = x["w"]
    if x.get("ph"):
        ld["telephone"] = x["ph"][0][1]
    if x.get("em"):
        ld["email"] = x["em"][0][1]
    addr = {"@type": "PostalAddress", "addressCountry": "NP"}
    if x.get("a"):
        addr["streetAddress"] = x["a"]
    if place_d:
        addr["addressLocality"] = place_d
    if place_p:
        addr["addressRegion"] = place_p
    ld["address"] = addr
    return json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
