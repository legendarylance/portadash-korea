# -*- coding: utf-8 -*-
"""Regenerate finder_payload.json (Seoul app) and korea_payload.json (nationwide app)
from seoul_public_toilets.csv + korea_public_toilets.csv + centroid files.
Rows with coordinates become precise pins; the rest become dong/sgg bubbles."""
import csv, json, os, re
from collections import Counter, defaultdict

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))  # repo root; data files live in data/

H24 = re.compile(r'24\s*시간|상시|항시|연중\s*무휴|24h', re.I)
RANGE = re.compile(r'(\d{1,2})\s*[:시]\s*(\d{0,2})\s*분?\s*[~∼–\-]\s*(\d{1,2})\s*[:시]\s*(\d{0,2})')
def hours(s):
    if not s.strip(): return 0, -1, -1
    if H24.search(s): return 1, -1, -1
    m = RANGE.search(s)
    if m:
        a = int(m.group(1))*60+int(m.group(2) or 0); b = int(m.group(3))*60+int(m.group(4) or 0)
        if b >= 1435 or b == 0: b = 1440
        if 0 <= a < 1440 and 0 < b <= 1440:
            return (1,-1,-1) if (a==0 and b==1440) else (0,a,b)
    return 0, -1, -1
def num(v):
    try: return int(float(v))
    except: return -1
def yn(v):
    v=(v or '').strip().upper(); return 1 if v.startswith('Y') else (0 if v.startswith('N') else 2)
def norm(s): return re.sub(r'[·.\s]', '', s or '')
def gu_of(*ss):
    for s in ss:
        m = re.search(r'([가-힣]+구)(?=\s)', s or '')
        if m: return m.group(1)
    return ''

# ---------- Seoul finder payload ----------
sr = list(csv.reader(open('data/seoul_public_toilets.csv', encoding='utf-8-sig')))
six = {c:i for i,c in enumerate(sr[0])}
def build_common(r, ix):
    hstr = (r[ix['opening_hours']] + ' ' + r[ix['opening_hours_detail']]).strip()
    h24, om, cm = hours(hstr)
    md, mu, fd = num(r[ix['male_disabled_toilets']]), num(r[ix['male_disabled_urinals']]), num(r[ix['female_disabled_toilets']])
    acc = 1 if (max(md,0)>0 or max(mu,0)>0 or max(fd,0)>0) else 0
    return hstr, h24, om, cm, md, fd, acc

pts = []
for r in sr[1:]:
    if not r[six['latitude']].strip(): continue
    hstr, h24, om, cm, md, fd, acc = build_common(r, six)
    pts.append([round(float(r[six['latitude']]),6), round(float(r[six['longitude']]),6),
        r[six['name']], r[six['toilet_type']], r[six['road_address']] or r[six['lot_address']],
        hstr, r[six['managing_agency']], r[six['phone']],
        max(md,0) if md>=0 else -1, max(fd,0) if fd>=0 else -1, acc,
        yn(r[six['diaper_table']]), yn(r[six['emergency_bell']]), yn(r[six['cctv_at_entrance']]),
        h24, om, cm, gu_of(r[six['road_address']], r[six['lot_address']]), r[six['id']],
        num(r[six['male_toilets']]), num(r[six['male_urinals']]), num(r[six['female_toilets']]), r[six['data_reference_date']]])
json.dump(pts, open('data/finder_payload.json','w',encoding='utf-8'), ensure_ascii=False, separators=(',',':'))
print('seoul payload:', len(pts), 'precise')

