"""Which office works under which, on the office pages. seo.py calls apply() after the pages are made.

It also makes /structure, one page with the ministries and the provinces.

Data: src/home/data/office-links.json, written by scripts/build_links.py of the "office links" set. Every relation there has its
official source and the day it was read. On /o/<id> (both languages) this adds
  - above the card: the line up, from the ministry to the office;
  - under the card: the offices under it, as plain lists, and the place of the chart. tree.js draws the chart there (a ministry, its
    departments, the district on the map, the offices) and hides the lists; without scripts, or when the data does not open, the lists stand.
It also writes assets/tree/map.json (district outlines), index.json (each branch with its numbers) and <id>.json (one branch: a ministry,
a province or an independent body with the offices below it).
Running it twice changes nothing more.
"""
import collections
import hashlib
import json
import re

PROVINCE = {"koshi", "madhesh", "bagmati", "gandaki", "lumbini", "karnali", "sudurpashchim"}
KIND = {"ministry": "m", "department": "d", "office": "o", "body": "b", "mission": "a"}
WORD = {"m": ("ministry", "ministries", "मन्त्रालय"), "d": ("department", "departments", "विभाग"), "o": ("office", "offices", "कार्यालय"), "a": ("mission abroad", "missions abroad", "विदेशस्थित नियोग"), "b": ("body", "bodies", "निकाय")}
sha = lambda b: hashlib.sha256(b).hexdigest()[:8]


class Tree:
    """Offices are nodes. One that official pages name but the directory does not have yet is a node of its own (id x-..., "x": 1)."""

    def __init__(self, root, D, data=None):
        self.D = D
        self.raw = json.loads(((data or root / "src/home/data") / "office-links.json").read_text(encoding="utf-8"))
        self.o = {x["i"]: x for x in D.off}
        self.same = {x["id"]: x["keep"] for x in self.raw["same_office"]}
        sl = self.sl = lambda n: (lambda k: k if k in D.d else "")(re.sub(r"[^a-z0-9]+", "-", str(n or "").lower()).strip("-"))  # a district's name as the data writes it -> its place in the addresses
        self.up, self.down = {}, collections.defaultdict(list)
        for x in sorted(self.raw["named_only"], key=lambda x: len(x.get("through", []))):
            par = self.between(x)
            if par:
                i = self.node(par, x)
                self.up.setdefault(i, dict(x, id=i, parent=par))
        for x in self.raw["links"]:
            if x["id"] in self.o:
                par = self.between(x)
                if par:
                    self.up[x["id"]] = dict(x, parent=par)
        for i, x in self.up.items():
            if i not in self.same:
                self.down[x["parent"]].append(x)
        self.serves = collections.defaultdict(lambda: collections.defaultdict(list))  # parent -> district -> offices
        self.area = collections.defaultdict(list)
        for x in self.raw["serves"]:
            s = sl(x["district"])
            if s and x["id"] in self.o:
                self.serves[x["parent"]][s].append(x["id"])
                self.area[x["id"]].append(s)
        self.area_src = {x["parent"]: x for x in self.raw["serves"]}

    def node(self, parent, x):
        i = "x-" + sha(f"{parent}|{x['name_ne']}".encode())
        if i not in self.o:
            d = self.sl(x.get("district"))
            pv = self.D.pv[self.D.d[d][3]][0] if d else self.o[parent].get("p", "")
            self.o[i] = {"i": i, "x": 1, "n": [x["name_en"], x["name_ne"]], "d": d, "p": pv, "w": x.get("website", "")}
        return i

    def between(self, x):
        """The office right above: the parent, or the last of the offices without a record that stand in between."""
        par = x["parent"]
        if par not in self.o:
            return ""
        for y in x.get("through", []):
            i = self.node(par, y)
            self.up.setdefault(i, {"id": i, "parent": par, "kind": "ministry" if "Ministry" in y["name_en"] else "department", "source": x["source"], "read_on": x["read_on"]})
            par = i
        return par

    def under(self, i):
        """Every office below i, all steps down."""
        out = []
        for x in self.down[i]:
            out.append(x["id"])
            out += self.under(x["id"])
        return out

    def n_offices(self, i):
        return len(self.under(i))

    def kinds(self, i):
        """How many of each kind are under a ministry or a province. A body counts as a body when it answers to i itself; one further down is among
        the offices of the body above it. Under a province only its ministries are told apart."""
        c = collections.Counter("o" if self.up[x]["kind"] == "body" and self.up[x]["parent"] != i else KIND[self.up[x]["kind"]] for x in self.under(i))
        return collections.Counter(m=c["m"]) if c["m"] else c

    def numbers(self, i, top):
        """What stands under i, as [(kind, how many)]: m ministries, d departments, o offices, a missions abroad, b bodies. The one rule for
        these numbers, here and in parts() of tree.js: under a province its ministries and all the rest as offices; under a department every
        office below it, all steps down."""
        n = self.n_offices(i)
        if not top:
            return [("o", n)] if n else []
        c = self.kinds(i)
        return [(k, v) for k, v in (("m", c["m"]), ("d", c["d"]), ("o", n - c["m"] - c["d"] - c["b"] - c["a"]), ("a", c["a"]), ("b", c["b"])) if v > 0][:2]

    def steps(self, i):
        """The departments (or ministries) right under i, and a body that has offices of its own
        (Nepal Telecom, Nepal Electricity Authority), the ones with most offices first."""
        return sorted((x["id"] for x in self.down[i] if x["kind"] in ("ministry", "department") or self.down[x["id"]]), key=lambda x: (-self.n_offices(x), bool(self.o[x].get("x"))))

    def chain(self, i):
        out = []
        while i in self.up:
            i = self.up[i]["parent"]
            out.insert(0, i)
        return out


