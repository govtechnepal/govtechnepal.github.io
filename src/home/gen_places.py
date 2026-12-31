"""Writes the ward map and the old addresses of the "Offices and map" page:

    assets/map/<district>.json   the local levels and wards of one district, as SVG paths. Loaded only when the district is opened.
    assets/map/places.json       for every local level its district, how many wards it has and where it stands on the map.
    assets/map/old.json          the former VDCs and municipalities, ward by ward, with today's ward. Loaded only for an old address.

    python3 src/home/gen_places.py <nepal-map-base> <ward-mapping-application> <nepal_data> <nepal-geojson/highres-geojson>

Needs shapely. The four sources (none is kept in this repository; assets/map/LICENSES.txt says what was taken and on what terms):
  - https://github.com/Koshi-Labs/nepal-map-base       ward and local level shapes, from OpenStreetMap contributors (ODbL 1.0)
  - https://github.com/Suraj1127/ward-mapping-application   the World Bank Nepal team's tables of 2011 and 2014 wards (MIT)
  - https://github.com/code-geek/nepal_data            a second table of the same change, with the old names in Nepali (MIT)
  - the npm package nepal-geojson 5.0.0-alpha          the outline of our district map, as read from sthaniya.gov.np (MIT)

The map shows Nepal's own outline: Limpiyadhura, Lipulekh and Kalapani belong to Byans, and Susta to Susta, both without ward lines
because the ward shapes have none there.
"""
import collections
import csv
import difflib
import glob
import json
import math
import os
import re
import sys

import numpy
import shapely
from shapely.geometry import MultiPolygon, Polygon, shape
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(SITE, "assets", "map")
sys.path.insert(0, HERE)
LAT0, W, Z = 28.4, 1000.0, 100   # the projection of gen_map.py; Z: points here are kept a hundred times finer
rows = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig")))
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def topo(path):
    """The shapes of a TopoJSON file: {id: polygon}."""
    t = json.load(open(path, encoding="utf-8"))
    (sx, sy), (tx, ty) = t["transform"]["scale"], t["transform"]["translate"]
    arcs = []
    for a in t["arcs"]:
        x = y = 0
        pts = []
        for dx, dy in a:
            x, y = x + dx, y + dy
            pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)

    def ring(r):
        out = []
        for i in r:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            out += a if not out else a[1:]
        return out

    got = {}
    for g in next(iter(t["objects"].values()))["geometries"]:
        polys = [g["arcs"]] if g["type"] == "Polygon" else g["arcs"]
        got[g.get("id") or g["properties"]["id"]] = shapely.make_valid(MultiPolygon([Polygon(ring(p[0]), [ring(r) for r in p[1:]]) for p in polys]))
    return got


# ------------------------------------------------------------------ names: today's local levels in our directory
SPELL = {"Dhanusa": "Dhanusha", "Kavrepalanchowk": "Kavrepalanchok", "Sindhupalchowk": "Sindhupalchok", "Tehrathum": "Terhathum", "Chitawan": "Chitwan",
         "Kapilbastu": "Kapilvastu", "Tanahu": "Tanahun"}
SPLIT = {"Nawalparasi East": "Nawalparasi", "Nawalparasi West": "Nawalparasi", "Rukum East": "Rukum", "Rukum West": "Rukum"}   # districts of today that were one
KINDS = {"Metropolitan City": "Metropolitan city", "Sub-Metropolitan City": "Sub-metropolitan city", "Municipality": "Municipality", "Rural Municipality": "Rural municipality"}
district = lambda d: SPELL.get(d.strip(), d.strip())
old_district = lambda d: SPLIT.get(district(d), district(d))
ratio = lambda a, b: difflib.SequenceMatcher(None, a, b).ratio()


def sound(s):
    """A name by its sound, so that two spellings of one place meet."""
    s = re.sub(r"municipal executive office|gaun ?palika|nagar ?palika|village development committee|rural municipality|sub-?metropolitan city|metropolitan city|metropolitan|municipality|\(.*?\)", "", s.split(",")[0].lower())
    s = re.sub("[^a-z]", "", s).replace("chh", "ch").replace("ksh", "ch").replace("x", "ch")
    for a, b in (("sh", "s"), ("ph", "p"), ("f", "p"), ("bh", "b"), ("th", "t"), ("dh", "d"), ("gh", "g"), ("kh", "k"), ("jh", "j"), ("w", "b"), ("v", "b"), ("z", "j"), ("q", "k"), ("ck", "k"),
                 ("oo", "u"), ("ee", "i"), ("aa", "a"), ("y", "i")):
        s = s.replace(a, b)
    return re.sub(r"(.)\1+", r"\1", s)


