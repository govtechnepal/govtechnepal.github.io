"""The policies pages: subjects, the map of connections, one page for each document.

data/policy_map.json is written by designs/govtech-nepal-homepage/data/research/policy-map/make_policy_map.py. `site` below is build.Site for one language.
  view(site, icon, asset_v)    the inside of policies.html: search and filters, twelve subjects, each with its law and main documents drawn as a family
  pages(site, ...)             policies/<subject>.html and policies/<document>.html, and policies/index.json, which the search reads
A line between two documents is drawn only for a row of `links`, and every row says where it was read. Styles: policies.css, script: policies.js."""
import html
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = json.loads(next(p for p in (HERE / "data" / "policy_map.json", HERE.parent / "data" / "policy_map.json") if p.exists()).read_text(encoding="utf-8"))
DOCS, LINKS, TOPICS, OUTSIDE = M["docs"], M["links"], M["topics"], M["outside"]
SLUGS = {i: d["slug"] for i, d in DOCS.items()}
TOP = {t["id"]: t for t in TOPICS}
e = lambda s: html.escape(str(s or ""), quote=True)
GROUP = {**dict.fromkeys(("in_force", "approved", "passed", "published"), "now"), **dict.fromkeys(("bill", "draft", "review", "progress", "announced"), "new"), **dict.fromkeys(("superseded", "lapsed"), "old")}
W = {
    "find": ("Search policies and laws", "नीति र कानून खोज्नुहोस्"), "ph": ("Name, short name or year: privacy, MDMS, 2078…", "नाम, छोटो नाम वा वर्ष: गोपनीयता, MDMS, २०७८…"),
    "f_topic": ("Subject", "विषय"), "f_stage": ("Status", "अवस्था"), "f_year": ("Year", "वर्ष"), "all_topic": ("All subjects", "सबै विषय"), "all_stage": ("Any status", "सबै अवस्था"), "all_year": ("Any year", "सबै वर्ष"),
    "g_now": ("In force or approved", "लागू वा स्वीकृत"), "g_new": ("Draft or planned", "मस्यौदा वा योजना"), "g_old": ("Replaced or lapsed", "पुरानो वा निष्क्रिय"),
    "n": ("{n} documents", "{n} दस्तावेज"), "n1": ("1 document", "१ दस्तावेज"), "clear": ("Clear", "हटाउनुहोस्"), "sound": ("Matched by sound.", "उच्चारण मिलाएर भेटिएको।"),
    "none": ("No document matches. Try one word of the name, or clear the filters.", "मिल्ने दस्तावेज भेटिएन। नामको एउटा शब्द लेख्नुहोस् वा छनोट हटाउनुहोस्।"),
    "none_sub": ("Not in this subject.", "यस विषयमा छैन।"), "else": ("Look in all subjects", "सबै विषयमा हेर्नुहोस्"),
    "open_topic": ("See all {n}", "सबै {n} हेर्नुहोस्"), "subjects": ("Subjects", "विषय"), "every": ("All subjects", "सबै विषय"),
    "fam_h": ("How they connect", "कुन कानूनबाट के बनेको"), "fam_p": ("A line leads from a law to what was made under it. Open any name to see the rest.", "रेखाले कानूनबाट त्यसअन्तर्गत बनेको दस्तावेजसम्म लैजान्छ। थप हेर्न नाममा थिच्नुहोस्।"),
    "rest_now": ("Also in use", "अरू लागू दस्तावेज"), "rest_new": ("Drafts and plans", "मस्यौदा र योजना"), "rest_agenda": ("Promised in the governance reform plans", "शासकीय सुधारका प्रतिबद्धता"), "rest_consult": ("Earlier consultations", "पहिलेका परामर्श"), "rest_old": ("Replaced or lapsed", "पुराना वा निष्क्रिय"),
    "rest_now_p": ("Nothing we have read so far ties these to another law, so no line is drawn.", "अहिलेसम्म पढेको पाठले यिनलाई अर्को कानूनसँग जोडेको छैन, त्यसैले रेखा छैन।"),
    "chg": ("Changed {n} times", "{n} पटक संशोधन"), "chg1": ("Changed once", "एक पटक संशोधन"), "chg_last": ("last {d}", "पछिल्लो {d}"), "in_place": ("In place of {x}", "{x} को सट्टा"), "next": ("New version in draft", "नयाँ संस्करणको मस्यौदा"),
    "outside": ("Law, no page here yet", "कानून, यहाँ पृष्ठ छैन"),
    "up": ("Made under", "कुन कानूनअन्तर्गत"), "up_part": ("Part of", "यसको अंश"), "down": ("Made under this", "यसअन्तर्गत बनेका"), "down_part": ("Its parts", "यसका बुँदा"), "more": ("{n} more", "थप {n}"),
    "up_none": ("The text we read names no law it was made under.", "हामीले पढेको पाठमा कुन कानूनअन्तर्गत बनेको भन्ने खुलेको छैन।"), "up_unread": ("We have not opened its text yet, so the law behind it is not shown.", "यसको पाठ हामीले खोलेका छैनौँ, त्यसैले पछाडिको कानून देखाइएको छैन।"),
    "story": ("Before and after", "अघि र पछि"), "s_draft": ("Draft or consultation", "मस्यौदा वा परामर्श"), "s_before": ("Replaced by this", "यसले विस्थापित गरेको"), "s_after": ("Replaced by", "यसको सट्टा आएको"), "s_next": ("New version in draft", "नयाँ संस्करणको मस्यौदा"), "s_became": ("Followed by", "यसपछि आएको"), "s_of": ("New version of", "यसको नयाँ संस्करण"),
    "s_amends": ("Changes", "यसलाई संशोधन गर्छ"), "s_change": ("Change", "संशोधन"), "s_same": ("Same text", "उही पाठ"), "s_names": ("Also names", "यसमा उल्लेख"), "s_named": ("Named in", "यसलाई उल्लेख गर्ने"), "s_this": ("This document", "यो दस्तावेज"),
    "d_approved": ("Approved", "स्वीकृत"), "d_gazette": ("Published in the Gazette", "राजपत्रमा प्रकाशित"), "d_authenticated": ("Authenticated", "प्रमाणीकरण"), "d_in_force": ("In force", "लागू"), "d_issued": ("Issued", "जारी"), "dec": ("decision {n}", "निर्णय नं. {n}"),
    "nth": ("{o} change", "{o} संशोधन"), "changed_ad": ("changed {d}", "{d} मा संशोधन"),
    "r_stage": ("Status", "अवस्था"), "r_kind": ("Kind", "प्रकार"), "r_year": ("Year", "वर्ष"), "r_office": ("Office", "कार्यालय"), "r_lists": ("Listed by", "सूचीमा राख्ने"), "r_topic": ("Subject", "विषय"), "r_date": ("Date", "मिति"), "r_src": ("Source", "स्रोत"), "r_listed": ("Name on the official page", "आधिकारिक पृष्ठको नाम"),
    "proposes": ("What it proposes for technology", "प्रविधिका लागि यसका सुझाव"), "prop_src": ("From the official summary; page numbers are the printed ones.", "आधिकारिक सारांशबाट; पृष्ठ छापिएको नम्बर हो।"), "prop_go": ("Open the summary", "सारांश खोल्नुहोस्"), "page": ("p. {n}", "पृ. {n}"),
    "chg_bill": ("A bill proposes changes", "संशोधनको विधेयक आएको"), "listed_by": ("Listed by {o}", "{o}को सूचीमा"),
    "no_year": ("not shown on the page", "पृष्ठमा खुलाइएको छैन"), "tr_ne": ("The Nepali name is our translation.", "नेपाली नाम हाम्रो अनुवाद हो।"), "tr_en": ("The English name is our translation.", "अङ्ग्रेजी नाम हाम्रो अनुवाद हो।"), "listed_only": ("Named on an official list; its own text was not opened.", "आधिकारिक सूचीमा नाम भएको; आफ्नै पाठ खोलिएको छैन।"),
    "go": ("Open the official document", "आधिकारिक दस्तावेज खोल्नुहोस्"), "go_list": ("Open the official list", "आधिकारिक सूची खोल्नुहोस्"), "share": ("Share", "सेयर गर्नुहोस्"), "copied": ("Link copied", "लिङ्क कपी भयो"), "close": ("Close", "बन्द गर्नुहोस्"), "back": ("Back", "पछाडि"),
    "read": ("read {d}", "पढिएको {d}"), "how": ("The connections were read in the documents themselves or on the office's own page, on 28 and 29 December 2026.", "यी सम्बन्ध दस्तावेज वा कार्यालयकै पृष्ठमा २०२६ डिसेम्बर २८ र २९ मा पढिएका हुन्।"),
    "note": ("{n} documents and plans, each named on an official page. A connection is shown only where a document or an official page states it. The status is what the page showed on 28 or 29 December 2026; whether a plan was carried out was not checked.",
             "{n} दस्तावेज र योजना, सबै आधिकारिक पृष्ठमा नाम भएका। दस्तावेज वा आधिकारिक पृष्ठले भनेको सम्बन्ध मात्र देखाइएको छ। अवस्था २०२६ डिसेम्बर २८ वा २९ मा पृष्ठमा देखिएअनुसार हो; योजना पूरा भयो कि भएन भन्ने जाँचिएको छैन।"),
    "tell": ("Suggest a policy or law", "नीति वा कानून सुझाउनुहोस्"), "map_all": ("Policies and laws", "नीति र कानून"), "under_x": ("under {x}", "{x} अन्तर्गत"), "desc_t": ("{n} documents on {a}: which law each was made under, what replaced it, and its official page.", "{a}: {n} दस्तावेज, कुन कानूनबाट बनेको, के ले विस्थापित गर्‍यो र आधिकारिक पृष्ठ।"),
}
ORD_EN = ["", "1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th", "9th", "10th", "11th"]
ORD_NE = ["", "पहिलो", "दोस्रो", "तेस्रो", "चौथो", "पाँचौँ", "छैटौँ", "सातौँ", "आठौँ", "नवौँ", "दशौँ", "एघारौँ"]
KIND_NE = (("परिपत्र", "परिपत्र"), ("विधेयक", "विधेयक"), ("ऐन", "ऐन"), ("विनियमावली", "विनियमावली"), ("नियमावली", "नियमावली"), ("निर्देशिका", "निर्देशिका"), ("दिग्दर्शन", "दिग्दर्शन"), ("कार्यविधि", "कार्यविधि"), ("मापदण्ड", "मापदण्ड"), ("मार्गदर्शन", "मार्गदर्शन"))


