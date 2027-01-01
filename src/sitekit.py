"""Reads the built pages of govtechnepal.com the way the browser extension needs them. Used by make_feed.py (the site's data
feed) and by build_extension.py (the copy inside the package), so both carry the same thing. Standard library only."""
import hashlib
import html
import json
import re

LIVE = "https://govtechnepal.com/"
FORMAT = 1      # raise it only when the extension must stop reading the feed until it is updated itself
PAGES = ["index", "services", "directory", "websites", "data", "postal", "initiatives", "policies",
         "budget", "open-source", "get-involved", "about", "impact", "contact"]   # the Brand page and one page per office stay on the site


# also written to the feed, for extension 1.5.0 and later, which packs these pages too. They stay out of PAGES on purpose: links to them must
# stay full addresses (address() below), because older versions of the extension do not have these pages
MORE = ["systems", "how-search-works", "holidays", "notices"]


def clean(url):
    """A full address of the site in its clean form: no '.html', and an old '#' address as the address that replaced it."""
    m = re.match(re.escape(LIVE) + r"((?:ne/)?)([^?#]*)(\?[^#]*)?(?:#(.*))?$", url, re.S)
    if not m:
        return url
    ne, path, q, h = m.group(1), m.group(2), m.group(3) or "", m.group(4) or ""
    if re.match(r"(assets|feed|downloads|demo|src)/", path):
        return url
    path = re.sub(r"(^|/)index\.html$", r"\1", path)
    path = re.sub(r"\.html$", "", path)
    out = LIVE + ne
    if path == "map":   # the map is a part of the offices page since 31 December 2026
        path = "websites"
    if path == "organisations":   # a category of the offices page since 1 January 2027
        return out + "websites?type=tech"
    if path == "highlighted":   # in focus on the initiatives page since 1 January 2027
        path = "initiatives"
    if not h:
        return out + path + q
    c = re.fullmatch(r"(svc|dx|pd|cat)-([a-z0-9-]+(?:/[a-z0-9-]+)?)", h)
    if c and c.group(1) in ("svc", "dx"):
        return out + "services/" + c.group(2) + q
    if c and c.group(1) == "pd":
        return out + "data/" + c.group(2) + q
    if c:
        return out + "websites?type=" + c.group(2)
    f = re.fullmatch(r"([fo])=([a-z0-9-]+)", h)
    if f and path == "forms":
        return out + ("forms/" + f.group(2) + q if f.group(1) == "f" else "forms?office=" + f.group(2))
    if path == "websites" and h == "map":
        return out + path + q
    if (path, h) in (("about", "method"), ("about", "photos"), ("about", "counts"), ("get-involved", "next")):
        return out + path + "/" + h + q
    if path == "contribute/":
        return out + path + q
    return out + path + q + "#" + h


def clean_text(s):
    """Every full address of the site inside a text."""
    return re.sub(re.escape(LIVE) + r"[^\"'<>\\\s)]*", lambda m: clean(m.group(0)), s)


def address(url, ne):
    """One address of a page in the site root (ne=False) or in ne/ (ne=True), as the packed page needs it."""
    m = re.match(r"([^?#]*)(.*)$", url, re.S)
    path, rest = m.group(1), re.sub(r"\?v=[0-9a-f]+", "", m.group(2))
    if path == "" or re.match(r"[a-z][a-z+.-]*:", path):
        return url
    up = path.startswith("../")
    p = path[3:] if up else path
    p = p[2:] if p.startswith("./") else p
    here_ne = ne and not up
    if not ne and p.startswith("ne/"):
        here_ne, p = True, p[3:]
    pre = ("" if ne else "ne/") if here_ne else ("../" if ne else "")
    if p.startswith("assets/brand/") or (p and not p.startswith("assets/") and not re.fullmatch(r"[\w-]+\.(html|js|css)", p)) \
            or (p.endswith(".html") and p[:-5] not in PAGES):
        return LIVE + ("ne/" if here_ne else "") + p + rest
    if p.startswith("assets/"):
        return pre + p + rest
    return pre + (p or "index.html") + rest


def addresses(part, ne):
    return re.sub(r'(\s(?:href|src|action))="([^"]*)"', lambda m: f'{m.group(1)}="{html.escape(address(html.unescape(m.group(2)), ne))}"', part)


def between(h, a, b):
    i = h.index(a) + len(a)
    return h[i:h.index(b, i)]


def parts(h, ne):
    """The parts of a page that change with the data: the content, the two menus with their counts, the date line."""
    main = between(h, '<main id="main">', "</main>")
    # two pages hide their plain list with a line of script; here the list is simply written as hidden, and no script is carried
    if "previousElementSibling.hidden=true" in main:
        main = hide_before(main, "<script>document.currentScript.previousElementSibling.hidden=true</script>")
    main = re.sub(r"<script\b(?![^>]*application/json).*?</script>", "", main, flags=re.S)
    main = clean_text(addresses(main, ne))
    return {"main": main, "nav": clean_text(addresses(re.search(r'<nav class="pn"[^>]*>(.*?)</nav>', h, re.S).group(1), ne)),
            "tabbar": clean_text(addresses(re.search(r'<nav class="tabbar"[^>]*>(.*?)</nav>', h, re.S).group(1), ne)),
            "read": html.unescape(re.search(r'<footer class="foot">.*?<p class="muted">([^<]*)</p>', h, re.S).group(1))}


def hide_before(h, mark):
    """Writes hidden on the <div> that ends right before the mark."""
    i = h.index(mark)
    depth, tags = 0, list(re.finditer(r"<(/?)div\b[^>]*>", h[:i]))
    assert tags[-1].end() == i and tags[-1].group(1)
    for t in reversed(tags):
        depth += 1 if t.group(1) else -1
        if depth == 0:
            return h[:t.end() - 1] + " hidden" + h[t.end() - 1:i] + h[i:]
    raise AssertionError("no opening div")


def js_data(text, name):
    return json.JSONDecoder().raw_decode(text.split(f"window.{name}=", 1)[1])[0]


def dump(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def feed(root):
    """{file name: bytes} of the whole feed, read from the built site."""
    read = lambda f: (root / f).read_text(encoding="utf-8")
    out = {"offices.json": dump(js_data(read("offices.js"), "GTN_DATA")), "postal.json": dump(js_data(read("postal.js"), "GTN_POSTAL")),
           "ask.json": dump(js_data(read("ask.js"), "GTN_ASK"))}
    ix = [json.loads(re.search(r'id="gtn-index">(.*?)</script>', read(f), re.S).group(1)) for f in ("index.html", "ne/index.html")]
    assert [r[0] for r in ix[0]] == [r[0] for r in ix[1]]
    out["index.json"] = dump(ix)
    for ne in (False, True):
        for p in PAGES + MORE:
            out[f'{"ne" if ne else "en"}-{p}.json'] = dump(parts(read(("ne/" if ne else "") + p + ".html"), ne))
    out["version.json"] = dump({"format": FORMAT, "files": {k: hashlib.sha256(v).hexdigest()[:16] for k, v in out.items()}})
    return out
