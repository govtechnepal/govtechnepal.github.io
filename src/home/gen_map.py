"""Builds data/map.json: one simplified outline for each of Nepal's 77 districts.

Source of the shapes: the npm package nepal-geojson 5.0.0-alpha by Aashish Manandhar (MIT),
folder highres-geojson, which holds the local level boundaries of each district as read from
sthaniya.gov.np. The outlines include Limpiyadhura, Lipulekh and Kalapani (Byans, Darchula).

    python3 scripts/gen_map.py /path/to/package/highres-geojson [/path/to/directory.json]

The province of each district is taken from the Nepal Government Directory data (its 77 District
Administration Offices), so the map and the lists always agree.

The local levels of a district are merged into one shape, all 77 shapes are simplified together
so that neighbours keep a shared border, and the result is written as SVG path data.
"""
import glob
import json
import math
import os
import sys

import shapely
from shapely.geometry import shape
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
W = 1000.0
LAT0 = 28.4

# file name in the source -> district name as the directory spells it
RENAME = {
    "Chitawan": "Chitwan", "Kabhrepalanchok": "Kavrepalanchok", "Makawanpur": "Makwanpur",
    "Kapilbastu": "Kapilvastu", "Tanahu": "Tanahun",
    "Nawalparasi4": "Nawalparasi (Bardaghat Susta East)", "Nawalparasi5": "Nawalparasi (Bardaghat Susta West)",
    "Rukum5": "Rukum East", "Rukum6": "Rukum West",
}


DIRECTORY = "/mnt/project-files/designs/nepal-government-directory/data/directory.json"
PV_ORDER = ["Koshi", "Madhesh", "Bagmati", "Gandaki", "Lumbini", "Karnali", "Sudurpashchim"]


def main(src, directory=DIRECTORY):
    dd = json.load(open(directory, encoding="utf-8"))
    prov, ne = {}, {}
    for o in dd["offices"]:
        if o.get("group") == "District Administration Office":
            prov[o["district"]] = o["province"]
            ne[o["district"]] = o["name_ne"].replace("जिल्ला प्रशासन कार्यालय", "").strip(" ,").replace("ाे", "ो")
    assert len(prov) == 77, len(prov)
    geoms, names = [], []
    for f in sorted(glob.glob(os.path.join(src, "*-District.geojson"))):
        key = os.path.basename(f)[:-len("-District.geojson")]
        d = json.load(open(f, encoding="utf-8"))
        parts = [shapely.make_valid(shape(ft["geometry"])) for ft in d["features"]]
        g = unary_union(parts)
        geoms.append(g)
        names.append(RENAME.get(key, key))
    assert len(geoms) == 77, len(geoms)
    minx = min(g.bounds[0] for g in geoms)
    maxx = max(g.bounds[2] for g in geoms)
    miny = min(g.bounds[1] for g in geoms)
    maxy = max(g.bounds[3] for g in geoms)
    c = math.cos(math.radians(LAT0))
    k = (W - 20) / ((maxx - minx) * c)
    H = (maxy - miny) * k + 20

    # area check in square kilometres (rough, by latitude band)
    km2 = 0.0
    for g in geoms:
        lat = g.centroid.y
        km2 += g.area * 111.32 * 110.57 * math.cos(math.radians(lat))

    def proj(x, y, z=None):
        return (10 + (x - minx) * c * k, 10 + (maxy - y) * k)

    pg = [shapely.ops.transform(lambda x, y, z=None: proj(x, y), g) for g in geoms]
    # close hairline gaps between neighbours, then simplify as one coverage
    pg = [shapely.set_precision(g, 0.05) for g in pg]
    try:
        simp = list(shapely.coverage_simplify(pg, 1.7))
    except Exception as ex:  # not a clean coverage: simplify one by one
        print("coverage simplify failed:", ex)
        simp = [g.simplify(0.8, preserve_topology=True) for g in pg]

    def path(polys):
        d = []
        for p in polys:
            ring = list(p.exterior.coords)[:-1]
            d.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in ring) + "Z")
        return "".join(d).replace(".0,", ",").replace(".0L", "L").replace(".0Z", "Z")

    assert sorted(names) == sorted(prov), sorted(set(names) ^ set(prov))
    provinces = []
    pu = [unary_union([g.buffer(0.15) for n, g in zip(names, simp) if prov[n] == pv]).buffer(-0.15) for pv in PV_ORDER]
    pu = [max(u.geoms, key=lambda q: q.area) if u.geom_type != "Polygon" else u for u in pu]
    pu = [shapely.Polygon(u.exterior) for u in pu]
    try:
        pu = list(shapely.coverage_simplify(pu, 3.2))
    except Exception:
        pu = [u.simplify(1.5) for u in pu]
    for pv, u in zip(PV_ORDER, pu):
        polys = [u] if u.geom_type == "Polygon" else [q for q in u.geoms if q.geom_type == "Polygon" and q.area >= 3]
        provinces.append({"name": pv, "d": path(polys), "n": sum(1 for n in names if prov[n] == pv)})
    assert sum(p["n"] for p in provinces) == 77

    out = []
    pts = 0
    for name, g in zip(names, simp):
        polys = [g] if g.geom_type == "Polygon" else [p for p in getattr(g, "geoms", []) if p.geom_type == "Polygon"]
        polys = [p for p in polys if p.area >= 3]
        d = []
        for p in polys:
            ring = list(p.exterior.coords)[:-1]
            pts += len(ring)
            d.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in ring) + "Z")
        big = max(polys, key=lambda p: p.area)
        q = big.representative_point()
        ctr = big.centroid if big.contains(big.centroid) else q
        out.append({"name": name, "ne": ne[name], "prov": prov[name], "d": "".join(d).replace(".0,", ",").replace(".0L", "L").replace(".0Z", "Z"),
                    "cx": round(ctr.x, 1), "cy": round(ctr.y, 1), "area": round(big.area)})
    out.sort(key=lambda x: (PV_ORDER.index(x["prov"]), x["name"]))
    json.dump({"w": int(W), "h": int(math.ceil(H)), "districts": out, "provinces": provinces,
               "source": "nepal-geojson 5.0.0-alpha (MIT), local level boundaries as read from sthaniya.gov.np"},
              open(os.path.join(ROOT, "data", "map.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("districts", len(out), "points", pts, "size", os.path.getsize(os.path.join(ROOT, "data", "map.json")),
          "viewBox", int(W), int(math.ceil(H)), "approx km2", round(km2))
    print("bounds", round(minx, 3), round(maxx, 3), round(miny, 3), round(maxy, 3))


if __name__ == "__main__":
    main(*sys.argv[1:3])
