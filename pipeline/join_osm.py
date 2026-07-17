# -*- coding: utf-8 -*-
"""Join OSM toilet coordinates onto official Seoul toilet CSV by name matching.
Usage: join_osm.py seoul_public_toilets.csv seoul_osm_toilets.txt
Rewrites seoul_public_toilets.csv in place with coords filled where matched.
"""
import csv, sys, re, math
from collections import defaultdict

OFFICIAL, OSM = sys.argv[1], sys.argv[2]

def norm(s):
    s = re.sub(r"\s+", "", s or "")
    s = re.sub(r"[()\[\]〈〉<>·.,\-_']", "", s)
    return s

# ---- load OSM: id|lat|lon|name|name:ko|name:en ----
osm_by_name = defaultdict(list)
n_osm = 0
with open(OSM, encoding="utf-8") as f:
    for line in f:
        parts = line.rstrip("\n").split("|")
        if len(parts) < 4:
            continue
        _id, lat, lon = parts[0], parts[1], parts[2]
        names = set(p for p in parts[3:] if p.strip())
        try:
            la, lo = float(lat), float(lon)
        except ValueError:
            continue
        n_osm += 1
        for nm in names:
            k = norm(nm)
            if len(k) >= 3:  # skip ultra-generic short names
                osm_by_name[k].append((la, lo))

def dist_m(a, b):
    return math.hypot((a[0]-b[0])*111000, (a[1]-b[1])*88000)

def cluster_ok(pts):
    """True if all points within 400m of first (same facility, duplicate mapping)."""
    return all(dist_m(pts[0], p) < 400 for p in pts)

# resolve name -> single coord where unambiguous
resolved = {}
ambiguous = 0
for k, pts in osm_by_name.items():
    if len(pts) == 1:
        resolved[k] = pts[0]
    elif cluster_ok(pts):
        resolved[k] = (sum(p[0] for p in pts)/len(pts), sum(p[1] for p in pts)/len(pts))
    else:
        ambiguous += 1

# generic names never safe to match even if currently unique
GENERIC = {norm(x) for x in ("공중화장실", "개방화장실", "공원화장실", "화장실", "간이화장실", "이동식화장실", "장애인화장실")}
for g in GENERIC:
    resolved.pop(g, None)

# ---- load official CSV, fill coords ----
with open(OFFICIAL, encoding="utf-8-sig", newline="") as f:
    rows = list(csv.reader(f))
header, data = rows[0], rows[1:]
i_name = header.index("name"); i_lat = header.index("latitude")
i_lon = header.index("longitude"); i_flag = header.index("missing_coords_flag")

matched = 0
variants_tried = 0
for r in data:
    if r[i_lat].strip():
        continue
    k = norm(r[i_name])
    hit = resolved.get(k)
    if hit is None and not k.endswith(norm("화장실")):
        hit = resolved.get(k + norm("화장실"))  # official '뚝섬유원지' vs OSM '뚝섬유원지화장실'
    if hit is None and k.endswith(norm("화장실")):
        alt = k[:-3]
        if len(alt) >= 3:
            hit = resolved.get(alt)
    if hit:
        r[i_lat], r[i_lon] = f"{hit[0]:.7f}", f"{hit[1]:.7f}"
        r[i_flag] = "OSM_MATCHED"
        matched += 1

with open(OFFICIAL, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(header)
    w.writerows(data)

total = len(data)
print(f"osm_elements={n_osm} osm_unique_names={len(resolved)} ambiguous_names_skipped={ambiguous}")
print(f"official_rows={total} matched={matched} ({matched*100//max(total,1)}%) still_missing={total-matched}")
