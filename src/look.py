"""The calmer look of the site (NB's yes, Dec 31 2026): one style sheet, calm.css, and a few changes in the order of parts on three kinds of pages.

It runs as the last change of the pages (seo.py calls it), after the data feed of the browser extension was written, so the feed keeps the
older order that installed extensions know.

THE WAY BACK: set LOOK = "" below, build and push. The pages are then as they were before Dec 31 2026, with the data as it is now.
Nothing else in the site depends on this step; calm.css has every rule under `html.q`, so without the class it does nothing.
"""
import hashlib
import re
from pathlib import Path

LOOK = "calm"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr", "use", "path", "circle", "rect"}


def children(t):
    """The top-level elements of a piece of HTML as strings (text between them goes with the one before)."""
    out, depth, start = [], 0, 0
    for m in re.finditer(r"<(/?)([a-zA-Z][\w-]*)([^>]*)>", t):
        if m[1]:
            depth -= 1
        elif not m[3].endswith("/") and m[2].lower() not in VOID:
            depth += 1
        else:
            continue
        if depth == 0:
            out.append(t[start:m.end()])
            start = m.end()
        if depth < 0:
            raise ValueError("unbalanced")
    if t[start:].strip():
        out[-1] += t[start:]
    return out


def inner(t, a):
    """(start, end) of what is inside the element that begins at index a of t."""
    i = t.index(">", a) + 1
    name = re.match(r"<([\w-]+)", t[a:])[1]
    d = 1
    for m in re.finditer(rf"<(/?){name}\b[^>]*>", t[i:]):
        d += -1 if m[1] else 1
        if d == 0:
            return i, i + m.start()
    raise ValueError(name)


def home(t):
    a, b = t.index('<section class="sec s-hl"'), t.index('<section class="sec s-stats"')  # the holiday and the notices share one row
    t = t[:a] + '<div class="duo">' + t[a:b] + "</div>" + t[b:]
    i, j = inner(t, t.index('<div class="faq-list">'))  # each group of questions is a column of its own
    parts = re.split(r'(?=<h3 class="faq-g">)', t[i:j])
    assert len(parts) == 4 and not parts[0].strip(), len(parts)
    return t[:i] + "".join(f'<div class="fq-c">{x}</div>' for x in parts[1:]) + t[j:]


def service(t):
    """Two columns on a computer: what to choose and do on the left, what to bring and pay on the right."""
    i, j = inner(t, t.index('<div class="svc-b">'))
    c = children(t[i:j])
    d = [n for n, x in enumerate(c) if re.match(r"<div(?: data-o=\"[^\"]*\"[^>]*)?><h3", x)]
    if not d or len(c) < 4:
        return t
    k = d[1] if len(d) > 1 else d[0]
    if k == 0:
        return t
    return t[:i] + '<div class="svc-l">' + "".join(c[:k]) + '</div><div class="svc-r">' + "".join(c[k:]) + "</div>" + t[j:]


def groups(t):
    """The groups of service pictures get one frame, so that two small groups can stand side by side."""
    c = [m.start() for m in re.finditer(r'<section class="sg-grp">', t)]
    if not c:
        return t
    _, j = inner(t, c[-1])
    return t[:c[0]] + '<div class="sgs">' + t[c[0]:j + len("</section>")] + "</div>" + t[j + len("</section>"):]


def websites(t):
    m = re.search(r'<p class="state">.*?</p>', t, re.S)  # the note about the list stands under the figures
    t = t.replace(m[0], "", 1)
    _, j = inner(t, t.index('<ul class="f-stats"'))
    j += len("</ul>")
    return t[:j] + m[0] + t[j:]


def page(t, rel, ver):
    """rel: the file's path from the site root without its language, such as services/passport.html"""
    if not LOOK or "/calm.css" in t or "/home.css" not in t:
        return t
    t = re.sub(r"<html lang=", '<html class="q" lang=', t, count=1)
    t = t.replace("</head>", f'<link rel="stylesheet" href="/calm.css?v={ver}">\n</head>', 1)
    if rel == "index.html":
        t = home(t)
    elif rel == "websites.html":
        t = websites(t)
    elif rel.startswith("services/") and '<div class="svc-b">' in t:
        t = service(t)
    if rel == "services.html" or rel.startswith("services/"):
        t = groups(t)
    return t


def ver(root):
    return hashlib.sha1((Path(root) / "calm.css").read_bytes()).hexdigest()[:8]


def apply(root):
    root, v, n = Path(root), ver(root), 0
    if not LOOK:
        return 0
    for f in root.rglob("*.html"):
        r = f.relative_to(root).as_posix()
        if r.startswith((".git/", "src/", "feed/", "downloads/")):
            continue
        t = f.read_text(encoding="utf-8")
        new = page(t, r[3:] if r.startswith("ne/") else r, v)
        if new != t:
            f.write_text(new, encoding="utf-8")
            n += 1
    return n