# ---------- Korea payload ----------
SIDO_FULL = ['전남광주통합특별시','서울특별시','부산광역시','대구광역시','인천광역시','광주광역시','대전광역시','울산광역시','세종특별자치시','경기도','강원특별자치도','강원도','충청북도','충청남도','전라북도','전북특별자치도','전라남도','경상북도','경상남도','제주특별자치도','제주도']
CANON = {'강원도':'강원특별자치도','전라북도':'전북특별자치도','제주도':'제주특별자치도','광주광역시':'전남광주통합특별시','전라남도':'전남광주통합특별시'}
ABBR = {'서울':'서울특별시','부산':'부산광역시','대구':'대구광역시','인천':'인천광역시','광주':'전남광주통합특별시','대전':'대전광역시','울산':'울산광역시','세종':'세종특별자치시','경기':'경기도','강원':'강원특별자치도','충북':'충청북도','충남':'충청남도','전북':'전북특별자치도','전남':'전남광주통합특별시','경북':'경상북도','경남':'경상남도','제주':'제주특별자치도'}
TYPO = {'서을특별시':'서울특별시','서울시':'서울특별시'}
def sido_of(s):
    s = (s or '').strip()
    for t,f in TYPO.items():
        if s.startswith(t): return f, s[len(t):].strip()
    for sd in SIDO_FULL:
        if s.startswith(sd): return CANON.get(sd,sd), s[len(sd):].strip()
    m = re.match(r'([가-힣]{2})\s', s)
    if m and m.group(1) in ABBR: return ABBR[m.group(1)], s[2:].strip()
    return '', s
def sgg_of(rest):
    m = re.match(r'([가-힣]+?[시군구])(?:\s*([가-힣]+구))?', rest)
    if not m: return ''
    sgg = m.group(1)
    if m.group(2) and sgg.endswith('시'): sgg += m.group(2)
    return sgg

exact = {tuple(k.split('|')): tuple(v) for k,v in json.load(open('data/dong_exact.json')).items()}
basem = {tuple(k.split('|')): tuple(v) for k,v in json.load(open('data/dong_base.json')).items()}
C = json.load(open('data/sgg_centroids.json')); P = json.load(open('data/sido_centroids.json'))
P['전남광주통합특별시'] = P.get('전라남도', P.get('광주광역시', (34.9, 126.9)))
Cn = {k.replace(' ',''): v for k,v in C.items()}
Cs = defaultdict(list)
for k,v in C.items(): Cs[k.split('|')[1]].append(v)
OLDSIDO = {'전남광주통합특별시': ['전라남도','광주광역시']}

PAREN = re.compile(r'\(([가-힣0-9]+(?:동|가|읍|면))[0-9가-힣]*\)')
TOKEN = re.compile(r'\s([가-힣0-9]{1,8}?(?:동|읍|면|가))(?=\s|$|\d)')
def dong_of(*addrs):
    for a in addrs:
        m = PAREN.search(a or '')
        if m: return m.group(1)
    for a in addrs:
        for m in TOKEN.finditer(a or ''):
            t = m.group(1)
            if not re.match(r'.*(로|길|시|군|구)$', t): return t
    return ''
def dong_lookup(sido, sgg, dong):
    if not dong: return None
    for sd in [sido] + OLDSIDO.get(sido, []):
        k = (sd, sgg, norm(dong))
        if k in exact: return exact[k]
        if dong.endswith('가') and (sd, sgg, norm(dong)+'동') in exact: return exact[(sd, sgg, norm(dong)+'동')]
        if k in basem: return basem[k]
    return None
def sgg_lookup(sido, sgg):
    for sd in [sido] + OLDSIDO.get(sido, []):
        k = (sd + '|' + sgg).replace(' ','')
        if k in Cn: return Cn[k]
    s2 = sgg.replace(' ','')
    if s2 in Cs and len(Cs[s2]) == 1: return Cs[s2][0]
    return P.get(sido)

kr = list(csv.reader(open('data/korea_public_toilets.csv', encoding='utf-8-sig')))
kix = {c:i for i,c in enumerate(kr[0])}
# duplicate flags: 0 none, 1 exact-clone secondary (hide), 2 exact primary (show w/ count), 3 similar suspect
dupflag = {}
if 'dup_group' in kix:
    from collections import defaultdict as _dd
    _groups = _dd(list)
    for _r in kr[1:]:
        if _r[kix['dup_group']]: _groups[_r[kix['dup_group']]].append(_r)
    def _fx(_r):
        t = 0
        for c in ('male_toilets','female_toilets','male_urinals'):
            v = _r[kix[c]].strip()
            try: t += int(float(v))
            except: pass
        return t
    for _g, _rs in _groups.items():
        if _rs[0][kix['dup_kind']] == 'exact':
            prim = max(_rs, key=_fx)
            for _r in _rs:
                dupflag[_r[kix['id']]] = (2, len(_rs)) if _r is prim else (1, len(_rs))
        else:
            for _r in _rs: dupflag[_r[kix['id']]] = (3, len(_rs))
