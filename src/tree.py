"""Which office works under which, on the office pages. seo.py calls apply() after the pages are made.

It also makes /structure, one page with the ministries and the provinces.

Data: src/home/data/office-links.json, written by scripts/build_links.py of the "office links" set. Every relation there has its
official source and the day it was read. On /o/<id> (both languages) this adds
  - above the card: the line up, from the ministry to the office;
  - under the card: the offices under it. A ministry shows its departments as cards; an office with many offices under it opens
    by district or province, with a map. Without scripts the same offices stand as plain lists.
It also writes assets/tree/map.json (district outlines) and assets/tree/<id>.json (a ministry's offices in the districts).
Running it twice changes nothing more.
"""
import collections
import hashlib
import json
import re

PROVINCE = {"koshi", "madhesh", "bagmati", "gandaki", "lumbini", "karnali", "sudurpashchim"}
ONE = {"ministries": "ministry", "bodies": "body", "missions abroad": "mission abroad", "directorates and centres": "directorate"}
PICK = 9  # from this many offices with a district the page asks for a district or province first
sha = lambda b: hashlib.sha256(b).hexdigest()[:8]


class Tree:
    """Offices are nodes. One that official pages name but the directory does not have yet is a node of its own (id x-..., "x": 1)."""

    def __init__(self, root, D):
        self.D = D
        self.raw = json.loads((root / "src/home/data/office-links.json").read_text(encoding="utf-8"))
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

    def chain(self, i):
        out = []
        while i in self.up:
            i = self.up[i]["parent"]
            out.insert(0, i)
        return out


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
    # the offices in the districts of a ministry, for its page's picker
    made = {"map.json"}
    far = {}
    for i in {t.up[x]["parent"] for x in t.up}:
        rows = sorted((x for x in t.under(i) if t.o[x].get("d") and t.up[x]["kind"] == "office" and not t.down[x]), key=lambda x: bool(t.o[x].get("x")))
        if i.startswith("x-") or sum(t.up[x]["parent"] != i for x in rows) < PICK:
            continue
        ps = sorted({t.up[x]["parent"] for x in rows} - {i})
        sv = {}
        for p in ps:
            for d, xs in t.serves.get(p, {}).items():
                sv.setdefault(d, []).extend(xs)
        b = json.dumps({"p": {p: [t.D.names(t.o[p], "en")[0], t.D.names(t.o[p], "ne")[0]] for p in ps},
                        "o": [[x if not t.o[x].get("x") else "", D.names(t.o[x], "en")[0], D.names(t.o[x], "ne")[0], t.o[x]["d"], t.o[x].get("p", ""), t.up[x]["parent"] if t.up[x]["parent"] != i else ""]
                              + ([t.o[x]["w"]] if t.o[x].get("x") else []) for x in rows], "s": sv}, ensure_ascii=False, separators=(",", ":"))
        (out / f"{i}.json").write_text(b, encoding="utf-8")
        made.add(f"{i}.json")
        far[i] = (f"/assets/tree/{i}.json?v={sha(b.encode())}", rows)
    for f in out.glob("*.json"):
        if f.name not in made:
            f.unlink()

    n = 0
    for lang in ("en", "ne"):
        base = B[lang]
        k = 0 if lang == "en" else 1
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

        def picker(places, serves, src):
            """The step that asks for the district: a select, the map (drawn by tree.js) and the provinces with their counts."""
            pv = collections.Counter(p for _, p in places)
            one = len([p for p in D.pv if pv[p[0]]]) == 1  # a province's own offices: only its districts
            ps = [(a, p) for a, p in enumerate(D.pv) if pv[p[0]] or not one]
            opts = "".join(f'<optgroup label="{esc(p[1 + k])}" data-pv="{p[0]}">' + "".join(f'<option value="{s}">{esc(x[1 + k])}</option>' for s, x in sorted(D.d.items(), key=lambda y: y[1][1 + k]) if x[3] == a) + "</optgroup>" for a, p in ps)
            tiles = "".join(f'<button type="button" data-pv="{p[0]}"{"" if pv[p[0]] else " disabled"}><b>{esc(p[1 + k])}</b><small>{q(pv[p[0]])}</small></button>' for _, p in ps)
            has = sorted({d for d, _ in places if d})
            return (f'<div class="tr-pick" hidden{" data-one" if one else ""} data-has="{" ".join(has)}"{f""" data-src="{src}" """.rstrip() if src else ""} data-map="/assets/tree/map.json?v={mapv}">'
                    f'<div class="tr-l"><label class="tr-lab"><span>{T(lang, "Your district", "तपाईंको जिल्ला")}</span><select data-d-sel><option value="">{T(lang, "Pick a district", "जिल्ला छान्नुहोस्")}</option>{opts}</select></label>'
                    f'<p class="tr-or">{T(lang, "or the whole province", "वा पूरै प्रदेश") if one else T(lang, "or a province", "वा प्रदेश")}</p><div class="tr-pv">{tiles}</div></div>'
                    f'<div class="tr-map" data-tr-map></div></div>'
                    f'<div class="tr-out" data-tr-out aria-live="polite" hidden></div>')

        for o in D.off:
            i = o["i"]
            f = folder(lang) / "o" / f"{i}.html"
            h = read(f)
            h0 = h
            h = re.sub(r'<!--tr-->.*?<!--/tr-->', "", h, flags=re.S)
            h = re.sub(r'<link rel="stylesheet" href="/tree\.css\?v=\w+">\n|<script src="/tree\.js\?v=\w+" defer></script>\n', "", h)
            up, kids = t.chain(i), t.down[i]
            if up or kids:
                top = ""
                if up:
                    kd = t.up[i]["kind"]
                    ends = up[-1].endswith("-ocmcm") or up[-1] in MINISTRY or "Ministry" in t.D.names(t.o[up[-1]], "en")[0]
                    lab = (T(lang, "Answers to", "सम्बद्ध मन्त्रालय" if ends else "सम्बद्ध निकाय") if kd == "body" else T(lang, "Province government", "प्रदेश सरकार") if kd == "ministry" else T(lang, "Works under", "कसको मातहत"))
                    top += f'<p class="tr-up"><span>{lab}</span>' + '<i aria-hidden="true">›</i>'.join(step(x) for x in up) + "</p>"
                many = lambda xs: sorted(xs, key=lambda x: (-t.n_offices(x["id"]), bool(t.o[x["id"]].get("x"))))
                mins = [x for x in kids if x["kind"] == "ministry"]
                mis = sorted((x for x in kids if x["kind"] == "mission"), key=lambda x: nm(x["id"]))
                deps = many(x for x in kids if x["kind"] == "department" or x["kind"] == "office" and t.down[x["id"]])
                bodies = many(x for x in kids if x["kind"] == "body")
                offs = [x for x in kids if x["kind"] == "office" and x not in deps]
                sec = ""
                if kids:
                    of_province = i.split("-")[0] in PROVINCE and "-" in i
                    rest = t.n_offices(i) - len(mins) - len(deps) - len(bodies) - len(mis)
                    n_ = lambda c, e, n: T(lang, f"{q(c)} {e if c > 1 else ONE.get(e, e[:-1])}", f"{q(c)} {n}")
                    go = [x for x in (n_(len(mins), "ministries", "मन्त्रालय") if mins else "",
                                      (n_(len(deps), "directorates and centres", "निर्देशनालय र केन्द्र") if of_province else n_(len(deps), "departments", "विभाग")) if deps else "",
                                      n_(rest, "offices", "कार्यालय") if rest > 0 else "", n_(len(mis), "missions abroad", "विदेशस्थित नियोग") if mis else "",
                                      n_(len(bodies), "bodies", "निकाय") if bodies else "") if x]
                    top += f'<p class="tr-go"><button type="button" data-tr-go hidden>{", ".join(go[:3])}</button></p>'
                    only = bool(offs) and not (mins or deps or bodies or mis)
                    title = T(lang, f"{q(len(offs))} offices under the {nm(i)}", f"{nm(i)} मातहतका {q(len(offs))} कार्यालय") if only else T(lang, f"Under the {nm(i)}" if not nm(i).startswith("Office") else "Under this office", f"{nm(i)} मातहत")
                    if bodies and not (mins or deps or offs or mis):
                        title = T(lang, f"Bodies that answer to the {nm(i)}", f"{nm(i)}सँग सम्बद्ध निकाय")
                    sec = f'<section class="tr" data-tr="{i}"><h2>{esc(title)}</h2>'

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
                    if i in far:
                        src, rows = far[i]
                        sec += f'<h3>{T(lang, "Find its offices by district", "जिल्लाअनुसार कार्यालय")}</h3>' + picker([(t.o[x]["d"], t.o[x].get("p", "")) for x in rows], None, src)
                    if offs:
                        withd = [x for x in offs if t.o[x["id"]].get("d")]
                        pick_here = i not in far and len(withd) >= PICK
                        lists = withd if pick_here or i in far and len(withd) >= PICK else []
                        plain = [x for x in offs if x not in lists]
                        if pick_here:
                            sec += (f'<h3>{T(lang, "Its own offices", "आफ्नै कार्यालय")}</h3>' if not only else "") + picker([(t.o[x["id"]]["d"], t.o[x["id"]].get("p", "")) for x in withd], None, "")
                            sv = {d: xs for d, xs in t.serves.get(i, {}).items()}
                            if sv:
                                sec += '<script type="application/json" data-tr-s>' + json.dumps(sv, separators=(",", ":")) + "</script>"
                        if lists:
                            by = collections.OrderedDict((p[0], []) for p in D.pv)
                            for x in lists:
                                by.setdefault(t.o[x["id"]].get("p", ""), []).append(x["id"])
                            sec += '<div class="tr-all">'
                            for p, xs in by.items():
                                if xs:
                                    xs.sort(key=lambda y: (bool(t.o[y].get("x")), dn(t.o[y]["d"]), nm(y)))
                                    sec += f'<div data-pv="{p}"><h3>{esc(D.pname(p, lang))} <small>{q(len(xs))}</small></h3><ul class="tr-k">' + "".join(card(y, dn(t.o[y]["d"])) for y in xs) + "</ul></div>"
                            sec += "</div>"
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
                    if any(t.o[x].get("x") for x in t.under(i)):
                        sec += f'<p class="tr-src">{T(lang, "Some offices named on the official lists have no page here yet.", "आधिकारिक सूचीका केही कार्यालयको पृष्ठ यहाँ आउन बाँकी छ।")}</p>'
                    sec += source(kids) + f'<p class="tr-all-l"><a href="{base}structure">{T(lang, "See the whole structure of the government", "सरकारको पूरै संरचना हेर्नुहोस्")}</a></p></section>'
                area = ""
                if t.area.get(i):
                    s = t.area_src[t.up[i]["parent"]]
                    area = (f'<section class="tr tr-ar"><h2>{T(lang, "Districts it covers", "कार्यक्षेत्रका जिल्ला")}</h2><p>' + ", ".join(f'<a href="{base}districts/{d}">{esc(dn(d))}</a>' for d in t.area[i])
                            + f'</p><p class="tr-src">{T(lang, "Whole or in part", "पूरा वा केही भाग")}. {T(lang, "Official table", "आधिकारिक तालिका")}: <a href="{esc(s["source"])}" rel="noopener">{esc(host(s["source"]))}</a>, {read_on(s)}</p></section>')
                h = h.replace('<article class="oc oc-page"', f'<!--tr-->{top}<!--/tr--><article class="oc oc-page"', 1)
                h = h.replace("</article>", f"</article><!--tr-->{sec}{area}<!--/tr-->" if sec or area else "</article>", 1)
                h = h.replace("</head>", f'<link rel="stylesheet" href="/tree.css?v={v["tree.css"]}">\n' + (f'<script src="/tree.js?v={v["tree.js"]}" defer></script>\n' if sec else "") + "</head>", 1)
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
        structure(t, D, H, lang, v)
        f = folder(lang) / "offices.html"  # the list of kinds of offices leads there too
        h = re.sub(r"<!--tr-->.*?<!--/tr-->", "", read(f), flags=re.S)
        write(f, h.replace('<ul class="lk lk-k">', f'<!--tr--><p class="op-more"><a class="btn line" href="{base}structure">{T(lang, "By ministry and province", "मन्त्रालय र प्रदेशअनुसार")}</a></p><!--/tr--><ul class="lk lk-k">', 1))
    return n