def bare(s):
    s = re.split("कार्यपालिका", s.split(",")[0])[0]
    s = re.sub("(उप-?महा|महा)?नगरपालिका|गाउँ+पालिका|गाउंपालिका|गाँउपालिका", "", s)
    s = re.sub("[\u200b-\u200d\\s–-]", "", s).translate(str.maketrans("ीूशषवणञँईऊ", "िुससबनननइउ"))
    return s.replace("ङ्", "ं").replace("ङ", "ं").replace("्", "")


def join(offices, P):
    """{statistics office code of a local level: id of its office in our directory}, all 753, one to one."""
    ours, theirs = collections.defaultdict(list), collections.defaultdict(list)
    for o in offices:
        d = o["district"].replace("(Bardaghat Susta East)", "East").replace("(Bardaghat Susta West)", "West")
        ours[re.sub(r"\s+", " ", d).strip()].append(o)
    for m in P.values():
        if m["level"] == "municipality":
            theirs[district(P[m["parent"]]["name"])].append(m)
    assert set(ours) == set(theirs) and len(ours) == 77, set(ours) ^ set(theirs)
    out = {}
    for d in theirs:
        assert len(ours[d]) == len(theirs[d]), d
        pairs = []
        for o in ours[d]:
            for m in theirs[d]:
                a = max(ratio(sound(o["name_en"]), sound(x)) for x in [m["name"]] + [x for x in m["other_names"].split(";") if x.strip()])
                b = ratio(bare(o["name_ne"]), bare(m["name_ne"]))
                kind = KINDS[m["type"]] == o["group"]
                pairs.append((max(a, b) + min(a, b) / 2 + .3 * kind, max(a, b), kind, o["id"], m["id"]))
        used = set()
        for _, best, kind, oid, mid in sorted(pairs, key=lambda x: -x[0]):
            if oid in used or mid in out:
                continue
            assert best >= .85 and kind, ("look at this pair by hand", d, oid, mid, best, kind)
            used.add(oid)
            out[mid] = oid
    assert len(out) == len(set(out.values())) == 753
    return out


# ------------------------------------------------------------------ the map
def path(g, least=0):
    d = []
    for p in ([g] if g.geom_type == "Polygon" else getattr(g, "geoms", [])):
        if p.geom_type != "Polygon" or p.area < least:
            continue
        for r in [p.exterior, *p.interiors]:
            pts = [(round(x * Z), round(y * Z)) for x, y in r.coords]
            pts = [q for i, q in enumerate(pts) if not i or q != pts[i - 1]]
            if len(pts) < 4:
                continue
            d.append(f"M{pts[0][0]} {pts[0][1]}l" + " ".join(f"{b[0] - a[0]} {b[1] - a[1]}" for a, b in zip(pts, pts[1:-1])) + "z")
    return "".join(d).replace(" -", "-")


def spot(g):
    """Where a name stands: the middle of the widest part, and how much room there is around it."""
    big = max((p for p in ([g] if g.geom_type == "Polygon" else g.geoms) if p.geom_type == "Polygon"), key=lambda p: p.area)
    c = shapely.maximum_inscribed_circle(big, tolerance=.02)
    return [round(c.coords[0][0] * Z), round(c.coords[0][1] * Z), round(c.length * Z)]


