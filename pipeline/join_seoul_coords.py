# -*- coding: utf-8 -*-
"""Fill coordinates in seoul_public_toilets.csv from Seoul OA-22586 coord file,
then OSM name-join as gap filler. Adds coord_source column.
Usage: join_seoul_coords.py seoul_public_toilets.csv seoul_coords.csv seoul_osm.txt
"""
import csv, sys, re, math
from collections import defaultdict

OFFICIAL, COORDS, OSM = sys.argv[1], sys.argv[2], sys.argv[3]

def norm(s):
    s = (s or "").strip().strip("|")
    s = re.sub(r"\s+", "", s)
    s = re.sub(r"[()\[\]·.,\-_']", "", s)
    return s

def valid(lat, lon):
    try:
        la, lo = float(lat), float(lon)
    except (ValueError, TypeError):
        return None
    if 37.3 <= la <= 37.8 and 126.6 <= lo <= 127.3:  # Seoul bounds
        return (la, lo)
    return None

# ---- load OA-22586 coords ----
by_road, by_lot, by_bldg = defaultdict(list), defaultdict(list), defaultdict(list)
n = 0
with open(COORDS, encoding="cp949", newline="") as f:
    rd = csv.DictReader(f)
    for r in rd:
        c = valid(r.get("y 좌표"), r.get("x 좌표"))
        if not c:
            continue
        n += 1
        ra, la_, b = norm(r.get("도로명주소")), norm(r.get("지번주소")), norm(r.get("건물명"))
        if len(ra) > 8: by_road[ra].append(c)
        if len(la_) > 8: by_lot[la_].append(c)
        if len(b) >= 3: by_bldg[b].append(c)

def close(pts):
    return all(math.hypot((pts[0][0]-p[0])*111000, (pts[0][1]-p[1])*88000) < 500 for p in pts)

def resolve(d):
    out = {}
    for k, pts in d.items():
        if len(pts) == 1:
            out[k] = pts[0]
        elif close(pts):
            out[k] = (sum(p[0] for p in pts)/len(pts), sum(p[1] for p in pts)/len(pts))
    return out

R, L, B = resolve(by_road), resolve(by_lot), resolve(by_bldg)

# ---- load OSM name lookup (gap filler) ----
osm = defaultdict(list)
with open(OSM, encoding="utf-8") as f:
    for line in f:
        p = line.rstrip("\n").split("|")
        if len(p) < 4:
            continue
        c = valid(p[1], p[2])
        if not c:
            continue
        for nm in p[3:]:
            k = norm(nm)
            if len(k) >= 3:
                osm[k].append(c)
GENERIC = {norm(x) for x in ("공중화장실","개방화장실","공원화장실","화장실","간이화장실","이동식화장실","장애인화장실")}
O = {k: v for k, v in resolve(osm).items() if k not in GENERIC}

# ---- fill official CSV ----
with open(OFFICIAL, encoding="utf-8-sig", newline="") as f:
    rows = list(csv.reader(f))
header, data = rows[0], rows[1:]
ix = {c: i for i, c in enumerate(header)}
if "coord_source" not in ix:
    header.append("coord_source")
    for r in data:
        r.append("")
    ix["coord_source"] = len(header) - 1

stats = defaultdict(int)
for r in data:
    if r[ix["latitude"]].strip():
        r[ix["coord_source"]] = "official"
        stats["official"] += 1
        continue
    road, lot, nm = norm(r[ix["road_address"]]), norm(r[ix["lot_address"]]), norm(r[ix["name"]])
    hit, src = None, None
    if road and road in R: hit, src = R[road], "seoul_oa22586_road_addr"
    elif lot and lot in L: hit, src = L[lot], "seoul_oa22586_lot_addr"
    elif nm and nm in B:   hit, src = B[nm], "seoul_oa22586_building_name"
    elif nm and nm in O:   hit, src = O[nm], "osm_name"
    elif nm and (nm + norm("화장실")) in O: hit, src = O[nm + norm("화장실")], "osm_name"
    if hit:
        r[ix["latitude"]], r[ix["longitude"]] = f"{hit[0]:.7f}", f"{hit[1]:.7f}"
        r[ix["missing_coords_flag"]] = ""
        r[ix["coord_source"]] = src
        stats[src] += 1
    else:
        r[ix["missing_coords_flag"]] = "REVIEW"
        stats["unmatched"] += 1

with open(OFFICIAL, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(header)
    w.writerows(data)

print(f"coord_file_rows_with_valid_coords={n} road_keys={len(R)} lot_keys={len(L)} bldg_keys={len(B)} osm_keys={len(O)}")
total = len(data)
got = total - stats["unmatched"]
print(dict(stats))
print(f"total={total} with_coords={got} ({got*100//total}%) unmatched={stats['unmatched']}")