def structure(t, D, H, lang, v):
    """/structure: the ministries, the provinces and the independent bodies on one page, each leading to its own offices."""
    T, num, esc, B, folder, read, write = (H[k] for k in ("T", "num", "esc", "B", "folder", "read", "write"))
    base, q, nm = B[lang], (lambda x: num(x, lang)), (lambda i: D.names(t.o[i], lang)[0])

    def small(i):
        xs = t.down[i]
        c = collections.Counter(x["kind"] for x in xs)
        rest = t.n_offices(i) - sum(c[k] for k in ("ministry", "department", "body", "mission"))
        w = [(c["ministry"], "ministry", "ministries", "मन्त्रालय"), (c["department"], "department", "departments", "विभाग"), (rest, "office", "offices", "कार्यालय"), (c["mission"], "mission abroad", "missions abroad", "विदेशस्थित नियोग"), (c["body"], "body", "bodies", "निकाय")]
        return ", ".join([T(lang, f"{q(a)} {e if a == 1 else es}", f"{q(a)} {n}") for a, e, es, n in w if a > 0][:3])

    def cards(xs, cut_name=lambda x: x):
        return '<ul class="tr-k tr-dep">' + "".join(f'<li><a class="tr-c" href="{base}o/{i}"><b>{esc(cut_name(nm(i)))}</b><small>{esc(small(i))}</small></a></li>' for i in xs) + "</ul>"
    fed = [o["i"] for o in D.off if o["c"] == "federal" and (o["i"] == "opmcm" or "Ministry" in o["n"][0])]
    pv = {p[0]: next(o["i"] for o in D.off if o["i"].endswith("-ocmcm") and o.get("p") == p[0]) for p in D.pv}
    free = [i for i in ("ecn", "psc", "ciaa", "nhrc", "attorney-general", "nrb") if t.down[i]]
    prov = ('<ul class="tr-k tr-dep">' + "".join(f'<li><a class="tr-c" href="{base}o/{i}"><b>{esc(D.pname(p, lang))}</b><small>{esc(small(i))}</small></a></li>' for p, i in pv.items()) + "</ul>")
    total = len({i for i in t.up if i not in t.same})
    h1 = T(lang, "Structure of the government", "सरकारको संरचना")
    lead = T(lang, f"Pick a ministry to see its departments, then its offices in your district. {q(total)} offices are linked to the office above them.", f"मन्त्रालय छान्नुहोस्, त्यसपछि विभाग र आफ्नो जिल्लाको कार्यालय हेर्नुहोस्। {q(total)} कार्यालय आफूमाथिको निकायसँग जोडिएका छन्।")
    desc = T(lang, f"The ministries of Nepal with their departments and district offices, and the {q(7)} provinces with their ministries: which office works under which, read at official sources.", f"नेपालका मन्त्रालय, तिनका विभाग र जिल्लाका कार्यालय, र {q(7)} प्रदेशका मन्त्रालय: कुन कार्यालय कसको मातहत छ, आधिकारिक स्रोतमा पढिएको।")
    trail = [(H["home_name"](lang), base), (h1, base + "structure")]
    main = (f'<div class="wrap op pl">{H["crumbs_html"](trail[:1] + [(h1, "")])}<h1>{esc(h1)}</h1><p class="pl-lead">{esc(lead)}</p>'
            f'<section class="tr"><h2>{T(lang, "Federal government", "संघ सरकार")}</h2>{cards(fed)}</section>'
            f'<section class="tr"><h2>{T(lang, "Provinces", "प्रदेश सरकार")}</h2>{prov}</section>'
            f'<section class="tr"><h2>{T(lang, "Independent bodies with offices in the districts", "जिल्लामा कार्यालय भएका स्वतन्त्र निकाय")}</h2>{cards(free)}</section>'
            f'<p class="pl-note">{T(lang, "Each link between two offices was read at an official source, named on the office page. Local levels are governments of their own and stand under no ministry.", "दुई कार्यालयबीचको सम्बन्ध आधिकारिक स्रोतमा पढिएको हो; स्रोत कार्यालयकै पृष्ठमा छ। स्थानीय तह आफैँ सरकार हुन्, कुनै मन्त्रालयमातहत पर्दैनन्।")}</p></div>')
    items = [(nm(i), f"{base}o/{i}") for i in fed + list(pv.values()) + free]
    graph = [H["web_page"](base + "structure", h1, desc, lang, kind="CollectionPage", mainEntity={"@type": "ItemList", "numberOfItems": len(items), "itemListElement": [{"@type": "ListItem", "position": n + 1, "url": H["LIVE"] + u, "name": x} for n, (x, u) in enumerate(items)]}), H["crumbs_ld"](trail)]
    H["shell"](lang, "structure", H["brand"](T(lang, "Structure of Nepal's government: ministries and offices", "नेपाल सरकारको संरचना: मन्त्रालय, विभाग र कार्यालय"), lang), H["cut"](desc), main, graph)
    f = folder(lang) / "structure.html"
    write(f, read(f).replace("</head>", f'<link rel="stylesheet" href="/tree.css?v={v["tree.css"]}">\n</head>', 1))