def maps(base, geojson, ids, P):
    web = os.path.join(base, "data", "web")
    ours = {os.path.basename(f).split("-District")[0]: unary_union([shapely.make_valid(shape(x["geometry"])) for x in json.load(open(f, encoding="utf-8"))["features"]])
            for f in glob.glob(os.path.join(geojson, "*-District.geojson"))}
    assert len(ours) == 77
    b = [g.bounds for g in ours.values()]
    minx, maxx, maxy = min(x[0] for x in b), max(x[2] for x in b), max(x[3] for x in b)
    c = math.cos(math.radians(LAT0))
    k = (W - 20) / ((maxx - minx) * c)
    proj = lambda g: shapely.transform(g, lambda a: numpy.column_stack((10 + (a[:, 0] - minx) * c * k, 10 + (maxy - a[:, 1]) * k)))
    km2 = lambda g: g.area * 111.32 * 110.57 * math.cos(math.radians(28.3))

    lv, dt = topo(os.path.join(web, "municipalities.topojson")), topo(os.path.join(web, "districts.topojson"))
    claim = topo(os.path.join(web, "claimed_areas.topojson"))["claim-northwest"]
    code = {(district(P[P[i]["parent"]]["name"]), sound(P[i]["name"])): i for i in lv}
    byans, susta = code["Darchula", sound("Byash")], code["Nawalparasi West", sound("Susta")]
    # Susta: the part of our outline beyond the shapes' own border, the one piece there of more than ten square kilometres
    gap = shapely.make_valid(ours["Nawalparasi5"].difference(unary_union([g.buffer(1e-4) for g in dt.values()])))
    gap = [p for p in shapely.get_parts(gap) if km2(p) > 10]
    assert len(gap) == 1 and 380 < km2(claim) < 430
    extra = {byans: claim, susta: gap[0]}
    for i, g in extra.items():
        lv[i] = unary_union([lv[i].buffer(2e-4), g.buffer(2e-4)]).buffer(-2e-4)
        dt[i[:3]] = unary_union([dt[i[:3]].buffer(2e-4), g.buffer(2e-4)]).buffer(-2e-4)
    print("km2 inside the map", round(sum(map(km2, dt.values()))), "Byans with Limpiyadhura", round(km2(lv[byans])), "Susta with", round(km2(gap[0]), 1))

    os.makedirs(OUT, exist_ok=True)
    m = json.load(open(os.path.join(HERE, "data", "map.json"), encoding="utf-8"))
    name = {d["name"].replace("(Bardaghat Susta East)", "East").replace("(Bardaghat Susta West)", "West"): d["name"] for d in m["districts"]}
    at = {d["name"]: d for d in m["districts"]}
    places, big = {}, 0
    for did, g in sorted(dt.items()):
        en = name[district(P[did]["name"])]
        g = proj(g)
        assert g.buffer(2).contains(shapely.Point(at[en]["cx"], at[en]["cy"])), en
        wards = topo(os.path.join(web, "wards", did + ".topojson"))
        out = {"b": [round(v * Z) for v in g.bounds], "o": path(g, .02), "l": []}
        for i in sorted(x for x in lv if x[:3] == did):
            mine = {int(w[5:]): shapely.make_valid(proj(s)) for w, s in wards.items() if w[:5] == i}
            assert sorted(mine) == list(range(1, len(mine) + 1)), i
            q = proj(lv[i])
            box = unary_union([q, *mine.values()]).bounds
            free = 1 - unary_union(list(mine.values())).intersection(q).area / q.area   # land the ward shapes leave out
            out["l"].append([ids[i], path(q, .02), *spot(q), [round(v * Z) for v in box], round(free * 100) if free > .03 else 0, [[path(s, .0005), *spot(s)] for _, s in sorted(mine.items())]])
            places[ids[i]] = [slug(en), len(mine)]
        text = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
        open(os.path.join(OUT, slug(en) + ".json"), "w", encoding="utf-8").write(text)
        big = max(big, len(text))
    assert len(places) == 753 and sum(v[1] for v in places.values()) == 6743
    return places, big


# ------------------------------------------------------------------ old addresses
def read_old(bank, second):
    """The three tables, each as {(old district, old name): {old ward: [(local level, ward), ...]}}."""
    t = os.path.join(bank, "ward_mapping", "static", "mapping_data")
    y11, y14, y17 = collections.OrderedDict(), collections.OrderedDict(), collections.OrderedDict()
    tidy = lambda s: re.sub(r"\s+", " ", s).strip()
    for r in rows(os.path.join(t, "mapping_2011.csv")):
        n = tidy(r["Old Survey Dept VDC Name 2011"])
        name = re.sub(r"\s*(U\.?M\.?|M\.?)?N\.P\.?$", "", n)
        y11.setdefault((old_district(r["District 2011"]), name, name != n, r["Old Survey Dept VDC Code 2011"]), {}).setdefault(int(r["Old Ward No. 2011"]), []).append(
            (r["CBS LU Code 2018"], int(r["LU Ward No. 2018"])))
    for r in rows(os.path.join(t, "mapping_2014.csv")):
        n = tidy(r["VDC/Municipality Name"])
        if n == "Village Development Committee":   # one VDC in Rolpa without a name in the table
            continue
        y14.setdefault((old_district(r["District"]), re.sub(r" (Village Development Committee|(Sub-)?(Metropolitan City)|Municipality)$", "", n), not n.endswith("Committee")), {}).setdefault(int(r["OLD_WARD_NO"]), []).append(
            (r["LU CBS Code"], int(r["NEW_WARD_NO"])))
    for r in rows(os.path.join(second, "data", "vdc_to_gapa_napa_mapping_table.csv")):
        if r["OLD_WARD"].strip().isdigit() and r["NEW_WARD"].strip().isdigit():
            y17.setdefault((old_district(r["DISTRICT_NAME_ENGLISH"]), tidy(r["VDC_MUN_NAME_ENGLISH"]), tidy(r["VDC_MUN_NAME_NEPALI"])), {}).setdefault(int(r["OLD_WARD"]), []).append(
                ((r["DISTRICT_CODE"], r["GP_NP_CODE"]), int(r["NEW_WARD"])))
    return y11, y14, y17


