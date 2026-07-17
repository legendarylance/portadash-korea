#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Geocode missing coordinates in the Korean public toilet CSVs.
Works with Naver Cloud Platform or Kakao Developers geocoding APIs.
Uses only the Python standard library - no installs needed.

SETUP (one of the two):

  Naver Cloud Platform (console.ncloud.com -> Services -> Maps -> create app):
    export NAVER_KEY_ID="your-client-id"
    export NAVER_KEY="your-client-secret"

  Kakao Developers (developers.kakao.com -> My Application -> REST API key):
    export KAKAO_KEY="your-rest-api-key"

  Google Maps Platform (console.cloud.google.com -> enable Geocoding API):
    export GOOGLE_KEY="your-api-key"

USAGE:
    python3 geocode_toilets.py seoul_public_toilets.csv
    -> writes seoul_public_toilets_geocoded.csv next to the input

  Safe to interrupt and re-run: already-geocoded output is reused.
"""
import csv, json, os, sys, time, urllib.parse, urllib.request

NAVER_HOSTS = [
    "https://maps.apigw.ntruss.com/map-geocode/v2/geocode",       # current
    "https://naveropenapi.apigw.ntruss.com/map-geocode/v2/geocode",  # legacy
]
KAKAO_URL = "https://dapi.kakao.com/v2/local/search/address.json"

def korea_bounds(lat, lon):
    return 33.0 <= lat <= 39.5 and 124.0 <= lon <= 132.0

def naver_geocode(addr, kid, key):
    q = urllib.parse.urlencode({"query": addr})
    headers = {
        "x-ncp-apigw-api-key-id": kid, "x-ncp-apigw-api-key": key,
        "X-NCP-APIGW-API-KEY-ID": kid, "X-NCP-APIGW-API-KEY": key,
        "Accept": "application/json",
    }
    for host in NAVER_HOSTS:
        try:
            req = urllib.request.Request(host + "?" + q, headers=headers)
            with urllib.request.urlopen(req, timeout=10) as r:
                d = json.loads(r.read().decode())
            a = d.get("addresses") or []
            if a:
                return float(a[0]["y"]), float(a[0]["x"])
            return None
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 404) and host != NAVER_HOSTS[-1]:
                continue  # try legacy host
            if e.code == 429:
                time.sleep(2); return naver_geocode(addr, kid, key)
            return None
        except Exception:
            return None
    return None

def google_geocode(addr, key):
    q = urllib.parse.urlencode({"address": addr, "region": "kr",
                                "language": "ko", "key": key})
    url = "https://maps.googleapis.com/maps/api/geocode/json?" + q
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            d = json.loads(r.read().decode())
        if d.get("status") == "OVER_QUERY_LIMIT":
            time.sleep(2); return google_geocode(addr, key)
        res = d.get("results") or []
        if res:
            # reject country/city-level fallbacks - only accept precise-ish hits
            if res[0].get("geometry", {}).get("location_type") in ("APPROXIMATE",):
                types = res[0].get("types", [])
                if not any(t in types for t in ("street_address", "premise", "subpremise", "establishment", "point_of_interest")):
                    return None
            loc = res[0]["geometry"]["location"]
            return float(loc["lat"]), float(loc["lng"])
    except Exception:
        pass
    return None

def kakao_geocode(addr, key):
    q = urllib.parse.urlencode({"query": addr})
    req = urllib.request.Request(KAKAO_URL + "?" + q,
                                 headers={"Authorization": "KakaoAK " + key})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            d = json.loads(r.read().decode())
        docs = d.get("documents") or []
        if docs:
            return float(docs[0]["y"]), float(docs[0]["x"])
    except urllib.error.HTTPError as e:
        if e.code == 429:
            time.sleep(2); return kakao_geocode(addr, key)
    except Exception:
        pass
    return None

def main():
    if len(sys.argv) < 2:
        sys.exit("usage: python3 geocode_toilets.py <csv file>")
    src = sys.argv[1]
    out = src.replace(".csv", "_geocoded.csv")

    nid, nkey = os.environ.get("NAVER_KEY_ID"), os.environ.get("NAVER_KEY")
    kkey = os.environ.get("KAKAO_KEY")
    if nid and nkey:
        provider, geocode = "naver", lambda a: naver_geocode(a, nid, nkey)
    elif kkey:
        provider, geocode = "kakao", lambda a: kakao_geocode(a, kkey)
    elif os.environ.get("GOOGLE_KEY"):
        gkey = os.environ["GOOGLE_KEY"]
        provider, geocode = "google", lambda a: google_geocode(a, gkey)
    else:
        sys.exit("Set NAVER_KEY_ID + NAVER_KEY, or KAKAO_KEY, or GOOGLE_KEY (see header of this file).")

    # resume support: load previous output if present
    done = {}
    if os.path.exists(out):
        with open(out, encoding="utf-8-sig", newline="") as f:
            prev = list(csv.reader(f))
        pix = {c: i for i, c in enumerate(prev[0])}
        for r in prev[1:]:
            if r[pix["latitude"]].strip():
                done[r[pix["id"]]] = (r[pix["latitude"]], r[pix["longitude"]], r[pix["coord_source"]])
        print(f"resuming: {len(done)} rows already have coordinates in {out}")

    with open(src, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    h, data = rows[0], rows[1:]
    ix = {c: i for i, c in enumerate(h)}
    todo = [r for r in data if not r[ix["latitude"]].strip() and r[ix["id"]] not in done]
    print(f"provider={provider} | rows={len(data)} | to geocode={len(todo)}")

    ok = fail = 0
    t0 = time.time()
    for n, r in enumerate(todo, 1):
        addr = r[ix["road_address"]].strip() or r[ix["lot_address"]].strip()
        hit = geocode(addr) if addr else None
        if hit is None and r[ix["lot_address"]].strip() and addr != r[ix["lot_address"]].strip():
            hit = geocode(r[ix["lot_address"]].strip())
        if hit and korea_bounds(*hit):
            done[r[ix["id"]]] = (f"{hit[0]:.7f}", f"{hit[1]:.7f}", provider + "_geocode")
            ok += 1
        else:
            fail += 1
        if n % 100 == 0:
            rate = n / (time.time() - t0)
            print(f"  {n}/{len(todo)}  ok={ok} fail={fail}  eta={int((len(todo)-n)/rate)}s")
        time.sleep(0.12)  # stay well under rate limits

    for r in data:
        if r[ix["id"]] in done and not r[ix["latitude"]].strip():
            la, lo, srcname = done[r[ix["id"]]]
            r[ix["latitude"]], r[ix["longitude"]] = la, lo
            r[ix["coord_source"]] = srcname
            r[ix["missing_coords_flag"]] = ""

    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(h)
        w.writerows(data)

    have = sum(1 for r in data if r[ix["latitude"]].strip())
    print(f"\ndone: geocoded {ok}, failed {fail}")
    print(f"{out}: {have}/{len(data)} rows now have coordinates ({have*100//len(data)}%)")

if __name__ == "__main__":
    main()
