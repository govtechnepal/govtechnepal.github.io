# Home and directory pages

The home page and the eight directory pages (websites, organisations, initiatives, policies, highlighted, budget, open-source, get-involved), in English and Nepali, are built here. `python3 src/build.py` runs this builder after it has written the site's other pages.

- `gen_data.py` writes `data/entries.json`, `data/budget.json` and `data/impact.json`. Add or change an entry there, then run it.
- `build.py` reads those, `data/map.json` (district outlines, from `gen_map.py`) and `data/directory.json` (a copy of the Nepal Government Directory data) and writes the pages into the site root.
- `strings.py` holds the interface text in both languages, `art.py` the hero picture, `template.html` the page shell.
- Styles and script: `home.css` and `home.js` in the site root. Logos of organisations: `assets/logos/`.
- The installable app: `build.py --live --multi` also writes `site.webmanifest` and `sw.js` into the site root. The service worker keeps the styles, script, fonts, logos and both home pages from the first visit and adds the other directory pages of the language being read. Its cache name changes whenever a page changes, so a new build replaces the old copy.

## The format of an entry

Every section uses one card. An entry in `gen_data.py` has: `name`, `name_ne`, `tag` (the pill), `by` (who runs it, or its status), `summary`, `summary_ne`, `url` (the website the card opens), `src` and `src_url` (where it was read), and optionally `facts` (rows such as address, phone, email), `meta` (licence and activity of a repository), `contrib`, `logo` (a file in `assets/logos/`) and `status="unconfirmed"`.

Rule: list an entry only after reading it at an official or primary source.

## Office cards, office pages and share pictures

- Every office opens as a pop-up card in one format: name, location, phone, email, website, spokesperson, information officer, grievance contact. A field that is not in the data stays on the card and says "Not in yet". The cards are drawn by `home.js` from `offices.js`, which `build.py` writes into the site root from `data/directory.json`.
- `build.py --multi` also writes one small page per office, `o/<id>.html` and `ne/o/<id>.html`, with the same fields as plain HTML, its own title, description, preview tags and structured data. A shared card links to that page. `offices.py` holds the card fields.
- Picking a place goes province, district, local level. A district shows its federal offices, its coordination committee and its local levels, with a link to the province's offices.
- Share preview pictures: `python3 src/home/gen_og.py` writes `assets/og/<page>-<lang>.png` and `assets/og/cat-<category>-<lang>.png` with the figures of the data. It needs WeasyPrint and pdftoppm; the site builds without them. Run it after the data changes.
- Common questions: the site's own are in `strings.py` (FAQ). An answer about anything else goes in `data/faq.json` with `q`, `a` (each `{"en": ..., "ne": ...}`), `src`, `src_url`, `read_on` and `"status": "confirmed"`; only confirmed ones with a source show.
- Policies and laws: `data/policies.json` is the register of documents, each with a `stage` (`in_force`, `approved`, `passed`, `bill`, `draft`, `review`, `progress`, `announced`, `superseded`, `lapsed`), what the source showed, and the official page it was read on. The page shows it in groups that open; the search box and the status buttons reach inside. `gen_research.py` writes it, `data/faq.json` and the investment entry from the research file; an answer or entry that is not confirmed at an official source stays out.

## Data feed for the browser extension

- The GovTech Nepal browser extension reads newer data from `https://govtechnepal.com/feed/`. `src/build.py` runs `src/make_feed.py` as its last step: it reads the pages just built and writes `feed/*.json` (no scripts, only what the pages show). Commit `feed/` with the pages.
- `feed/version.json` holds a stamp for every file; the extension fetches only the files whose stamp changed.
- It relies on `<main id="main">`, `<nav class="pn">`, `<nav class="tabbar">`, the footer's `<p class="muted">`, the `gtn-index` block, and `window.GTN_DATA`, `window.GTN_POSTAL` and `window.GTN_ASK`. If one of these is renamed the step stops with an error.
- A page that gains a new CSS class or element is not taken by extensions already installed: a new look there needs a new version of the extension. Offices, search, postal codes and the helper go on updating.
- Do not raise `FORMAT` in `src/sitekit.py` unless installed extensions must stop reading the feed.