def said(numbers, lang, num=str):
    """[("d", 7), ("o", 175)] in words: 7 departments, 175 offices."""
    return ", ".join(f"{num(n)} {WORD[k][2] if lang == 'ne' else WORD[k][n != 1]}" for k, n in numbers)


class Plain:
    """The offices of offices.js as Tree and branches() read them, for src/home/build.py, which makes that file."""

    def __init__(self, offices, places):
        self.off, self.pv, self.d = offices, places["pv"], {x[0]: x for x in places["d"]}

    def names(self, o, lang):
        en, ne = o["n"][0] or "", o["n"][1] or ""
        a, b = ((ne or en), en) if lang == "ne" else ((en or ne), ne)
        return a, ("" if a == b else b)


def short(name, lang):
    """A province's ministry under its province: the name without the province, as on the chart."""
    return re.sub(r" \([^()]* प्रदेश\)$|, [A-Z]\w+ Province$", "", name)


def for_cards(data, offices, places):
    """What the office cards, the lists, the search and Ask say about the offices under an office: {"u": {office: {...}}, "x": {...}}, a part of offices.js.
    u: n the numbers as [[kind, how many]], k the departments as [id, how many] or, without a card here, ["", how many, English, Nepali, website],
       s its own offices, under no department, b how many bodies answer to it, at its place on the chart, x how many of the offices counted have no card here yet.
    x: offices that stand between two others and have no card: [English, Nepali, the one above].
    Every office that has one above it gets "up" (and "uk" for a ministry of a province or a body)."""
    D = Plain(offices, places)
    t = Tree(None, D, data)
    tops, where = branches(t, D)
    both = lambda i: [D.names(t.o[i], "en")[0], D.names(t.o[i], "ne")[0]]
    u, mid = {}, {}
    for i, (top, at) in where.items():
        pv = tops[i][0] == "p" if i in tops else False
        g = {"n": [list(x) for x in t.numbers(i, i in tops)], "at": "of=" + top + ("&under=" + at if at else "")}
        k = []
        for j in t.steps(i):
            o, n = t.o[j], t.n_offices(j)
            k.append([j, n] if not o.get("x") else ["", n, *(short(z, "") if pv else z for z in both(j)), *([o["w"]] if o.get("w") else [])])
        if k:
            g["k"] = k
        own = sum(x["kind"] == "office" and not t.down[x["id"]] for x in t.down[i])
        if k and own:
            g["s"] = own
        b = sum(x["kind"] == "body" for x in t.down[i])
        if b:
            g["b"] = b
        said_of = {n[0] for n in g["n"]} if i in tops and g["n"][0][0] != "m" else set(KIND.values())  # the kinds that the numbers count
        x = sum(bool(t.o[j].get("x")) and KIND[t.up[j]["kind"]] in said_of for j in t.under(i))
        if x:
            g["x"] = x
        u[i] = g
    for o in offices:
        if o["i"] in t.up:
            r = t.up[o["i"]]
            o["up"] = r["parent"]
            if r["kind"] in ("ministry", "body"):
                o["uk"] = KIND[r["kind"]]
            p = r["parent"]
            while p in t.up and t.o[p].get("x"):
                mid[p] = [*both(p), t.up[p]["parent"]]
                p = t.up[p]["parent"]
    return {"u": u, "x": mid}


