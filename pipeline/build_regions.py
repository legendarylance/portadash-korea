# -*- coding: utf-8 -*-
"""Build hierarchical region index (sido > sgg > dong) from korea payload precise rows.
Centroids = mean of member facility coords; zoom level from coordinate span."""
import json, os, re
from collections import defaultdict

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))  # repo root; data files live in data/
pay = json.load(open('data/korea_payload.json', encoding='utf-8'))
P = pay['precise']
SIDO_STRIP = ['전남광주통합특별시','서울특별시','부산광역시','대구광역시','인천광역시','광주광역시','대전광역시','울산광역시','세종특별자치시','경기도','강원특별자치도','강원도','충청북도','충청남도','전라북도','전북특별자치도','전라남도','경상북도','경상남도','제주특별자치도','제주도','서을특별시','서울시']
PAREN = re.compile(r'\(([가-힣0-9]+(?:동|가|읍|면))[0-9가-힣]*\)')
TOKEN = re.compile(r'\s([가-힣0-9]{1,8}?(?:동|읍|면|가))(?=\s|$|\d)')
SGG = re.compile(r'^\s*([가-힣]+?[시군구])(?:\s*([가-힣]+구))?')

def parse(addr):
    a = (addr or '').strip()
    for sd in SIDO_STRIP:
        if a.startswith(sd): a = a[len(sd):].strip(); break
    m = SGG.match(a)
    sgg = ''
    if m:
        sgg = m.group(1)
        if m.group(2) and sgg.endswith('시'): sgg += ' ' + m.group(2)
    dong = ''
    pm = PAREN.search(addr or '')
    if pm: dong = pm.group(1)
    else:
        for tm in TOKEN.finditer(' ' + a):
            t = tm.group(1)
            if not re.match(r'.*(로|길|시|군|구)$', t): dong = t; break
    return sgg, dong

class Node:
    __slots__=('la','lo','n','mins','maxs','kids')
    def __init__(self): self.la=0;self.lo=0;self.n=0;self.mins=[99,199];self.maxs=[0,0];self.kids=defaultdict(Node)
    def add(self, la, lo):
        self.la+=la;self.lo+=lo;self.n+=1
        self.mins[0]=min(self.mins[0],la);self.mins[1]=min(self.mins[1],lo)
        self.maxs[0]=max(self.maxs[0],la);self.maxs[1]=max(self.maxs[1],lo)
    def c(self):
        span=max(self.maxs[0]-self.mins[0],(self.maxs[1]-self.mins[1])*0.8)
        lvl = 11 if span>2 else 10 if span>.9 else 9 if span>.45 else 8 if span>.22 else 7 if span>.09 else 6 if span>.035 else 5
        return [round(self.la/self.n,5), round(self.lo/self.n,5), lvl, self.n]

root = defaultdict(Node)
for p in P:
    if len(p) > 23 and p[23] == 1: continue
    sido = p[20]
    if not sido or sido=='기타': continue
    sgg, dong = parse(p[4])
    nd = root[sido]; nd.add(p[0],p[1])
    if sgg:
        g = nd.kids[sgg]; g.add(p[0],p[1])
        if dong: g.kids[dong].add(p[0],p[1])

out = {}
for sido, nd in sorted(root.items()):
    gus = {}
    for sgg, g in sorted(nd.kids.items()):
        if g.n < 2: continue
        dongs = {d: dn.c() for d, dn in sorted(g.kids.items()) if dn.n >= 2}
        gus[sgg] = {'c': g.c(), 'd': dongs}
    out[sido] = {'c': nd.c(), 'g': gus}

json.dump(out, open('regions_index.json','w',encoding='utf-8'), ensure_ascii=False, separators=(',',':'))
import os
n_sgg = sum(len(v['g']) for v in out.values())
n_dong = sum(len(g['d']) for v in out.values() for g in v['g'].values())
print(f'regions index: {len(out)} sido, {n_sgg} sgg, {n_dong} dong | {os.path.getsize("regions_index.json")//1024} KB')
