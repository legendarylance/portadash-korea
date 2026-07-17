# -*- coding: utf-8 -*-
"""Process Korean national public toilet standard data (공중화장실정보).
Input: raw CSV from file.localdata.go.kr (encoding: cp949/euc-kr or utf-8)
Output: korea_public_toilets.csv, seoul_public_toilets.csv (UTF-8 with BOM)
"""
import csv, sys, io, os

RAW = sys.argv[1]
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else "."

# ---- encoding detection: try utf-8-sig, then cp949 ----
def read_rows(path):
    for enc in ("utf-8-sig", "cp949", "euc-kr"):
        try:
            with open(path, encoding=enc, newline="") as f:
                sample = f.read(200000)
                if "화장실" not in sample:
                    continue
            with open(path, encoding=enc, newline="") as f:
                return list(csv.reader(f)), enc
        except (UnicodeDecodeError, LookupError):
            continue
    raise SystemExit("Could not decode file with utf-8/cp949/euc-kr")

rows, enc = read_rows(RAW)
header = rows[0]
data = [r for r in rows[1:] if any(c.strip() for c in r)]
print(f"encoding={enc} columns={len(header)} rows={len(data)}")

idx = {name: i for i, name in enumerate(header)}

# column map: output English header -> Korean source column
COLMAP = [
    ("name",                    "화장실명"),
    ("toilet_type",             "구분명"),
    ("road_address",            "소재지도로명주소"),
    ("lot_address",             "소재지지번주소"),
    ("latitude",                "WGS84위도"),
    ("longitude",               "WGS84경도"),
    ("male_disabled_toilets",   "남성용-장애인용대변기수"),
    ("male_disabled_urinals",   "남성용-장애인용소변기수"),
    ("female_disabled_toilets", "여성용-장애인용대변기수"),
    ("opening_hours",           "개방시간"),
    ("opening_hours_detail",    "개방시간상세"),
    ("managing_agency",         "관리기관명"),
    ("phone",                   "전화번호"),
    ("ownership",               "화장실소유구분명"),
    ("emergency_bell",          "비상벨설치여부"),
    ("cctv_at_entrance",        "화장실입구CCTV설치유무"),
    ("diaper_table",            "기저귀교환대유무"),
    ("data_reference_date",     "데이터기준일자"),
]
missing = [k for _, k in COLMAP if k not in idx]
if missing:
    print("WARNING missing source columns:", missing)

def get(r, kcol):
    i = idx.get(kcol)
    if i is None or i >= len(r):
        return ""
    return r[i].strip()

def valid_coord(lat, lon):
    try:
        la, lo = float(lat), float(lon)
    except ValueError:
        return False
    return 33.0 <= la <= 39.5 and 124.0 <= lo <= 132.0  # Korea bounds

out_header = [en for en, _ in COLMAP] + ["missing_coords_flag"]

def make_row(r):
    vals = [get(r, k) for _, k in COLMAP]
    lat, lon = get(r, "WGS84위도"), get(r, "WGS84경도")
    flag = "" if valid_coord(lat, lon) else "REVIEW"
    return vals + [flag]

korea, seoul = [], []
for r in data:
    row = make_row(r)
    korea.append(row)
    addr = get(r, "소재지도로명주소") + " " + get(r, "소재지지번주소")
    if "서울특별시" in addr:
        seoul.append(row)

def write_csv(path, rows_):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(out_header)
        w.writerows(rows_)

write_csv(os.path.join(OUTDIR, "korea_public_toilets.csv"), korea)
write_csv(os.path.join(OUTDIR, "seoul_public_toilets.csv"), seoul)

# ---- summary stats ----
def stats(rows_, label):
    n = len(rows_)
    li = out_header.index("latitude"); fi = out_header.index("missing_coords_flag")
    mdi = out_header.index("male_disabled_toilets"); fdi = out_header.index("female_disabled_toilets")
    coords = sum(1 for r in rows_ if r[fi] == "")
    acc_pop = sum(1 for r in rows_ if r[mdi] != "" or r[fdi] != "")
    acc_yes = 0
    for r in rows_:
        try:
            if int(r[mdi] or 0) > 0 or int(r[fdi] or 0) > 0:
                acc_yes += 1
        except ValueError:
            pass
    print(f"[{label}] total={n} with_coords={coords} ({coords*100//max(n,1)}%) "
          f"accessibility_field_populated={acc_pop} has_disabled_toilet={acc_yes}")

stats(korea, "KOREA")
stats(seoul, "SEOUL")
