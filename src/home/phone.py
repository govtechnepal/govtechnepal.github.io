"""The phone design: what the pages carry for it. The look is in phone.css (read by phones only, up to 759 px), the behaviour in phone.js.
A computer or a tablet sees none of this: app.css hides .m-only, and phone.css shows it again on a phone.

  bar(...)        inside the top bar of every page but the home page: back, the page's name, share
  home(site)      the way in on the home page: eight squares with their numbers, and the map card
  every(...)      "All 24" beside a heading there
  css(), js()     the two files, for the three page shells (template.html, office pages, system pages)
"""
import html

e = lambda s: html.escape(str(s or ""), quote=True)
W = {
    "back": ("Back", "पछाडि"), "share": ("Share this page", "यो पृष्ठ सेयर गर्नुहोस्"), "search": ("Search", "खोज"), "tiles": ("Everything here", "यहाँ के के छ"),
    "ask": ("Ask", "सोध्नुहोस्"), "ask_s": ("Answers from this site only", "यही साइटका विवरणबाट मात्र उत्तर"), "pop": ("People search for", "धेरैले खोज्ने"),
    "all": ("All", "सबै"), "map_s": ("77 districts, by a tap", "७७ जिल्ला, एक थिचाइमा"), "faq": ("All questions", "सबै प्रश्न"),
    "less": ("Fewer", "थोरै देखाउनुहोस्"), "find": ("Service, office, form…", "सेवा, कार्यालय, फाराम…"), "copied": ("Link copied", "लिङ्क कपी भयो"),
}
MQ = "(max-width:759.98px)"
# the squares on the home page: page, sign, and a short name that fits under a thumb
TILES = [("services", "card", ("Services", "सेवा")), ("forms", "doc", ("Forms", "निवेदन")), ("websites", "federal", ("Offices", "कार्यालय")), ("map", "province", ("Map", "नक्सा")),
         ("systems", "server", ("Systems", "प्रणाली")), ("policies", "policy", ("Policies", "नीति")), ("notices", "notice", ("Notices", "सूचना")), ("postal", "mail", ("Postal", "हुलाक"))]


def css(base, v):
    return f'<link rel="stylesheet" href="{base}phone.css{v("phone.css")}" media="{MQ}">'


def js(base, v):
    """After home.js, whose search and pop-up it uses."""
    return f'<script src="{base}phone.js{v("phone.js")}" defer></script>'


def bar(L, icon, title, back):
    """Back leads to the page above, so it works for a reader who came by a shared link; phone.js uses the phone's own history when there is one."""
    t = lambda k: e(W[k][L])
    return (f'<a class="m-back m-only" href="{back}" aria-label="{t("back")}"><svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 4.500 7.500 12l7.500 7.500"/></svg></a>'
            f'<b class="m-t m-only" aria-hidden="true">{e(title)}</b>'
            f'<button type="button" class="m-share m-only" data-m-share data-ok="{t("copied")}" aria-label="{t("share")}">{icon("share")}</button>')


def numbers(site):
    return {**site.counts, "services": site.f_services if hasattr(site, "f_services") else site.counts.get("services")}


def every(site, icon, page):
    """The short "All 24" beside a heading on the home page."""
    n = numbers(site).get(page)
    return f'<a class="nt-all m-only" data-nav="{page}" href="{site.link(page, cur="home")}">{e(W["all"][site.L])}{" " + site.num(n) if n else ""}{icon("arrow")}</a>'


def home(site, icon, names):
    s, L = site.s, site.L
    t = lambda k: e(W[k][L])
    n = numbers(site)
    tile = lambda p, ic, nm: (f'<a class="mh" data-nav="{p}" href="{site.link(p, cur="home")}"><span class="mh-i">{icon(ic)}</span><b>{e(nm[L])}</b>'
                              + (f"<small>{site.num(n[p])}</small>" if n.get(p) else "") + "</a>")
    return f'<nav class="m-tiles m-only" aria-label="{t("tiles")}">{"".join(tile(*x) for x in TILES if x[0] in names)}</nav>'


def map_card(site, icon):
    return (f'<a class="m-map m-only" data-nav="map" href="{site.link("map", cur="home")}"><span class="m-map-f">{site.map_mini()}</span>'
            f'<span class="m-map-t"><b>{site.s("map_h")}</b><small>{e(W["map_s"][site.L])}</small></span>{icon("arrow")}</a>')