class Pm:
    """The map for one language."""

    def __init__(self, site, icon, stages, tags):
        self.site, self.icon, self.L, self.ne = site, icon, site.L, site.lang == "ne"
        self.stages, self.tags = stages, tags
        reg = {x["id"]: x for x in site.reg}
        ent = {x["name"]: x for x in site.by.get("policies", [])}
        self.x = {}
        for i, d in DOCS.items():
            if d.get("entry"):
                self.x[i] = ent[d["entry"]]
            else:
                self.x[i] = reg[i]
        missing = set(reg) - set(DOCS)
        assert not missing, "documents of policies.json that policy_map.json does not place yet: " + ", ".join(sorted(missing))
        self.out, self.into = {}, {}
        for k in LINKS:
            self.out.setdefault(k["from"], []).append(k)
            self.into.setdefault(k["to"], []).append(k)

    # ---- small helpers
    def t(self, k):
        return W[k][self.L]

    def num(self, n):
        return self.site.num(n)

    def topic(self, t):
        return t["ne" if self.ne else "en"]

    def name(self, i):
        if i in OUTSIDE:
            return OUTSIDE[i]["ne" if self.ne else "en"]
        return DOCS[i]["name_ne"] if self.ne else DOCS[i]["name"]

    def alt(self, i):
        return DOCS[i]["name"] if self.ne else DOCS[i]["name_ne"]

    def stage(self, i):
        return DOCS[i].get("stage") or self.x[i].get("stage") or "in_force"

    def group(self, i):
        return GROUP[self.stage(i)]

    def kind(self, i):
        tag = self.x[i]["tag"]
        if not self.ne:
            return tag
        n = DOCS[i]["name_ne"]
        if tag in ("Bylaw", "Rules", "Regulation", "Directive", "Guideline", "Procedure"):
            best = max(((n.rfind(a), b) for a, b in KIND_NE), default=(-1, ""))
            if best[0] >= 0:
                return "विनियमावली" if best[1] == "नियमावली" and n[:best[0]].endswith("वि") else best[1]
        return self.tags.get(tag, tag)

    def bs(self, d):
        """A BS date of the data, 2078-03-29, as people write it."""
        s = d.replace("-", "/")
        return self.num(s) if self.ne else s + " BS"

    def ad(self, d):
        return self.site.date(d)

    def year(self, i, long=False):
        d = DOCS[i]
        if not d["bs"]:
            return ""
        if self.ne:
            return self.num(d["bs"])
        return f'{d["bs"]} ({d["ad"]})' if long else str(d["ad"])

    def when(self, i):
        d = DOCS[i]
        if not d.get("date"):
            return ""
        s = f'{self.t("d_" + d["date_kind"])} {self.bs(d["date"])}'
        return s + (", " + self.t("dec").format(n=self.num(d["decision"])) if d.get("decision") else "")

    def office(self, i):
        o = DOCS[i]["office"]
        return (o["ne"] if self.ne else o["en"]) if o else ""

    def office_line(self, i):
        """The office as it reads in a line: one that only lists the document is not shown as its maker."""
        o = self.office(i)
        return self.t("listed_by").format(o=o) if o and DOCS[i]["office"]["role"] == "lists" else o

    def note(self, k):
        return k["note_ne"] if self.ne else k["note"]

    def links(self, i, kind, into=False):
        return [k for k in (self.into if into else self.out).get(i, []) if k["kind"] == kind]

    def href(self, i, up):
        return f'{up}policies/{DOCS[i]["slug"]}.html'

    def lang_of(self, i):
        """The Nepali name of a document listed in English is ours; an English name on the Nepali page never stands first."""
        return ""

    def a(self, i, up, cls="", inner=None):
        if i in OUTSIDE:
            return f'<span class="{cls} out">{inner or e(self.name(i))}</span>'
        return f'<a class="{cls}" data-pm href="{self.href(i, up)}">{inner or e(self.name(i))}</a>'

    # ---- the family of a set of documents
    def side(self, i):
        """Documents that belong on another document's line, not on one of their own: changes, copies, drafts, replaced texts."""
        return bool(self.links(i, "amends") or self.links(i, "same") or [k for k in self.links(i, "draft_of")] or self.links(i, "next") or (self.group(i) == "old" and self.links(i, "replaces", True)))

    def forest(self, ids, order=None):
        """{parent: [children]} and the roots, for the documents of `ids` that name what they were made under, with the laws above them."""
        kids, roots, seen = {}, [], set()

        def climb(i):
            if i in seen:
                return
            seen.add(i)
            ups = [k for k in self.links(i, "under")] if i in DOCS else []
            if not ups:
                roots.append(i)
                return
            for k in ups[:1]:  # one place in the drawing; the document's own page names every law it rests on
                kids.setdefault(k["to"], []).append((i, k))
                climb(k["to"])
        for i in ids:
            if self.links(i, "under"):
                climb(i)
        roots = [r for r in dict.fromkeys(roots) if kids.get(r)]
        size = lambda r: sum(1 + size(c) for c, _ in kids.get(r, []))
        if order:  # the front page keeps the order the main documents are given in
            first = lambda r: min([order.index(r) if r in order else 99] + [first(c) for c, _ in kids.get(r, [])])
            roots.sort(key=first)
        else:
            roots.sort(key=lambda r: (r in OUTSIDE, -size(r)))
        for r in kids:
            kids[r].sort(key=lambda c: ({"Rules": 0, "Regulation": 0}.get(self.x[c[0]]["tag"], 1), 0 if kids.get(c[0]) else 1, {"now": 0, "new": 1, "old": 2}[self.group(c[0])], -(DOCS[c[0]]["bs"] or 0)))
        return kids, roots, seen

    def extra(self, i, up):
        """The small line under a name: how often it was changed, what it took the place of, a new version in draft."""
        d, out = DOCS[i], []
        ch = d.get("changes") or []
        every = self.links(i, "amends", True)
        am = [k for k in every if self.group(k["from"]) != "new"]  # a bill or a draft has changed nothing yet
        n = max(len(ch), len(am))
        if n:
            last = max((c["date"] for c in ch if c.get("date")), default="")
            newest = max(am, key=lambda k: DOCS[k["from"]]["bs"], default=None)
            if newest and DOCS[newest["from"]]["bs"] >= int((last or "0")[:4] or 0):
                txt = self.t("chg_last").format(d=self.year(newest["from"]))
            else:
                txt = self.t("chg_last").format(d=self.num(last[:4]) if self.ne else str(int(last[:4]) - 57)) if last else ""
            if len(ch) and len(am) > len([k for k in am if k.get("n")]):
                n = len(ch) + len([k for k in am if not k.get("n")])
            out.append((self.t("chg1") if n == 1 else self.t("chg").format(n=self.num(n))) + (", " + txt if txt else ""))
        if len(am) < len(every):
            out.append(self.t("chg_bill"))
        rep = self.links(i, "replaces")
        olds = [self.year(k["to"]) for k in rep if self.year(k["to"])]
        if d.get("before"):
            y = [m[0] for b in d["before"] for m in [re.findall(r"20\d\d", b["en"])] if m]
            olds += [self.num(v) if self.ne else str(int(v) - 57) for v in y]
        if olds:
            old = sorted(set(olds))[-1]
            if old != self.year(i):
                out.append(self.t("in_place").format(x=(old if self.ne else "the " + old + " text")))
        if self.links(i, "next", True):
            out.append(self.t("next"))
        return " · ".join(out)

    def node(self, i, k, up, root=False, small=False):
        """One name in the family: kind, year and section above it, the name, and what happened to it."""
        if i in OUTSIDE:
            return f'<span class="pm-n pm-law out"><b>{e(self.name(i))}</b><small>{self.t("outside")}</small></span>'
        g = self.group(i)
        bits = [self.kind(i), self.year(i)]
        if k and self.note(k):
            bits.append(self.note(k))
        if g != "now":
            bits.append(self.stages[self.stage(i)][self.L])
        ex = "" if small else self.extra(i, up)
        return (f'<a class="pm-n g-{g}{" pm-law" if root else ""}" data-pm href="{self.href(i, up)}"><small>{e(" · ".join(b for b in bits if b))}</small><b>{e(self.name(i))}</b>'
                + (f'<i>{e(ex)}</i>' if ex else "") + "</a>")

    def tree(self, ids, up, small=False):
        kids, roots, seen = self.forest(ids, ids if small else None)

        def branch(i, k, root):
            c = kids.get(i, [])
            return f'<li{" class=root" if root else ""}>{self.node(i, k, up, root, small)}' + (f'<ul>{"".join(branch(j, m, False) for j, m in c)}</ul>' if c else "") + "</li>"
        return "".join(f'<ul class="pm-t">{branch(r, None, True)}</ul>' for r in roots), seen

    def line(self, i, up):
        """One document as a line of a list."""
        g = self.group(i)
        o = self.office_line(i)
        meta = [self.kind(i), o]
        st = self.stages[self.stage(i)][self.L]
        if g != "now" and st != meta[0]:
            meta.insert(1, st)
        ex = self.extra(i, up)
        return (f'<li><a class="pm-l g-{g}" data-pm href="{self.href(i, up)}"><span class="y">{e(self.year(i)) or "&nbsp;"}</span><span class="t"><b>{e(self.name(i))}</b><small>{e(" · ".join(dict.fromkeys(m for m in meta if m)))}</small>'
                + (f'<i>{e(ex)}</i>' if ex else "") + "</span></a></li>")

    # ---- the search bar, the same on the front page and on a subject's page
    def bar(self, up, topic=""):
        t, ic = self.t, self.icon
        opt = lambda v, s, on=False: f'<option value="{e(v)}"{" selected" if on else ""}>{e(s)}</option>'
        ys = sorted({d["bs"] for d in DOCS.values() if d["bs"]}, reverse=True)
        cnt = {y: sum(d["bs"] == y for d in DOCS.values()) for y in ys}
        years = "".join(opt(y, f'{self.num(y)} ({self.num(cnt[y])})' if self.ne else f'{y} BS, {y - 57}/{str(y - 56)[2:]} ({cnt[y]})') for y in ys)
        sel = lambda k, first, rest: f'<label class="pm-f"><span>{t("f_" + k)}</span><select data-pf="{k}" autocomplete="off">{opt("", first)}{rest}</select></label>'
        return (f'<form class="pm-bar" data-pb role="search"><label class="sg-find">{ic("search")}<span class="sr">{t("find")}</span><input type="search" data-pq placeholder="{e(t("ph"))}" autocomplete="off" spellcheck="false" enterkeyhint="search"></label>'
                f'<div class="pm-fs">{sel("topic", t("all_topic"), "".join(opt(x["id"], self.topic(x), x["id"] == topic) for x in TOPICS))}'
                f'{sel("stage", t("all_stage"), "".join(opt(g, t("g_" + g)) for g in ("now", "new", "old")))}{sel("year", t("all_year"), years)}</div></form>')

    def root_attrs(self, up, topic=""):
        t = self.t
        data = {k: t(k) for k in ("n", "n1", "none", "none_sub", "else", "clear", "sound", "close", "back", "copied", "map_all")}
        data["g"] = {k: v[self.L] for k, v in self.stages.items()}
        data["grp"] = GROUP
        return f'data-pol data-topic="{topic}" data-up="{up}" data-ix="{up}policies/index.json?v={self.ix_v}" data-t="{e(json.dumps(data, ensure_ascii=False, separators=(",", ":")))}"'

    def results(self):
        return '<div class="pm-r" data-pr hidden><p class="pm-r-n" data-pn role="status"></p><ul class="pm-ls" data-pls></ul><p class="none" data-pnone hidden></p></div>'

    # ---- pages
    def front(self):
        """Every subject with its few main documents, drawn as families."""
        t, out = self.t, []
        for x in TOPICS:
            ids = [i for i in DOCS if DOCS[i]["topic"] == x["id"]]
            fam, seen = self.tree([i for i in x["main"]], "", True)
            rest = [i for i in x["main"] if i not in seen]
            lone = "".join(f"<li>{self.node(i, None, '', False, True)}</li>" for i in rest)
            href = f'policies/{x["id"]}.html'
            out.append(f'<section class="pm-s" id="s-{x["id"]}"><h2><a href="{href}">{e(self.topic(x))}</a></h2><p class="pm-s-p">{e(x["about_ne"] if self.ne else x["about"])}</p>'
                       f'<div class="pm-s-m">{fam}{f"""<ul class="pm-t pm-lone">{lone}</ul>""" if lone else ""}</div>'
                       f'<p class="pm-s-a"><a href="{href}">{t("open_topic").format(n=self.num(len(ids)))}{self.icon("arrow")}</a></p></section>')
        return f'<div data-pmap><div class="pm-jump">{self.side_nav("", "")}</div><div class="pm-g">{"".join(out)}</div></div>'

    def rest(self, ids, up):
        """The documents of a subject that no line leads to, in short lists: in use, drafts and plans, older ones."""
        t, out = self.t, []
        yr = lambda i: (-(DOCS[i]["bs"] or 0), self.name(i))
        agenda = [i for i in ids if i.startswith("governance-agenda-") and i not in ("governance-agenda-001", "governance-agenda-002")]
        new = [i for i in ids if self.group(i) == "new" and i not in agenda]
        early = [i for i in new if DOCS[i]["ad"] and DOCS[i]["ad"] < 2021 or not DOCS[i]["ad"]]
        now = [i for i in ids if self.group(i) == "now"]
        old = [i for i in ids if self.group(i) == "old"]
        new = [i for i in new if i not in early]

        def block(key, rows, fold=False, p=""):
            if not rows:
                return
            ul = f'<ul class="pm-ls pm-two">{"".join(self.line(i, up) for i in rows)}</ul>'
            h = f'{t(key)} <span class="n">{self.num(len(rows))}</span>'
            out.append(f'<details class="pm-d"><summary><h2>{h}</h2>{self.icon("chev", "i chev")}</summary>{ul}</details>' if fold else f'<section class="pm-x"><h2>{h}</h2>{f"<p>{p}</p>" if p else ""}{ul}</section>')
        block("rest_now", sorted(now, key=yr), p=t("rest_now_p") if now else "")
        block("rest_new", sorted(new, key=yr))
        block("rest_agenda", agenda)
        block("rest_consult", sorted(early, key=yr), True)
        block("rest_old", sorted(old, key=yr), True)
        return "".join(out)

    def side_nav(self, cur, up):
        n = {x["id"]: sum(d["topic"] == x["id"] for d in DOCS.values()) for x in TOPICS}
        li = "".join(f'<li><a href="{up}policies/{x["id"]}.html"{" aria-current=page" if x["id"] == cur else ""}><span>{e(self.topic(x))}</span><small>{self.num(n[x["id"]])}</small></a></li>' for x in TOPICS)
        return f'<nav class="pm-nav" aria-label="{self.t("subjects")}"><ul>{li}</ul></nav>'

    def topic_body(self, x, up="../"):
        t = self.t
        ids = [i for i in DOCS if DOCS[i]["topic"] == x["id"]]
        own = [i for i in ids if not self.side(i)]
        fam, seen = self.tree(own, up)
        # a document that only replaces, changes or copies one shown above is named on that document's own page
        shown = lambda i: any(k["to"] in seen or k["to"] in own for kd in ("amends", "same", "draft_of", "next") for k in self.links(i, kd)) or any(k["from"] in seen or k["from"] in own for k in self.links(i, "replaces", True))
        rest = [i for i in ids if i not in seen and not (self.side(i) and shown(i))]
        head = f'<section class="pm-x pm-fam"><h2>{t("fam_h")}</h2><p>{t("fam_p")}</p><div class="pm-ts">{fam}</div></section>' if fam else ""
        return head + self.rest(rest, up)

    # ---- one document
    def story(self, i, up):
        """What came before and after, oldest first: [(sort key, when, label, text, link)]."""
        t, d, rows = self.t, DOCS[i], []
        y = lambda j: DOCS[j]["bs"] or 0

        def add(key, when, label, j=None, text=None, note="", cls=""):
            nm = self.a(j, up) if j else (f"<span>{e(text)}</span>" if text else "")
            rows.append((key, f'<li class="{cls}"><span class="w">{e(when)}</span><span class="b"><small>{e(label)}{(" · " + e(note)) if note else ""}</small>{nm}</span></li>'))
        me = float(y(i) or 0) + (.5 if not d.get("date") else (int(d["date"][5:7]) * 31 + int(d["date"][8:])) / 400)
        if d.get("date"):
            me = int(d["date"][:4]) + (int(d["date"][5:7]) * 31 + int(d["date"][8:])) / 400
        for k in self.links(i, "draft_of", True):
            j = k["from"]
            add(min(y(j) or me - 1, me - .01), self.year(j), t("s_draft"), j)
        for b in d.get("before", []):
            m = re.findall(r"20\d\d", b["en"])
            v = int(m[-1]) if m else 0
            add(min(v or me - 2, me - .02), (self.num(v) if self.ne else str(v - 57)) if v else "", t("s_before"), None, b["ne"] if self.ne else b["en"])
        for k in self.links(i, "replaces"):
            add(min(y(k["to"]) or me - 1, me - .015), self.year(k["to"]), t("s_before"), k["to"], None, self.note(k))
        for k in self.links(i, "amends"):
            add(me - .005, self.year(k["to"]), t("s_amends"), k["to"], None, self.note(k))
        for k in self.links(i, "next"):
            add(me - .005, self.year(k["to"]), t("s_of"), k["to"])
        n0 = len(rows)
        add(me, self.year(i), t("s_this"), None, self.when(i) or self.stages[self.stage(i)][self.L], "", "me")
        done = set()
        byn = {k.get("n"): k for k in self.links(i, "amends", True) if k.get("n")}
        for c in d.get("changes", []):
            o = (ORD_NE if self.ne else ORD_EN)[c["n"]] if c["n"] else ""
            lab = t("nth").format(o=o) if o else t("s_change")
            wh = self.bs(c["date"]).replace(" BS", "") if c.get("date") else self.ad(c["ad"]) if c.get("ad") else ""
            v = int(c["date"][:4]) + int(c["date"][5:7]) / 13 if c.get("date") else 2083
            k = byn.get(c["n"])
            if k:
                done.add(k["from"])
            add(max(v, me + .001 * (c["n"] + 1)), wh, lab, k["from"] if k else None)
        for k in self.links(i, "amends", True):
            if k["from"] not in done:
                add(max(y(k["from"]) + .6, me + .02), self.year(k["from"]), t("s_change" if self.group(k["from"]) != "new" else "chg_bill"), k["from"], None, self.note(k) if self.group(k["from"]) != "new" else "")
        for k in self.links(i, "next", True):
            add(9990, self.year(k["from"]), t("s_next"), k["from"])
        for k in self.links(i, "draft_of"):
            add(9991, self.year(k["to"]), t("s_became"), k["to"])
        for k in self.links(i, "replaces", True):
            add(9992, self.year(k["from"]), t("s_after"), k["from"], None, self.note(k))
        if len(rows) == 1:
            return ""
        rows.sort(key=lambda r: r[0])
        return f'<section class="pm-doc-s"><h2>{t("story")}</h2><ol class="pm-st">{"".join(r[1] for r in rows)}</ol></section>'

    @staticmethod
    def beside(story, also, facts):
        """Two columns that fill: the story with the facts and the rest beside it, or the rest with the facts beside it."""
        if story:
            return f'<div>{story}</div><div>{facts}{also}</div>'
        return f'<div>{also}</div><div>{facts}</div>' if also else f'<div class="one">{facts}</div>'

    def card(self, i, up="../"):
        """The document: what it rests on above, itself, what was made under it below; its story and facts beside."""
        t, d, x, ic = self.t, DOCS[i], self.x[i], self.icon
        under, part = self.links(i, "under"), self.links(i, "part_of")
        top = ""
        if under or part:
            for k in under + part:
                lab = self.t("up" if k in under else "up_part") + (f" · {self.note(k)}" if self.note(k) else "")
                top += "<li>" + self.a(k["to"], up, "pm-c", f"<small>{e(lab)}</small><b>{e(self.name(k['to']))}</b>") + "</li>"
            top = f'<ul class="pm-up">{top}</ul>'
        kids = [k for k in self.links(i, "under", True) if not self.links(k["from"], "same")]
        parts = self.links(i, "part_of", True)
        rows = kids or parts
        low = ""
        if rows:
            rank = lambda k: ({"now": 0, "new": 1, "old": 2}[self.group(k["from"])], -(DOCS[k["from"]]["bs"] or 0), k["from"])
            rows = sorted(rows, key=rank) if kids else rows
            li = []
            for k in rows:
                j = k["from"]
                lab = " · ".join(v for v in (self.kind(j), self.year(j)) if v)
                li.append("<li>" + self.a(j, up, "pm-c g-" + self.group(j), f"<small>{e(lab)}</small><b>{e(self.name(j))}</b>") + "</li>")
            cut = 8
            low = (f'<section class="pm-down"><h2>{t("down") if kids else t("down_part")} <span class="n">{self.num(len(rows))}</span></h2><ul>{"".join(li[:cut])}</ul>'
                   + (f'<details><summary>{t("more").format(n=self.num(len(rows) - cut))}{ic("chev", "i chev")}</summary><ul>{"".join(li[cut:])}</ul></details>' if len(li) > cut else "") + "</section>")
        st, g = self.stage(i), self.group(i)
        second = self.alt(i)
        summ = x.get("summary_ne") if self.ne else (x.get("summary") or "")
        if not summ and not self.ne and x.get("detail"):
            first = re.split(r"(?<=[a-z0-9\)\"])\. (?=[A-Z])", x["detail"], maxsplit=1)[0].rstrip(".")
            summ = "" if re.match(r"(Listed|Enforcement date|Published|Marked|Named|First amendment listed|HoR|National Assembly|Version|NRB|Law Commission|Title)", first) or len(first) > 260 else first + "."
        if d.get("summary"):
            summ = d["summary_ne"] if self.ne else d["summary"]
        summ = re.sub(r"\s*The English (?:title|name) is our translation\.", "", summ or "")
        if self.ne:  # Nepali numerals, but for a number inside a Latin word such as 5G
            summ = re.sub(r"(?<![A-Za-z0-9])[0-9][0-9.,/-]*(?![A-Za-z0-9])", lambda m: self.num(m[0]), summ or "")
        url = d.get("text_url") or x["url"]
        listy = bool(x.get("listed_only")) and not d.get("text_url")
        acts = f'<a class="btn primary" href="{e(url)}" target="_blank" rel="noopener">{ic("ext")}{t("go_list") if listy else t("go")}</a><button type="button" class="btn line" data-pshare data-copied="{t("copied")}" hidden>{ic("share")}<span>{t("share")}</span></button>'
        o = d["office"]
        off = ""
        if o:
            nm = e(self.office(i))
            off = f'<a href="{up}o/{o["id"]}.html">{nm}</a>' if o["id"] else nm
        tp = TOP[d["topic"]]
        src = f'<a href="{e(x["src_url"])}" target="_blank" rel="noopener">{e(re.sub(r"^https?://(www[.])?", "", x["src_url"]).split("/")[0])}</a>, {t("read").format(d=self.site.date(x["read_on"]))}'
        rowsf = [("r_stage", f'<span><span class="pill stage sg-{st}">{e(self.stages[st][self.L])}</span></span>'), ("r_kind", e(self.kind(i))), ("r_year", e(self.year(i, True)) or f'<span class="oc-none">{t("no_year")}</span>')]
        if self.when(i):
            rowsf.append(("r_date", e(self.when(i))))
        if off:
            rowsf.append(("r_lists" if o["role"] == "lists" else "r_office", off))
        rowsf.append(("r_topic", f'<a href="{up}policies/{tp["id"]}.html">{e(self.topic(tp))}</a>'))
        if d.get("listed_as") and not self.ne and d["listed_as"].lower() != d["name"].lower():
            rowsf.append(("r_listed", e(d["listed_as"].replace("\u2014", "-"))))
        rowsf.append(("r_src", f"<span>{src}</span>"))
        dl = "".join(f"<div><dt>{t(a)}</dt><dd>{b}</dd></div>" for a, b in rowsf)
        same = "".join(f'<li><small>{e(self.note(k)) or t("s_same")}</small>{self.a(k["from"] if inn else k["to"], up)}</li>' for inn in (False, True) for k in self.links(i, "same", inn))
        names = "".join(f'<li>{self.a(k["to"], up)}</li>' for k in self.links(i, "names") if k["to"] not in {u["to"] for u in under})
        named = "".join(f'<li>{self.a(k["from"], up)}</li>' for k in self.links(i, "names", True))
        also = "".join(f'<section class="pm-doc-s"><h2>{t(a)}</h2><ul class="pm-al">{b}</ul></section>' for a, b in (("s_same", same), ("s_names", names), ("s_named", named)) if b)
        prop = ""
        if d.get("proposes"):
            li = "".join(f'<li><span>{e(v["ne"] if self.ne else v["en"])}</span> <small>{t("page").format(n=self.num(v["page"]) if self.ne else v["page"])}</small></li>' for v in d["proposes"]["items"])
            prop = f'<section class="pm-prop"><h2>{t("proposes")}</h2><p>{t("prop_src")} <a href="{e(d["proposes"]["url"])}" target="_blank" rel="noopener">{t("prop_go")}</a></p><ul>{li}</ul></section>'
        tr = []
        if self.ne and d["ne_ours"]:
            tr.append(t("tr_ne"))
        if not self.ne and x.get("translated") and not d.get("en_printed"):
            tr.append(t("tr_en"))
        if listy:
            tr.append(t("listed_only"))
        if not under and not part and self.x[i]["tag"] in ("Bylaw", "Rules", "Regulation", "Directive", "Guideline", "Procedure") and not self.links(i, "same") and not self.links(i, "amends"):
            tr.append(t("up_none") if d.get("read") else t("up_unread"))
        foot = f'<p class="pm-doc-n">{e(" ".join(tr))}</p>' if tr else ""
        return (f'<article class="pm-doc g-{g}" data-pcard data-topic="{tp["id"]}">{top}<div class="pm-me"><p class="pm-me-k"><span>{e(self.kind(i))}</span>{f"<span>{e(self.year(i, True))}</span>" if self.year(i) else ""}<span class="pill stage sg-{st}">{e(self.stages[st][self.L])}</span></p>'
                f'<h1>{e(self.name(i))}</h1>' + (f'<p class="alt" lang="{"en" if self.ne else "ne"}">{e(second)}</p>' if second and second != self.name(i) else "")
                + (f'<p class="sum">{e(summ)}</p>' if summ else "") + f'<div class="oc-acts">{acts}</div></div>{low}'
                f'{prop}<div class="pm-doc-b">{self.beside(self.story(i, up), also, f"""<section class="pm-doc-s facts"><dl class="oc-dl">{dl}</dl>{foot}</section>""")}</div></article>')

    def search_rows(self):
        """What the search and the filters read: one row for each document."""
        ti = {x["id"]: n for n, x in enumerate(TOPICS)}
        rows = []
        for i, d in DOCS.items():
            x = self.x[i]
            up = next(iter(self.links(i, "under")), None)
            words = " ".join(str(v or "") for v in (d["name"], d["name_ne"], d.get("listed_as"), x.get("name_ne"), d.get("short"), d.get("short_ne"), x["tag"], self.tags.get(x["tag"]), d["bs"] or "", d["ad"] or "", (d["office"] or {}).get("en"), (d["office"] or {}).get("ne"), TOP[d["topic"]]["en"], TOP[d["topic"]]["ne"], x.get("keywords"), d.get("kw")))
            words = " ".join(dict.fromkeys(re.sub(r"[.,;:()\"“”/\-]+", " ", words).lower().split()))
            meta = " · ".join(dict.fromkeys(v for v in (self.kind(i), self.office_line(i)) if v))
            rows.append([d["slug"], self.name(i), self.alt(i), d.get("short", ""), ti[d["topic"]], self.stage(i), d["bs"], self.year(i), meta, self.t("under_x").format(x=self.name(up["to"])) if up else "", words])
        return {"topics": [x["id"] for x in TOPICS], "rows": rows}