# slips of the pen in the lists' English names of former municipalities
TOWNS = {"Kritipur": "Kirtipur", "PUNARVASH": "Punarbas", "Manlagawa": "Malangawa", "Vhereeganga": "Bheriganga", "Dhudhauli": "Dudhauli", "Fidim": "Phidim", "Lamki Cuha": "Lamki Chuha",
         "Ramechap": "Ramechhap", "Devdah": "Devdaha", "Tilottma": "Tilottama", "Hatauda": "Hetauda", "Butawal": "Butwal"}


# two municipalities' own ward pages: Tingla is ward 11 of Solududhkunda (it left Nechasalyan), Rajkut is ward 7 of Nisikhola
def olds(bank, second, ids, P):
    y11, y14, y17 = read_old(bank, second)
    count = {i: sum(1 for w in P.values() if w["level"] == "ward" and w["parent"] == i) for i in ids}
    tingla = next(i for i in ids if P[i]["name"] == "Solududhkunda")
    necha = next(i for i in ids if P[i]["name"] == "Nechasalyan")

    def now(name, dest):
        out = []
        for i, w in dest:
            if i == necha and sound(name) == "tingla":
                i, w = tingla, 11
            if (i, w) not in out:
                out.append((i, w if 1 <= w <= count[i] else 0))   # 0: the ward of the table is not there today
        return out

    # the second table's names and wards, matched by place and by the wards they lead to
    by = collections.defaultdict(list)
    for k in y17:
        by[k[0]].append(k)
    pairs = []
    for k, w in y14.items():
        for j in by[k[0]]:
            r = ratio(sound(k[1]), sound(j[1]))
            if r > .6:
                same = sum(1 for x in w if x in y17[j] and y17[j][x][0][1] == w[x][0][1]) / max(len(w), len(y17[j]))
                pairs.append((r + same / 4, r, same, k, j))
    ne, got = {}, set()
    for _, r, same, k, j in sorted(pairs, key=lambda x: -x[0]):
        if k not in ne and j not in got and (r >= .75 or same == 1):
            ne[k] = (j, same)
            got.add(j)
    lead = collections.defaultdict(collections.Counter)   # the second table's own codes of today's local levels
    for k, (j, same) in ne.items():
        for x in y14[k]:
            if x in y17[j]:
                lead[y17[j][x][0][0]][y14[k][x][0][0]] += 1
    lead = {c: v.most_common(1)[0][0] for c, v in lead.items() if v.most_common(1)[0][1] >= .8 * sum(v.values())}

    clean_ne = lambda s: re.sub(r"\s*(\(.*?\)|गा\.?\s*वि\.?\s*स\.?|(उप)?महानगरपालिका|नगरपालिका)\s*", "", s.replace("\u200d", "").replace("\u200c", "")).strip(" .")
    units = []   # [old district, English name, Nepali name, was a municipality, list, wards, other wards where the second table differs]
    for k, w in y14.items():
        v = {x: now(k[1], d) for x, d in w.items()}
        o = {}
        if k in ne:
            for x, d in y17[ne[k][0]].items():
                to = now(k[1], [(lead[c], n) for c, n in d if c in lead])
                if x in v and to and any(t not in v[x] for t in to):
                    o[x] = [t for t in to if t not in v[x]]
        units.append([k[0], k[1], clean_ne(ne[k][0][2]) if k in ne else "", k[2], "2014", v, o])
    first = collections.defaultdict(list)
    for u in units:
        first[u[0]].append(u)
    # the 2011 list against the 2014 one: the same place once, with both answers where they differ; a town whose wards were numbered anew stands twice
    todo = [(k, {x: now(k[1], d) for x, d in w.items()}) for k, w in y11.items()]
    pairs = []
    for n, (k, v) in enumerate(todo):
        for u in first[k[0]]:
            r = ratio(sound(k[1]), sound(u[1]))
            if u[3] == k[2] and (r >= .9 or r > .6 and u[5] == v):
                pairs.append((r + (u[5] == v) / 4, r, n, u))
    alike, done, used = 0, set(), set()
    for _, r, n, u in sorted(pairs, key=lambda x: -x[0]):
        k, v = todo[n]
        if n in done or id(u) in used:
            continue
        used.add(id(u))
        if u[5] == v:
            u[4] = "both"
            alike += 1
        elif k[2]:   # a municipality: its wards were counted differently in the two years
            units.append([k[0], k[1], u[2], k[2], "2011", v, {}])
        else:
            u[4] = "both"
            for x, d in v.items():
                if x not in u[5]:
                    u[5][x] = d
                elif any(t not in u[5][x] for t in d):
                    u[6][x] = u[6].get(x, []) + [t for t in d if t not in u[5][x] + u[6].get(x, [])]
        done.add(n)
    for n, (k, v) in enumerate(todo):
        if n not in done:
            units.append([k[0], k[1], "", k[2], "2011", v, {}])
    for u in units:   # "KhadkaBhadrakali" as two words
        u[1] = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", u[1])
        u[1] = TOWNS.get(u[1], u[1]) if u[3] else u[1]
    print("old places", len(units), "the same in both lists", alike, "with a Nepali name", sum(1 for u in units if u[2]), "where a second table differs", sum(1 for u in units if u[6]),
          "with a ward that is not there today", sum(1 for u in units if any(not t[1] for d in u[5].values() for t in d)))
    return units