def apply(root, D, H):
    """H: the helpers of seo.py (T, num, esc, B, folder, read, write, host)."""
    T, num, esc, B, folder, read, write, host = (H[k] for k in ("T", "num", "esc", "B", "folder", "read", "write", "host"))
    t = Tree(root, D)
    MINISTRY = {x["i"] for x in D.off if x["c"] == "federal" and x["i"] not in ("supreme-court", "attorney-general", "president", "vice-president")}
    out = root / "assets/tree"
    out.mkdir(parents=True, exist_ok=True)
    m = json.loads((root / "src/home/data/map.json").read_text(encoding="utf-8"))
    body = json.dumps({"w": m["w"], "h": m["h"], "d": [[t.sl(x["name"]), x["d"]] for x in m["districts"]]}, separators=(",", ":"))
    (out / "map.json").write_text(body, encoding="utf-8")
    mapv = sha(body.encode())
    v = {f: sha((root / f).read_bytes()) for f in ("tree.css", "tree.js")}
    tops, where = branches(t, D)
    made = {"map.json", "index.json"} | {f"{i}.json" for i in tops}
    index = {"top": [], "pv": [list(p[:3]) for p in D.pv], "d": {s: [x[1], x[2], D.pv[x[3]][0]] for s, x in D.d.items()}}
    dump = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
    K = KIND
    both = lambda i: [D.names(t.o[i], "en")[0], D.names(t.o[i], "ne")[0]]
    for i, (grp, name) in tops.items():
        rows = []
        for j in t.under(i):
            o, p = t.o[j], t.up[j]["parent"]
            rows.append([j if not o.get("x") else "", *both(j), K[t.up[j]["kind"]], o.get("d", ""), p if p != i else "", o.get("w", "") if o.get("x") else "", *([j] if o.get("x") else [])])
        c = t.kinds(i)
        b = dump({"i": i, "n": both(i), "o": rows, "s": {p: t.serves[p] for p in [i, *t.under(i)] if t.serves.get(p)}})
        (out / f"{i}.json").write_text(b, encoding="utf-8")
        index["top"].append([i, grp, *name, len(rows), {k: c[k] for k in "mdab" if c[k]}, f"{i}.json?v={sha(b.encode())}"])
    b = dump(index)
    (out / "index.json").write_text(b, encoding="utf-8")
    for f in out.glob("*.json"):
        if f.name not in made:
            f.unlink()
    chart = lambda top, at="": (f'<div class="ch" data-ch="{top}"' + (f' data-at="{at}"' if at else "") + f' data-index="/assets/tree/index.json?v={sha(b.encode())}" data-map="/assets/tree/map.json?v={mapv}"></div>')

    n = 0
    scripts = "<script>document.documentElement.classList.add('ch-js')</script>\n" + f'<script src="/tree.js?v={v["tree.js"]}" defer onerror="document.documentElement.classList.remove(\'ch-js\')"></script>\n'
    for lang in ("en", "ne"):
        base = B[lang]
        q = lambda x: num(x, lang)
        nm = lambda i: D.names(t.o[i], lang)[0]
        dn = lambda s: D.dname(s, lang)

        def read_on(x):
            y, mo, d = x["read_on"].split("-")
            M = T(lang, "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec", "जनवरी फेब्रुअरी मार्च अप्रिल मे जुन जुलाई अगस्ट सेप्टेम्बर अक्टोबर नोभेम्बर डिसेम्बर").split()[int(mo) - 1]
            return f"{int(d)} {M} {y}" if lang == "en" else q(y) + f" {M} " + q(int(d))

        def source(xs):
            seen = collections.OrderedDict()
            for x in xs:
                seen.setdefault(host(x["source"]), x)
            links = ", ".join(f'<a href="{esc(x["source"])}" rel="noopener">{esc(h)}</a>' for h, x in list(seen.items())[:4])
            if len(seen) > 4:
                links += T(lang, f" and {q(len(seen) - 4)} more", f" र थप {q(len(seen) - 4)}")
            return f'<p class="tr-src">{T(lang, "Read at the official source", "आधिकारिक स्रोतमा पढिएको")}: {links}, {read_on({"read_on": max(x["read_on"] for x in xs)})}</p>'

        def card(i, small=""):
            o = t.o[i]
            if o.get("x"):  # no page of its own here: to the office's website, or only its name
                small = ", ".join(x for x in (small, T(lang, "its website", "आफ्नै वेबसाइट") if o["w"] else "") if x)
                a, z = (f'<a class="tr-c off" href="{esc(o["w"])}" rel="noopener">', "</a>") if o["w"] else ('<span class="tr-c off">', "</span>")
                return f'<li data-d="{o["d"]}">{a}<b>{esc(nm(i))}</b>{f"<small>{esc(small)}</small>" if small else ""}{z}</li>'
            return f'<li data-i="{i}" data-d="{o.get("d", "")}"><a class="tr-c" href="{base}o/{i}"><b>{esc(nm(i))}</b>{f"<small>{esc(small)}</small>" if small else ""}</a></li>'

        def step(i):
            """An office in the line up."""
            o = t.o[i]
            if not o.get("x"):
                return f'<a href="{base}o/{i}">{esc(nm(i))}</a>'
            return f'<a href="{esc(o["w"])}" rel="noopener">{esc(nm(i))}</a>' if o["w"] else f"<b>{esc(nm(i))}</b>"

        for o in D.off:
            i = o["i"]
            f = folder(lang) / "o" / f"{i}.html"
            h = read(f)
            h0 = h
            h = re.sub(r'<!--tr-->.*?<!--/tr-->', "", h, flags=re.S)
            h = re.sub(r'<link rel="stylesheet" href="/tree\.css\?v=\w+">\n|<script src="/tree\.js\?v=\w+" defer(?: onerror="[^"]*")?></script>\n|<script>document\.documentElement\.classList\.add\(.ch-js.\)</script>\n', "", h)
            up, kids = t.chain(i), t.down[i]
            if up or kids:
                top = ""
                if up:
                    kd = t.up[i]["kind"]
                    ends = up[-1].endswith("-ocmcm") or up[-1] in MINISTRY or "Ministry" in t.D.names(t.o[up[-1]], "en")[0]
                    lab = (T(lang, "Answers to", "सम्बद्ध मन्त्रालय" if ends else "सम्बद्ध निकाय") if kd == "body" else T(lang, "Province government", "प्रदेश सरकार") if kd == "ministry" else T(lang, "Works under", "कसको मातहत"))
                    top += f'<p class="tr-up{" with" if i in where else ""}"><span>{lab}</span>' + '<i aria-hidden="true">›</i>'.join(step(x) for x in up) + "</p>"
                many = lambda xs: sorted(xs, key=lambda x: (-t.n_offices(x["id"]), bool(t.o[x["id"]].get("x"))))
                mins = [x for x in kids if x["kind"] == "ministry"]
                mis = sorted((x for x in kids if x["kind"] == "mission"), key=lambda x: nm(x["id"]))
                deps = many(x for x in kids if x["kind"] == "department" or x["kind"] == "office" and t.down[x["id"]])
                bodies = many(x for x in kids if x["kind"] == "body")
                offs = [x for x in kids if x["kind"] == "office" and x not in deps]
                sec = ""
                if kids:
                    of_province = i.split("-")[0] in PROVINCE and "-" in i
                    only = bool(offs) and not (mins or deps or bodies or mis)
                    title = T(lang, f"{q(len(offs))} offices under the {nm(i)}", f"{nm(i)} मातहतका {q(len(offs))} कार्यालय") if only else T(lang, f"Under the {nm(i)}" if not nm(i).startswith("Office") else "Under this office", f"{nm(i)} मातहत")
                    if bodies and not (mins or deps or offs or mis):
                        title = T(lang, f"Bodies that answer to the {nm(i)}", f"{nm(i)}सँग सम्बद्ध निकाय")
                    sec = f'<section class="tr"><h2>{esc(title)}</h2>'

                    def small(x):
                        c = t.n_offices(x["id"])
                        return T(lang, f"{q(c)} office" + "s" * (c > 1), f"{q(c)} कार्यालय") if c else ""

                    def block(xs, head):
                        """Cards on one line, as on a chart; the ones with only a name follow as a short list."""
                        a = [x for x in xs if not t.o[x["id"]].get("x") or t.down[x["id"]] or x["kind"] in ("department", "ministry")]
                        z = [x for x in xs if x not in a]
                        r = f"<h3>{head}</h3>" if head else ""
                        if a:
                            r += '<ul class="tr-k tr-dep">' + "".join(card(x["id"], small(x)) for x in a) + "</ul>"
                        if z:
                            r += (f'<p class="tr-n">{T(lang, "Also", "यी पनि")}</p>' if a else "") + '<ul class="tr-g">' + "".join(f"<li>{step(x['id']) if t.o[x['id']]['w'] else esc(nm(x['id']))}</li>" for x in z) + "</ul>"
                        return r
                    if mins:
                        sec += block(mins, T(lang, "Ministries", "मन्त्रालय"))
                    if deps:
                        sec += block(deps, T(lang, "Directorates and centres", "निर्देशनालय र केन्द्र") if of_province else T(lang, "Departments and central offices", "विभाग र केन्द्रीय कार्यालय"))
                    if offs:
                        withd = [x for x in offs if t.o[x["id"]].get("d")]
                        lists = withd if len(withd) >= 9 else []
                        plain = [x for x in offs if x not in lists]
                        if lists:
                            by = collections.OrderedDict((p[0], []) for p in D.pv)
                            for x in lists:
                                by.setdefault(t.o[x["id"]].get("p", ""), []).append(x["id"])
                            for p, xs in by.items():
                                if xs:
                                    xs.sort(key=lambda y: (bool(t.o[y].get("x")), dn(t.o[y]["d"]), nm(y)))
                                    sec += f'<h3>{esc(D.pname(p, lang))} <small>{q(len(xs))}</small></h3><ul class="tr-k">' + "".join(card(y, dn(t.o[y]["d"])) for y in xs) + "</ul>"
                        if plain:
                            if not only:
                                sec += f'<h3>{T(lang, "Other offices", "अन्य कार्यालय") if lists else T(lang, "Its own offices", "आफ्नै कार्यालय")}</h3>'
                            elif lists:
                                sec += f'<h3>{T(lang, "More offices", "थप कार्यालय")}</h3>'
                            sec += '<ul class="tr-k">' + "".join(card(x["id"], dn(t.o[x["id"]]["d"]) if t.o[x["id"]].get("d") else "") for x in plain) + "</ul>"
                    if mis:
                        sec += f'<h3>{T(lang, "Embassies, consulates and permanent missions", "दूतावास, महावाणिज्य दूतावास र स्थायी नियोग")}</h3><ul class="tr-k">' + "".join(card(x["id"]) for x in mis) + "</ul>"
                    if bodies:
                        sec += block(bodies, "" if title.startswith("Bodies") or title.endswith("सम्बद्ध निकाय") else T(lang, "Funds, boards, companies and other bodies", "कोष, बोर्ड, कम्पनी र अन्य निकाय"))
                    sec += '</section><div class="tr-foot">'
                    if any(t.o[x].get("x") for x in t.under(i)):
                        sec += f'<p class="tr-src">{T(lang, "Some offices named on the official lists have no page here yet.", "आधिकारिक सूचीका केही कार्यालयको पृष्ठ यहाँ आउन बाँकी छ।")}</p>'
                    sec += source(kids) + f'<p class="tr-all-l"><a href="{base}structure">{T(lang, "See the whole structure of the government", "सरकारको पूरै संरचना हेर्नुहोस्")}</a></p></div>'
                    if i in where:
                        sec = chart(*where[i]) + sec
                area = ""
                if t.area.get(i):
                    s = t.area_src[t.up[i]["parent"]]
                    area = (f'<section class="tr tr-ar"><h2>{T(lang, "Districts it covers", "कार्यक्षेत्रका जिल्ला")}</h2><p>' + ", ".join(f'<a href="{base}districts/{d}">{esc(dn(d))}</a>' for d in t.area[i])
                            + f'</p><p class="tr-src">{T(lang, "Whole or in part", "पूरा वा केही भाग")}. {T(lang, "Official table", "आधिकारिक तालिका")}: <a href="{esc(s["source"])}" rel="noopener">{esc(host(s["source"]))}</a>, {read_on(s)}</p></section>')
                h = h.replace('<article class="oc oc-page"', f'<!--tr-->{top}<!--/tr--><article class="oc oc-page"', 1)
                h = h.replace("</article>", f"</article><!--tr-->{sec}{area}<!--/tr-->" if sec or area else "</article>", 1)
                h = h.replace("</head>", f'<link rel="stylesheet" href="/tree.css?v={v["tree.css"]}">\n' + (scripts if i in where else "") + "</head>", 1)
                n += 1

            # the same for search engines
            def ld(mm):
                d = json.loads(mm[1])
                g = next((x for x in d.get("@graph", [d]) if x["@type"] == "GovernmentOffice"), None)
                if g:
                    g.pop("parentOrganization", None)
                    if up:
                        g["parentOrganization"] = {"@type": "GovernmentOffice", "name": nm(up[-1]), **({} if t.o[up[-1]].get("x") else {"@id": f"https://govtechnepal.com{base}o/{up[-1]}#office"})}
                return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>"
            h = re.sub(r'<script type="application/ld\+json">(.*?)</script>', ld, h, count=1, flags=re.S)
            if h != h0:
                write(f, h)
        structure(t, D, H, lang, v, tops, chart(""), scripts)
        f = folder(lang) / "offices.html"  # the list of kinds of offices leads there too
        h = re.sub(r"<!--tr-->.*?<!--/tr-->", "", read(f), flags=re.S)
        write(f, h.replace('<ul class="lk lk-k">', f'<!--tr--><p class="op-more"><a class="btn line" href="{base}structure">{T(lang, "By ministry and province", "मन्त्रालय र प्रदेशअनुसार")}</a></p><!--/tr--><ul class="lk lk-k">', 1))
    return n