scoord = {r[six['id']]: (r[six['latitude']], r[six['longitude']]) for r in sr[1:] if r[six['latitude']].strip()}

# region inference (two-pass for typo/abbr rows via municipality-code majority)
code_region = defaultdict(Counter); row_region = []
for r in kr[1:]:
    got = ('','')
    for a in (r[kix['road_address']], r[kix['lot_address']]):
        sd, rest = sido_of(a)
        if sd: got = (sd, sgg_of(rest)); break
    row_region.append(got)

precise, others, regions = [], [], {}
stats = Counter()
for i, r in enumerate(kr[1:]):
    hstr, h24, om, cm, md, fd, acc = build_common(r, kix)
    la = lo = None; src = ''
    if r[kix['id']] in scoord:
        la, lo = map(float, scoord[r[kix['id']]]); src = 'seoul'
    elif r[kix['latitude']].strip():
        la, lo = float(r[kix['latitude']]), float(r[kix['longitude']]); src = 'geocoded'
    sd, sg = row_region[i]
    if la is not None and 33.0 <= la <= 39.5 and 124.0 <= lo <= 132.0:
        precise.append([round(la,6), round(lo,6), r[kix['name']], r[kix['toilet_type']],
            r[kix['road_address']] or r[kix['lot_address']], hstr, acc, yn(r[kix['diaper_table']]),
            h24, om, cm, max(md,0) if md>=0 else -1, max(fd,0) if fd>=0 else -1,
            r[kix['managing_agency']], r[kix['phone']], yn(r[kix['emergency_bell']]), yn(r[kix['cctv_at_entrance']]),
            num(r[kix['male_toilets']]), num(r[kix['male_urinals']]), num(r[kix['female_toilets']]), sd or '기타', r[kix['data_reference_date']], r[kix['id']],
            dupflag.get(r[kix['id']], (0,0))[0], dupflag.get(r[kix['id']], (0,0))[1]])
        stats['precise'] += 1
        continue
    base = [r[kix['name']], r[kix['toilet_type']], r[kix['road_address']] or r[kix['lot_address']],
            hstr, acc, yn(r[kix['diaper_table']]), h24, om, cm]
    if not sd:
        key = 'ZZ|미상'
        if key not in regions: regions[key] = ['지역 미상', 36.2, 127.6]
        stats['unknown'] += 1
    else:
        dong = dong_of(r[kix['lot_address']], r[kix['road_address']])
        hit = dong_lookup(sd, sg, dong) if sg else None
        if hit:
            key = f'{sd}|{sg}|{norm(dong)}'.replace(' ','')
            if key not in regions: regions[key] = [f'{sd} {sg} {dong}', hit[0], hit[1]]
            stats['dong'] += 1
        else:
            cen = sgg_lookup(sd, sg) if sg else P.get(sd)
            if cen is None:
                key = 'ZZ|미상'
                if key not in regions: regions[key] = ['지역 미상', 36.2, 127.6]
                stats['unknown'] += 1
            else:
                key = (f'{sd}|{sg or "기타"}').replace(' ','')
                if key not in regions: regions[key] = [(sd+' '+(sg or '')).strip(), cen[0], cen[1]]
                stats['sgg'] += 1
    others.append(base + [key])

json.dump({'precise': precise, 'others': others, 'regions': regions},
          open('data/korea_payload.json','w',encoding='utf-8'), ensure_ascii=False, separators=(',',':'))
print('korea payload:', dict(stats), '| regions:', len(regions))