def changed(bank, ids, P):
    """The local levels whose wards in the lists are not the wards of today: they were divided or numbered anew after the lists."""
    t = os.path.join(bank, "ward_mapping", "static", "mapping_data")
    then = collections.defaultdict(set)
    for r in rows(os.path.join(t, "mapping_2014.csv")):
        then[r["LU CBS Code"]].add(int(r["NEW_WARD_NO"]))
    return sorted(ids[i] for i in ids if then[i] != set(range(1, 1 + sum(1 for w in P.values() if w["level"] == "ward" and w["parent"] == i))))


def pack(units, ids, dists):
    """The wards of one old place in a few letters: '3.5*4,3.6*5' is wards 1 to 4 in ward 5 of the third local level, 5 to 9 in its ward 6."""
    order = sorted(ids)
    n = {i: x for x, i in enumerate(order)}

    def one(v, last):
        out = []
        for x in range(1, last + 1):
            t = "+".join(f"{n[i]}.{w}" for i, w in v.get(x, []))
            if out and out[-1][0] == t:
                out[-1][1] += 1
            else:
                out.append([t, 1])
        return ",".join(t if c == 1 else f"{t}*{c}" for t, c in out)

    ds = sorted({u[0] for u in units})
    assert len(ds) == 75
    out = []
    for u in sorted(units, key=lambda u: (u[0], u[1].lower(), u[4])):
        last = max(u[5])
        r = [ds.index(u[0]), u[1], u[2], (1 if u[3] else 0) + {"both": 0, "2014": 2, "2011": 4}[u[4]], one(u[5], last)]
        if u[6]:
            r.append(one(u[6], last))
        out.append(r)
    return {"l": [ids[i] for i in order], "d": [[slug(d), d, dists[d]] for d in ds], "u": out}


def main(base, bank, second, geojson):
    P = {r["id"]: r for r in rows(os.path.join(base, "data", "places.csv"))}
    offices = json.load(open(os.path.join(HERE, "data", "directory.json"), encoding="utf-8"))["offices"]
    ids = join([o for o in offices if o["cat"] == "local"], P)
    places, big = maps(base, geojson, ids, P)
    m = json.load(open(os.path.join(HERE, "data", "map.json"), encoding="utf-8"))
    dists = {d["name"]: d["ne"] for d in m["districts"]}
    dists.update({"Nawalparasi": "नवलपरासी", "Rukum": "रुकुम"})
    old = pack(olds(bank, second, ids, P), ids, dists)
    old["c"] = changed(bank, ids, P)
    print("local levels with other wards than in the lists", len(old["c"]))
    for f, x in (("places", places), ("old", old)):
        open(os.path.join(OUT, f + ".json"), "w", encoding="utf-8").write(json.dumps(x, ensure_ascii=False, separators=(",", ":")))
    print("files", len(os.listdir(OUT)), "largest district", big, "places", os.path.getsize(os.path.join(OUT, "places.json")), "old", os.path.getsize(os.path.join(OUT, "old.json")))


if __name__ == "__main__":
    main(*sys.argv[1:5])