def _pm(site, icon, stages, tags):
    if not hasattr(site, "_pm"):
        import hashlib
        site._pm = p = Pm(site, icon, stages, tags)
        p.index = json.dumps(p.search_rows(), ensure_ascii=False, separators=(",", ":"))
        p.ix_v = hashlib.sha1(p.index.encode()).hexdigest()[:8]
    return site._pm


def tail(site, up, asset_v):
    return f'<noscript><style>.pm-bar{{display:none}}</style></noscript><script src="{up}{site.base}policies.js?v={asset_v("policies.js")}" defer></script>'


def view(site, icon, asset_v, stages, tags, head, extra, suggest):
    """policies.html. `head` is the page's own heading with a {BAR} mark, `extra` the common questions, `suggest` the address for a new entry."""
    p = _pm(site, icon, stages, tags)
    for i in DOCS:  # the site's own search leads to the document's page here
        d, x = DOCS[i], p.x[i]
        words = " ".join(str(v or "") for v in (d["name"], d["name_ne"], d.get("listed_as"), d.get("short"), d.get("short_ne"), x["tag"], tags.get(x["tag"]), d["bs"] or "", d["ad"] or "", x.get("keywords"), d.get("kw"), (d["office"] or {}).get("en"), (d["office"] or {}).get("ne"))).lower()
        site.index.append(["policies", p.name(i), " · ".join(v for v in (p.kind(i), stages[p.stage(i)][p.L]) if v), d["slug"], " ".join(dict.fromkeys(words.split()))])
    note = p.t("note").format(n=p.num(len(DOCS)))
    return site.view("policies", head.replace("{BAR}", p.bar("")) + f'<div class="wrap pb pol" {p.root_attrs("")}>{p.results()}{p.front()}'
                     f'<p class="sg-note">{icon("info")}<span>{e(note)}</span></p><p class="cta"><a class="btn line" href="{e(suggest)}" target="_blank" rel="noopener">{icon("plus")}{p.t("tell")}</a></p>{extra}{site.more("policies")}</div>') + tail(site, "", asset_v)


