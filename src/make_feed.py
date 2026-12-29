"""Writes the data feed that the GovTech Nepal browser extension reads: feed/*.json in the root of the built site.

  python3 make_feed.py <site root>          run it last, after src/build.py has written the pages

feed/version.json names every file with a stamp of its content; the extension reads that one first and fetches only the
files whose stamp changed. Files whose content is the same are left untouched. Nothing in the feed is a script.
"""
import sys
from pathlib import Path

import sitekit

root = Path(sys.argv[1]).resolve()
out, n = root / "feed", 0
out.mkdir(exist_ok=True)
files = sitekit.feed(root)
for name, data in files.items():
    f = out / name
    if not f.exists() or f.read_bytes() != data:
        f.write_bytes(data)
        n += 1
for f in out.glob("*.json"):
    if f.name not in files:
        f.unlink()
print("feed:", len(files), "files,", n, "changed,", sum(map(len, files.values())), "bytes")
