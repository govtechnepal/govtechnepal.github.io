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