def deepen(doc):
    """A page written for the language's root, one folder down: every relative address gets ../ in front, the script's settings too."""
    up = lambda u: u if not u or re.match(r"(?:[a-z][a-z0-9+.-]*:|/|#|\?)", u, re.I) else "../" + (u[2:] if u.startswith("./") else u)
    parts = re.split(r"(<script\b[^>]*>.*?</script>)", doc, flags=re.S)
    for n, s in enumerate(parts):
        if n % 2 and "window.GTN=" in s:
            i = s.index("window.GTN=") + len("window.GTN=")
            T, k = json.JSONDecoder().raw_decode(s[i:])
            for v in T.get("pages", {}).values():
                v["u"] = up(v["u"])
            for key in ("data", "ask", "postal", "askIcon", "sw", "o"):
                if T.get(key):
                    T[key] = up(T[key])
            parts[n] = s[:i] + json.dumps(T, ensure_ascii=False).replace("</", "<\\/") + s[i + k:]
        elif n % 2:
            parts[n] = re.sub(r'(<script\b[^>]*\ssrc=")([^"]*)"', lambda m: m[1] + up(m[2]) + '"', s)
            parts[n] = re.sub(r'location\.replace\("([^"]*)"', lambda m: f'location.replace("{up(m[1])}"', parts[n])
        else:
            parts[n] = re.sub(r'(<(?!use\b)[a-zA-Z][^>]*?)>', lambda m: re.sub(r'(\s(?:href|src|action|data-assets|poster)=")([^"]*)"', lambda k: k[1] + e(up(html.unescape(k[2]))) + '"', m[0]), s)
    return "".join(parts)


