# -*- coding: utf-8 -*-
import json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))  # repo root
pts = json.load(open('data/finder_payload.json', encoding='utf-8'))
payload = json.dumps(pts, ensure_ascii=False, separators=(',',':'))

APP = r'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>서울 화장실 지도 · Seoul Toilet Map</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.css">
<link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.Default.css">
<style>
:root{--g:#1a9850;--r:#999;--u:#74add1;--blue:#2563eb;--bg:#f6f7f9;--line:#e5e7eb}
*{box-sizing:border-box}
html,body{margin:0;height:100%;font-family:'Apple SD Gothic Neo','Malgun Gothic','Noto Sans KR',sans-serif;font-size:14px}
#app{display:flex;height:100%}
#side{width:400px;min-width:340px;display:flex;flex-direction:column;border-right:1px solid var(--line);background:#fff;z-index:1001}
#map{flex:1}
header{padding:12px 14px;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:8px}
header h1{font-size:17px;margin:0;flex:1}
#langBtn,#expBtn{border:1px solid var(--line);background:#fff;border-radius:6px;padding:4px 10px;cursor:pointer;font-size:12px}
#controls{padding:10px 14px;border-bottom:1px solid var(--line)}
#searchRow{display:flex;gap:6px}
#q{flex:1;padding:8px 10px;border:1px solid var(--line);border-radius:8px;font-size:14px}
#nearBtn{border:1px solid var(--line);background:#fff;border-radius:8px;padding:0 12px;cursor:pointer;white-space:nowrap}
#nearBtn.on{background:var(--blue);color:#fff;border-color:var(--blue)}
#chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.chip{border:1px solid var(--line);border-radius:14px;padding:4px 11px;cursor:pointer;background:#fff;font-size:12.5px;user-select:none}
.chip.on{background:var(--blue);color:#fff;border-color:var(--blue)}
#selects{display:flex;gap:6px;margin-top:8px}
#selects select{flex:1;padding:6px;border:1px solid var(--line);border-radius:8px;background:#fff}
#count{padding:8px 14px;color:#555;font-size:12.5px;border-bottom:1px solid var(--line);background:var(--bg)}
#list{flex:1;overflow-y:auto}
.item{padding:10px 14px;border-bottom:1px solid var(--line);cursor:pointer}
.item:hover{background:var(--bg)}
.item .nm{font-weight:600}
.item .ad{color:#666;font-size:12px;margin-top:2px}
.item .meta{margin-top:4px;display:flex;gap:5px;flex-wrap:wrap;align-items:center}
.tag{font-size:11px;border-radius:9px;padding:1px 7px;color:#fff}
.t-acc{background:var(--g)}.t-no{background:var(--r)}.t-unk{background:var(--u)}
.t-open{background:#059669}.t-closed{background:#dc2626}.t-24{background:#7c3aed}
.dist{font-size:11px;color:var(--blue);font-weight:600}
#more{display:block;width:100%;padding:10px;border:0;background:var(--bg);cursor:pointer}
#detail{position:absolute;inset:0;background:#fff;z-index:5;display:none;flex-direction:column;overflow-y:auto}
#detail.open{display:flex}
#dHead{padding:12px 14px;border-bottom:1px solid var(--line);display:flex;gap:8px;align-items:flex-start}
#dHead h2{font-size:16px;margin:0;flex:1}
#dBody{padding:12px 14px}
#dBody table{width:100%;border-spacing:0;font-size:13px}
#dBody td{padding:5px 6px 5px 0;vertical-align:top;border-bottom:1px solid #f1f1f1}
#dBody td:first-child{color:#666;white-space:nowrap;width:88px}
.amen{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}
.am{border:1px solid var(--line);border-radius:8px;padding:6px 10px;font-size:12px;color:#999}
.am.yes{border-color:var(--g);color:var(--g);font-weight:600}
.am.no{border-color:#fca5a5;color:#dc2626}
.am.unk{border-style:dashed;color:#999}
.verify{margin-top:14px;border:1px solid var(--line);border-radius:10px;padding:10px 12px;background:#f8fafc}
.verify button{border:1px solid var(--line);border-radius:8px;padding:7px 16px;cursor:pointer;background:#fff;margin-right:8px}
.verify button.sel{background:var(--blue);color:#fff;border-color:var(--blue)}
.vstate{margin-top:6px;font-size:12px;color:#059669}
.dirs{display:flex;gap:8px;margin-top:12px;flex-wrap:wrap}
.dirs a{flex:1;text-align:center;text-decoration:none;padding:9px 4px;border-radius:8px;font-size:13px;border:1px solid var(--line);color:#333;white-space:nowrap}
.dirs a.k{background:#fee500;border-color:#fee500;color:#000}
.iconBtn{border:0;background:none;font-size:20px;cursor:pointer;line-height:1}
.fav{color:#d1d5db}.fav.on{color:#f59e0b}
#tabs{display:none}
.leaflet-popup-content{margin:10px 12px;font-size:13px}
@media(max-width:760px){
  #side{position:absolute;inset:0;width:100%;min-width:0;display:none}
  #side.show{display:flex}
  #app{position:relative}
  #tabs{display:flex;position:fixed;bottom:0;left:0;right:0;background:#fff;border-top:1px solid var(--line);z-index:2000}
  #tabs button{flex:1;padding:11px 0;border:0;background:#fff;font-size:13px;cursor:pointer}
  #tabs button.on{color:var(--blue);font-weight:700}
}
</style>
</head>
<body>
<div id="app">
  <div id="side">
    <header>
      <h1 data-i="title"></h1>
      <button id="expBtn" title="download verification log">✓⬇</button>
      <button id="langBtn">EN</button>
    </header>
    <div id="controls">
      <div id="searchRow">
        <input id="q" data-ip="search">
        <button id="nearBtn" data-i="near"></button>
      </div>
      <div id="chips"></div>
      <div id="selects">
        <select id="guSel"></select>
        <select id="typeSel"></select>
      </div>
    </div>
    <div id="count"></div>
    <div id="list"></div>
    <div id="detail">
      <div id="dHead">
        <button class="iconBtn" id="dBack">←</button>
        <h2 id="dName"></h2>
        <button class="iconBtn fav" id="dFav">★</button>
      </div>
      <div id="dBody"></div>
    </div>
  </div>
  <div id="map"></div>
</div>
<div id="tabs">
  <button id="tabMap" class="on" data-i="tabMap"></button>
  <button id="tabList" data-i="tabList"></button>
</div>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script src="https://unpkg.com/leaflet.markercluster@1.5.3/dist/leaflet.markercluster.js"></script>
<script>
const D = __DATA__;
// row: 0 lat,1 lon,2 name,3 type,4 addr,5 hours,6 agency,7 phone,8 md,9 fd,10 acc,11 diaper,12 bell,13 cctv,14 h24,15 om,16 cm,17 gu,18 id
const I18N = {
 ko:{title:'서울 공중화장실 지도',search:'이름·주소 검색',near:'내 주변',accessible:'장애인 화장실',openNow:'지금 개방',h24:'24시간',baby:'기저귀교환대',bell:'비상벨',cctv:'CCTV',favs:'즐겨찾기',allGu:'전체 자치구',allType:'전체 유형',found:'개 시설',type:'유형',addr:'주소',hours:'개방시간',agency:'관리기관',phone:'전화',stalls:'장애인 대변기',stallsVal:(m,f)=>`남 ${m<0?'?':m} · 여 ${f<0?'?':f}`,fixtures:'시설 정보',fixturesVal:(mt,mu,ft)=>`남성 대변기 ${mt<0?'?':mt} · 소변기 ${mu<0?'?':mu} / 여성 대변기 ${ft<0?'?':ft}`,open:'개방 중',closed:'닫힘',unknown:'정보없음',acc:'장애인용',noacc:'비장애인만',kakao:'카카오맵 길찾기',naver:'네이버지도',google:'Google 지도',tabMap:'지도',tabList:'목록',noLoc:'위치를 가져올 수 없습니다',m:'m',km:'km',dataAsOf:'데이터 기준일',verifyQ:'이 정보가 맞나요?',vyes:'예',vno:'아니요',vdone:'현장 확인됨',vexport:'확인기록',none:'없음',unknown2:'정보없음'},
 en:{title:'Seoul Public Toilet Map',search:'Search name or address',near:'Near me',accessible:'Accessible',openNow:'Open now',h24:'24 hours',baby:'Baby change',bell:'Emergency bell',cctv:'CCTV',favs:'Favourites',allGu:'All districts',allType:'All types',found:'facilities',type:'Type',addr:'Address',hours:'Hours',agency:'Operator',phone:'Phone',stalls:'Accessible stalls',stallsVal:(m,f)=>`${m<0?'?':m} men's · ${f<0?'?':f} women's`,fixtures:'Facilities',fixturesVal:(mt,mu,ft)=>`Men ${mt<0?'?':mt} toilets · ${mu<0?'?':mu} urinals / Women ${ft<0?'?':ft} toilets`,open:'Open now',closed:'Closed',unknown:'Hours unknown',acc:'Accessible',noacc:'Not accessible',kakao:'KakaoMap directions',naver:'Naver Map',google:'Google Maps',tabMap:'Map',tabList:'List',noLoc:'Could not get your location',m:'m',km:'km',dataAsOf:'Data as of',verifyQ:'Is this information correct?',vyes:'Yes',vno:'No',vdone:'Field-verified',vexport:'Verifications',none:'No',unknown2:'Unknown'}
};
let lang = localStorage.getItem('ktm_lang') || 'ko';
let favs = new Set(JSON.parse(localStorage.getItem('ktm_favs') || '[]'));
let filters = {accessible:false, openNow:false, h24:false, baby:false, bell:false, cctv:false, favs:false};
let gu = '', type = '', query = '', myLoc = null, shown = 200, selected = null;

const T = k => I18N[lang][k];
const now = () => {const d = new Date(); return d.getHours()*60 + d.getMinutes();};
function isOpen(p){
  if (p[14]) return 1;
  if (p[15] < 0) return 2;
  const t = now();
  return (p[15] < p[16] ? (t >= p[15] && t < p[16]) : (t >= p[15] || t < p[16])) ? 1 : 0;
}
function distM(p){ if(!myLoc) return null;
  return Math.hypot((p[0]-myLoc[0])*111000, (p[1]-myLoc[1])*88000); }
function fmtDist(d){ return d==null?'':(d<1000?Math.round(d)+T('m'):(d/1000).toFixed(1)+T('km')); }

function pass(p){
  if (filters.accessible && p[10] !== 1) return false;
  if (filters.openNow && isOpen(p) !== 1) return false;
  if (filters.h24 && !p[14]) return false;
  if (filters.baby && p[11] !== 1) return false;
  if (filters.bell && p[12] !== 1) return false;
  if (filters.cctv && p[13] !== 1) return false;
  if (filters.favs && !favs.has(p[18])) return false;
  if (gu && p[17] !== gu) return false;
  if (type && p[3] !== type) return false;
  if (query){ const q = query.toLowerCase();
    if (!(p[2]+' '+p[4]).toLowerCase().includes(q)) return false; }
  return true;
}
function results(){
  let r = D.filter(pass);
  if (myLoc) r.sort((a,b)=>distM(a)-distM(b));
  return r;
}

// ---- map ----
const map = L.map('map').setView([37.5665,126.978],12);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'&copy; OpenStreetMap'}).addTo(map);
const colors = {1:'#1a9850',0:'#999',2:'#74add1'};
let cluster = null, meMarker = null;
function renderMap(r){
  if (cluster) map.removeLayer(cluster);
  cluster = L.markerClusterGroup({disableClusteringAtZoom:16, chunkedLoading:true});
  for (const p of r){
    const m = L.circleMarker([p[0],p[1]],{radius:6,color:'#fff',weight:1,fillColor:colors[p[10]],fillOpacity:.92});
    m.on('click', ()=>openDetail(p));
    m.bindTooltip(p[2]);
    cluster.addLayer(m);
  }
  map.addLayer(cluster);
}

// ---- list ----
function tagOpen(p){
  if (p[14]) return `<span class="tag t-24">${T('h24')}</span>`;
  const o = isOpen(p);
  return o===2?'':`<span class="tag ${o?'t-open':'t-closed'}">${o?T('open'):T('closed')}</span>`;
}
function renderList(r){
  const el = document.getElementById('list');
  const rows = r.slice(0, shown).map((p,i)=>{
    const acc = p[10]===1?`<span class="tag t-acc">${T('acc')}</span>`:(p[10]===0?`<span class="tag t-no">${T('noacc')}</span>`:'');
    const d = myLoc?`<span class="dist">${fmtDist(distM(p))}</span>`:'';
    return `<div class="item" data-i="${D.indexOf(p)}"><div class="nm">${esc(p[2])} ${favs.has(p[18])?'⭐':''}</div>
    <div class="ad">${esc(p[4])}</div><div class="meta">${acc}${tagOpen(p)}${d}</div></div>`;
  }).join('');
  el.innerHTML = rows + (r.length>shown?`<button id="more">▼ ${r.length-shown}</button>`:'');
  el.querySelectorAll('.item').forEach(it=>it.onclick=()=>openDetail(D[+it.dataset.i]));
  const mb = document.getElementById('more');
  if (mb) mb.onclick = ()=>{shown+=300; update();};
}
function esc(s){return (s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}

// ---- detail ----
function openDetail(p){
  selected = p;
  document.getElementById('dName').textContent = p[2];
  const fav = document.getElementById('dFav');
  fav.className = 'iconBtn fav' + (favs.has(p[18])?' on':'');
  fav.onclick = ()=>{ favs.has(p[18])?favs.delete(p[18]):favs.add(p[18]);
    localStorage.setItem('ktm_favs', JSON.stringify([...favs])); openDetail(p); update(false); };
  const am = (on,label)=>{const c=on===1?'yes':(on===0?'no':'unk');const g=on===1?'✓ ':(on===0?'✗ ':'? ');return `<div class="am ${c}">${g}${label}</div>`;};
  document.getElementById('dBody').innerHTML = `
    <div class="meta" style="display:flex;gap:5px">${p[10]===1?`<span class="tag t-acc">${T('acc')}</span>`:(p[10]===0?`<span class="tag t-no">${T('noacc')}</span>`:'')}${tagOpen(p)}</div>
    <table>
      <tr><td>${T('type')}</td><td>${esc(p[3])||'—'}</td></tr>
      <tr><td>${T('addr')}</td><td>${esc(p[4])||'—'}</td></tr>
      <tr><td>${T('hours')}</td><td>${esc(p[5])||'—'}</td></tr>
      <tr><td>${T('fixtures')}</td><td>${I18N[lang].fixturesVal(p[19],p[20],p[21])}</td></tr>
      <tr><td>${T('stalls')}</td><td>${I18N[lang].stallsVal(p[8],p[9])}</td></tr>
      <tr><td>${T('agency')}</td><td>${esc(p[6])||'—'}</td></tr>
      <tr><td>${T('phone')}</td><td>${esc(p[7])||'—'}</td></tr>
      <tr><td>${T('dataAsOf')}</td><td>${esc(p[22])||'—'}</td></tr>
    </table>
    <div class="amen">${am(p[11],T('baby'))}${am(p[12],T('bell'))}${am(p[13],T('cctv'))}</div>
    <div class="dirs">
      <a class="k" target="_blank" href="https://map.kakao.com/link/to/${encodeURIComponent(p[2])},${p[0]},${p[1]}">${T('kakao')}</a>
      <a target="_blank" href="https://map.naver.com/?lng=${p[1]}&lat=${p[0]}&title=${encodeURIComponent(p[2])}">${T('naver')}</a>
      <a target="_blank" href="https://www.google.com/maps/dir/?api=1&destination=${p[0]},${p[1]}">${T('google')}</a>
    </div>
    <div class="verify" id="vbox"></div>`;
  renderVerify(p);
  document.getElementById('detail').classList.add('open');
  document.getElementById('side').classList.add('show');
  map.setView([p[0],p[1]], Math.max(map.getZoom(),16));
}
document.getElementById('dBack').onclick = ()=>document.getElementById('detail').classList.remove('open');
function getV(){ try{return JSON.parse(localStorage.getItem('ktm_verif')||'{}');}catch(e){return {};} }
function renderVerify(p){
  const V = getV(), v = V[p[18]];
  const box = document.getElementById('vbox');
  box.innerHTML = `<div style="font-weight:600;margin-bottom:7px">${T('verifyQ')}</div>
    <button id="vy" class="${v&&v.v===1?'sel':''}">${T('vyes')}</button>
    <button id="vn" class="${v&&v.v===0?'sel':''}">${T('vno')}</button>
    ${v?`<div class="vstate">✓ ${T('vdone')} · ${v.t.slice(0,16).replace('T',' ')}</div>`:''}`;
  const save = (val)=>{ const V2=getV(); V2[p[18]]={v:val,t:new Date().toISOString(),n:p[2]};
    localStorage.setItem('ktm_verif', JSON.stringify(V2)); renderVerify(p); };
  document.getElementById('vy').onclick = ()=>save(1);
  document.getElementById('vn').onclick = ()=>save(0);
}
document.getElementById('expBtn').onclick = ()=>{
  const V = getV(); const rows = [['id','name','verdict','timestamp']];
  for (const [id, v] of Object.entries(V)) rows.push([id, '"'+(v.n||'').replace(/"/g,'""')+'"', v.v===1?'correct':'incorrect', v.t]);
  const blob = new Blob(['\ufeff'+rows.map(r=>r.join(',')).join('\n')], {type:'text/csv'});
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob);
  a.download = 'verifications.csv'; a.click();
};

// ---- controls ----
const CHIPS = ['accessible','openNow','h24','baby','bell','cctv','favs'];
function buildControls(){
  document.getElementById('chips').innerHTML = CHIPS.map(c=>`<span class="chip ${filters[c]?'on':''}" data-c="${c}">${T(c)}</span>`).join('');
  document.querySelectorAll('.chip').forEach(ch=>ch.onclick=()=>{filters[ch.dataset.c]=!filters[ch.dataset.c]; shown=200; update();});
  const gus = [...new Set(D.map(p=>p[17]).filter(Boolean))].sort();
  document.getElementById('guSel').innerHTML = `<option value="">${T('allGu')}</option>`+gus.map(g=>`<option ${g===gu?'selected':''}>${g}</option>`).join('');
  const types = [...new Set(D.map(p=>p[3]).filter(Boolean))].sort();
  document.getElementById('typeSel').innerHTML = `<option value="">${T('allType')}</option>`+types.map(t=>`<option ${t===type?'selected':''}>${t}</option>`).join('');
  document.querySelectorAll('[data-i]').forEach(el=>{if(I18N[lang][el.dataset.i])el.textContent=T(el.dataset.i);});
  document.querySelectorAll('[data-ip]').forEach(el=>el.placeholder=T(el.dataset.ip));
  document.getElementById('langBtn').textContent = lang==='ko'?'EN':'한국어';
}
document.getElementById('guSel').onchange = e=>{gu=e.target.value; shown=200; update();};
document.getElementById('typeSel').onchange = e=>{type=e.target.value; shown=200; update();};
document.getElementById('q').oninput = e=>{query=e.target.value.trim(); shown=200; update(false);};
document.getElementById('langBtn').onclick = ()=>{lang=lang==='ko'?'en':'ko'; localStorage.setItem('ktm_lang',lang); buildControls(); update(false); if(selected)openDetail(selected);};
document.getElementById('nearBtn').onclick = ()=>{
  const b = document.getElementById('nearBtn');
  if (myLoc){ myLoc=null; b.classList.remove('on'); if(meMarker){map.removeLayer(meMarker);meMarker=null;} update(); return; }
  navigator.geolocation.getCurrentPosition(pos=>{
    myLoc=[pos.coords.latitude,pos.coords.longitude]; b.classList.add('on');
    meMarker=L.circleMarker(myLoc,{radius:8,fillColor:'#2563eb',color:'#fff',weight:2,fillOpacity:1}).addTo(map);
    map.setView(myLoc,15); update();
  }, ()=>alert(T('noLoc')));
};
// mobile tabs
document.getElementById('tabMap').onclick=()=>{document.getElementById('side').classList.remove('show');setTab('tabMap');};
document.getElementById('tabList').onclick=()=>{document.getElementById('side').classList.add('show');document.getElementById('detail').classList.remove('open');setTab('tabList');};
function setTab(id){document.querySelectorAll('#tabs button').forEach(b=>b.classList.toggle('on',b.id===id));}

function update(redrawMap=true){
  const r = results();
  document.getElementById('count').textContent = `${r.length.toLocaleString()} ${T('found')}`;
  renderList(r);
  if (redrawMap) renderMap(r);
}
buildControls();
update();
</script>
</body>
</html>'''

open('apps/seoul_toilet_finder.html','w',encoding='utf-8').write(APP.replace('__DATA__', payload))
import os
print('written', os.path.getsize('seoul_toilet_finder.html')//1024, 'KB')