def branches(t, D):
    """The branches of the chart (ministries, provinces, independent bodies), and for each office with offices below it the branch and its place there."""
    tops = {o["i"]: ("f", [D.names(o, "en")[0], D.names(o, "ne")[0]]) for o in D.off if o["c"] == "federal" and (o["i"] == "opmcm" or "Ministry" in o["n"][0])}
    for p in D.pv:
        tops[next(o["i"] for o in D.off if o["i"].endswith("-ocmcm") and o.get("p") == p[0])] = ("p", [p[1], p[2]])
    for i in ("ecn", "psc", "ciaa", "nhrc", "attorney-general", "nrb"):
        if t.down[i]:
            tops[i] = ("i", [D.names(t.o[i], "en")[0], D.names(t.o[i], "ne")[0]])
    where = {}
    for i in list(t.down):
        if t.down[i] and not t.o[i].get("x"):
            way = t.chain(i) + [i]
            if way[0] in tops:
                where[i] = (way[0], ".".join(way[1:]))
    return tops, where


def structure(t, D, H, lang, v, tops, box, scripts):
    """/structure: the ministries, the provinces and the independent bodies on one page, each leading to its own offices."""
    T, num, esc, B, folder, read, write = (H[k] for k in ("T", "num", "esc", "B", "folder", "read", "write"))
    base, q, nm = B[lang], (lambda x: num(x, lang)), (lambda i: D.names(t.o[i], lang)[0])

    def small(i):
        return said(t.numbers(i, True), lang, q)

    def cards(xs, cut_name=lambda x: x):
        return '<ul class="tr-k tr-dep">' + "".join(f'<li><a class="tr-c" href="{base}o/{i}"><b>{esc(cut_name(nm(i)))}</b><small>{esc(small(i))}</small></a></li>' for i in xs) + "</ul>"
    fed, free = ([i for i, x in tops.items() if x[0] == g] for g in "fi")
    pv = {t.o[i]["p"]: i for i, x in tops.items() if x[0] == "p"}
    prov = ('<ul class="tr-k tr-dep">' + "".join(f'<li><a class="tr-c" href="{base}o/{i}"><b>{esc(D.pname(p, lang))}</b><small>{esc(small(i))}</small></a></li>' for p, i in pv.items()) + "</ul>")
    total = len({i for i in t.up if i not in t.same})
    h1 = T(lang, "Structure of the government", "सरकारको संरचना")
    lead = T(lang, f"Pick a ministry to see its departments, then its offices in your district. {q(total)} offices are linked to the office above them.", f"मन्त्रालय छान्नुहोस्, त्यसपछि विभाग र आफ्नो जिल्लाको कार्यालय हेर्नुहोस्। {q(total)} कार्यालय आफूमाथिको निकायसँग जोडिएका छन्।")
    desc = T(lang, f"The ministries of Nepal with their departments and district offices, and the {q(7)} provinces with their ministries: which office works under which, read at official sources.", f"नेपालका मन्त्रालय, तिनका विभाग र जिल्लाका कार्यालय, र {q(7)} प्रदेशका मन्त्रालय: कुन कार्यालय कसको मातहत छ, आधिकारिक स्रोतमा पढिएको।")
    trail = [(H["home_name"](lang), base), (h1, base + "structure")]
    main = (f'<div class="wrap op pl">{H["crumbs_html"](trail[:1] + [(h1, "")])}<h1>{esc(h1)}</h1><p class="pl-lead">{esc(lead)}</p>'
            f'{box}<section class="tr"><h2>{T(lang, "Federal government", "संघ सरकार")}</h2>{cards(fed)}</section>'
            f'<section class="tr"><h2>{T(lang, "Provinces", "प्रदेश सरकार")}</h2>{prov}</section>'
            f'<section class="tr"><h2>{T(lang, "Independent bodies with offices in the districts", "जिल्लामा कार्यालय भएका स्वतन्त्र निकाय")}</h2>{cards(free)}</section>'
            f'<p class="pl-note">{T(lang, "Each link between two offices was read at an official source, named on the office page. Local levels are governments of their own and stand under no ministry.", "दुई कार्यालयबीचको सम्बन्ध आधिकारिक स्रोतमा पढिएको हो; स्रोत कार्यालयकै पृष्ठमा छ। स्थानीय तह आफैँ सरकार हुन्, कुनै मन्त्रालयमातहत पर्दैनन्।")}</p></div>')
    items = [(nm(i), f"{base}o/{i}") for i in fed + list(pv.values()) + free]
    graph = [H["web_page"](base + "structure", h1, desc, lang, kind="CollectionPage", mainEntity={"@type": "ItemList", "numberOfItems": len(items), "itemListElement": [{"@type": "ListItem", "position": n + 1, "url": H["LIVE"] + u, "name": x} for n, (x, u) in enumerate(items)]}), H["crumbs_ld"](trail)]
    H["shell"](lang, "structure", H["brand"](T(lang, "Structure of Nepal's government: ministries and offices", "नेपाल सरकारको संरचना: मन्त्रालय, विभाग र कार्यालय"), lang), H["cut"](desc), main, graph)
    f = folder(lang) / "structure.html"
    write(f, read(f).replace("</head>", f'<link rel="stylesheet" href="/tree.css?v={v["tree.css"]}">\n{scripts}</head>', 1))