def own_head(site, doc, name, title, desc, canon, crumb):
    """The page's own title, description, addresses and structured data in place of the list's."""
    old = re.search(r"<title>(.*?)</title>", doc, re.S).group(1)
    old_d = re.search(r'<meta name="description" content="([^"]*)">', doc).group(1)
    i = doc.index("<body")
    head, body = doc[:i], doc[i:]
    full = e(f'{title} · {site.s("title_site")}')
    head = head.replace(f"<title>{old}</title>", f"<title>{full}</title>").replace(f'content="{old}"', f'content="{full}"').replace(f'content="{old_d}"', f'content="{e(desc)}"')
    head = head.replace(f'{canon}policies.html"', f'{canon}policies/{name}"').replace(f'{canon}ne/policies.html"', f'{canon}ne/policies/{name}"')
    url = canon + ("" if site.lang == "en" else "ne/") + "policies"
    ld = {"@context": "https://schema.org", "@graph": [{"@type": "WebPage", "@id": f"{url}/{name}", "url": f"{url}/{name}", "name": title, "description": desc, "inLanguage": site.lang, "isPartOf": {"@id": canon + "#site"}, "dateModified": M["read_on"]},
          {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": n + 1, "name": a, "item": b} for n, (a, b) in enumerate(((site.s("nav_home"), canon + ("" if site.lang == "en" else "ne/")), (crumb, url + ".html"), (title, f"{url}/{name}")))]}]}
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>", head, count=1, flags=re.S)
    head = head.replace('location.replace("ne/policies.html"', f'location.replace("ne/policies/{name}"')
    other = "ne/policies.html" if site.lang == "en" else "../policies.html"
    body = body.replace(f'href="{other}', f'href="{other[:-5]}/{name}')
    return head + body


def pages(site, outdir, icon, asset_v, canon, live, stages, tags, app, art):
    """One page for each subject, with the site's full menu, and one for each document."""
    import hashlib
    p = _pm(site, icon, stages, tags)
    od = outdir / "policies"
    od.mkdir(exist_ok=True)
    keep = {"index.json"}
    (od / "index.json").write_text(p.index, encoding="utf-8")
    s = site.s
    crumb = p.t("map_all")
    for x in TOPICS:
        name = x["id"] + ".html"
        n = sum(d["topic"] == x["id"] for d in DOCS.values())
        title, about = p.topic(x), x["about_ne"] if p.ne else x["about"]
        head = (f'<header class="ph ph-t1"><div class="wrap ph-in"><div class="ph-t"><p class="crumbs"><a href="{site.link("home", cur="policies")}">{icon("home")}{s("nav_home")}</a><span aria-hidden="true">/</span><a href="policies.html">{crumb}</a></p>'
                f'<h1><span>{e(title)} <span class="count">{p.num(n)}</span></span></h1><p class="ph-blurb">{e(about)}</p>{p.bar("", x["id"])}</div></div></header>')
        body = f'<div class="wrap pb pol sub" {p.root_attrs("", x["id"])}>{p.results()}<div class="pm-cols" data-pmap>{p.side_nav(x["id"], "")}<div class="pm-main">{p.topic_body(x, "")}</div></div></div>'
        doc = site.shell("policies", [site.view("policies", head + body) + tail(site, "", asset_v)], False)
        doc = own_head(site, doc, name, title, p.t("desc_t").format(n=p.num(n), a=about if p.ne else about[0].lower() + about[1:]), canon, crumb)
        (od / name).write_text(deepen(doc), encoding="utf-8")
        keep.add(name)
    up, ab = "../", "../" + site.base
    v = lambda f: ("?v=" + asset_v(f)) if live else ""
    tv = "?v=" + hashlib.sha1((outdir / "o" / "t.js").read_bytes()).hexdigest()[:8]
    for i, d in DOCS.items():
        name = d["slug"] + ".html"
        title = f'{p.name(i)} · {s("title_site")}'
        up1 = next(iter(p.links(i, "under")), None)
        bits = [p.kind(i), p.year(i, True), stages[p.stage(i)][p.L], p.office_line(i)]
        desc = ", ".join(b for b in bits if b) + "." + (f' {p.t("up")}: {p.name(up1["to"])}.' if up1 else "") + " " + p.t("how")
        if p.ne:
            desc = desc.replace(".", "।")
        url_en, url_ne = f"{canon}policies/{name}", f"{canon}ne/policies/{name}"
        url = url_en if site.lang == "en" else url_ne
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "WebPage", "@id": url, "url": url, "name": p.name(i), "description": desc, "inLanguage": site.lang, "isPartOf": {"@id": canon + "#site"}, "dateModified": M["read_on"]},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": crumb, "item": canon + ("" if site.lang == "en" else "ne/") + "policies.html"},
                {"@type": "ListItem", "position": 2, "name": p.topic(TOP[d["topic"]]), "item": canon + ("" if site.lang == "en" else "ne/") + f'policies/{d["topic"]}.html'}, {"@type": "ListItem", "position": 3, "name": p.name(i), "item": url}]}]}
        ld = json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        other = ("../ne/policies/" if site.lang == "en" else "../../policies/") + name + (("?lang=" + site.other) if live else "")
        doc = f'''<!DOCTYPE html>
<html lang="{site.lang}">
<head>
<meta charset="utf-8">
{app.VIEWPORT}
{site.lang_js("../ne/policies/" + name)}<title>{e(title)}</title>
{site.social(title, desc, url, url_en, url_ne, site.og_img("policies"), "article") if live else '<meta name="robots" content="noindex">'}
<meta name="description" content="{e(desc)}">
{app.head()}
<link rel="icon" href="{ab}assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{ab}assets/apple-touch-icon.png">
<link rel="stylesheet" href="{ab}home.css{v("home.css")}">
{app.css(ab, v)}
<link rel="stylesheet" href="{ab}policies.css{v("policies.css")}">
<script type="application/ld+json">{ld}</script>
</head>
<body data-mode="multi" data-page="policy">
<a class="skip" href="#main">{s("skip")}</a>
<header class="top"><div class="wrap bar">
  <a class="brand" href="{up}" aria-label="GovTech Nepal"><img class="logo l-light" src="{ab}assets/logo-wide-colour.svg" width="156" height="36" alt="GovTech Nepal"><img class="logo l-dark" src="{ab}assets/logo-wide-reversed.svg" width="156" height="36" alt="" aria-hidden="true"></a>
  <div class="tools"><a class="home-btn" href="{up}" aria-label="{s("nav_home")}" title="{s("nav_home")}">{icon("home")}<span>{s("nav_home")}</span></a>
  <a class="lang" href="{other}" lang="{site.other}">{s("other_lang")}</a></div>
</div></header>
<main id="main"><div class="wrap op">
<p class="crumbs"><a href="{up}">{icon("home")}{s("nav_home")}</a><span aria-hidden="true">/</span><a href="{up}policies.html">{crumb}</a><span aria-hidden="true">/</span><a href="{up}policies/{d["topic"]}.html">{e(p.topic(TOP[d["topic"]]))}</a></p>
{p.card(i, up)}
<p class="op-more"><a class="btn line" href="{up}policies/{d["topic"]}.html">{e(p.topic(TOP[d["topic"]]))}</a><a class="btn line" href="{up}policies.html">{icon("search")}{p.t("find")}</a></p>
</div></main>
{site.footer(up, ab)}
<script src="../o/t.js{tv}"></script>
{app.js(ab, v)}
<script src="{ab}home.js{v("home.js")}" defer></script>
<script src="{ab}policies.js{v("policies.js")}" defer></script>
</body>
</html>
'''
        assert "\u2014" not in doc[doc.index("<main"):], d["slug"]
        (od / name).write_text(doc, encoding="utf-8")
        keep.add(name)
    for f in od.glob("*.*"):
        if f.name not in keep:
            f.unlink()
    return len(keep) - 1
