# -*- coding: utf-8 -*-
import json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))  # repo root
pay = json.load(open('data/korea_payload.json', encoding='utf-8'))
payload = json.dumps(pay, ensure_ascii=False, separators=(',',':'))

APP = r'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>대한민국 공중화장실 지도 · Korea Public Toilet Map (POC)</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.css">
<link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.Default.css">
<style>
:root{--g:#1a9850;--blue:#2563eb;--bg:#f6f7f9;--line:#e5e7eb}
*{box-sizing:border-box}
html,body{margin:0;height:100%;font-family:'Apple SD Gothic Neo','Malgun Gothic','Noto Sans KR',sans-serif;font-size:14px}
#app{display:flex;height:100%}
#side{width:410px;min-width:340px;display:flex;flex-direction:column;border-right:1px solid var(--line);background:#fff;z-index:1001;position:relative}
#map{flex:1}
header{padding:11px 14px;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:8px}
header h1{font-size:16px;margin:0;flex:1}
#langBtn{border:1px solid var(--line);background:#fff;border-radius:6px;padding:4px 10px;cursor:pointer;font-size:12px}
#stats{padding:8px 14px;background:var(--bg);border-bottom:1px solid var(--line);font-size:12px;color:#444;line-height:1.5}
#controls{padding:10px 14px;border-bottom:1px solid var(--line)}
#q{width:100%;padding:8px 10px;border:1px solid var(--line);border-radius:8px;font-size:14px}
#chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:9px}
.chip{border:1px solid var(--line);border-radius:14px;padding:4px 11px;cursor:pointer;background:#fff;font-size:12.5px;user-select:none}
.chip.on{background:var(--blue);color:#fff;border-color:var(--blue)}
#sidoSel{width:100%;margin-top:8px;padding:6px;border:1px solid var(--line);border-radius:8px;background:#fff}
#crumb{padding:8px 14px;border-bottom:1px solid var(--line);background:var(--bg);font-size:12.5px;display:none}
#crumb a{color:var(--blue);cursor:pointer;text-decoration:none}
#list{flex:1;overflow-y:auto}
.item{padding:9px 14px;border-bottom:1px solid var(--line);cursor:pointer}
.item:hover{background:var(--bg)}
.item .nm{font-weight:600;font-size:13.5px}
.item .ad{color:#666;font-size:12px;margin-top:2px}
.item .meta{margin-top:3px;display:flex;gap:5px;flex-wrap:wrap;align-items:center}
.rg .nm{display:flex;justify-content:space-between}
.rg .cnt{color:var(--blue)}
.bar{height:5px;background:#eee;border-radius:3px;margin-top:5px;overflow:hidden}
.bar i{display:block;height:100%;background:var(--g)}
.tag{font-size:11px;border-radius:9px;padding:1px 7px;color:#fff}
.t-acc{background:var(--g)}.t-no{background:#999}.t-open{background:#059669}.t-closed{background:#dc2626}.t-24{background:#7c3aed}.t-pin{background:#0ea5e9}.t-apx{background:#f59e0b}
#more{display:block;width:100%;padding:10px;border:0;background:var(--bg);cursor:pointer}
#detail{position:absolute;inset:0;background:#fff;z-index:5;display:none;flex-direction:column;overflow-y:auto}
#detail.open{display:flex}
#dHead{padding:12px 14px;border-bottom:1px solid var(--line);display:flex;gap:8px;align-items:flex-start}
#dHead h2{font-size:16px;margin:0;flex:1}
#dBody{padding:12px 14px}
#dBody table{width:100%;border-spacing:0;font-size:13px}
#dBody td{padding:5px 6px 5px 0;vertical-align:top;border-bottom:1px solid #f1f1f1}
#dBody td:first-child{color:#666;white-space:nowrap;width:92px}
.dirs{display:flex;gap:8px;margin-top:12px;flex-wrap:wrap}
.dirs a{flex:1;text-align:center;text-decoration:none;padding:9px 4px;border-radius:8px;font-size:13px;border:1px solid var(--line);color:#333;white-space:nowrap}
.dirs a.k{background:#fee500;border-color:#fee500;color:#000}
.iconBtn{border:0;background:none;font-size:20px;cursor:pointer;line-height:1}
.note{background:#fff7ed;border:1px solid #fed7aa;border-radius:8px;padding:8px 10px;font-size:12px;color:#9a3412;margin-top:10px}
.amen{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}
.am{border:1px solid var(--line);border-radius:8px;padding:6px 10px;font-size:12px;color:#999}
.am.yes{border-color:var(--g);color:var(--g);font-weight:600}
.am.no{border-color:#fca5a5;color:#dc2626}
.am.unk{border-style:dashed}
@media(max-width:760px){
  #side{position:absolute;inset:0;width:100%;min-width:0}
  #side.hid{display:none}
  #mapToggle{position:fixed;bottom:14px;left:50%;transform:translateX(-50%);z-index:2000;background:var(--blue);color:#fff;border:0;border-radius:20px;padding:10px 22px;font-size:14px;box-shadow:0 2px 8px rgba(0,0,0,.3)}
}
#mapToggle{display:none}
@media(max-width:760px){#mapToggle{display:block}}
</style>
</head>
<body>
<div id="app">
  <div id="side">
    <header><h1 data-i="title"></h1><button id="langBtn">EN</button></header>
    <div id="stats"></div>
    <div id="controls">
      <input id="q" data-ip="search">
      <div id="chips"></div>
      <select id="sidoSel"></select>
    </div>
    <div id="crumb"></div>
    <div id="list"></div>
    <div id="detail">
      <div id="dHead"><button class="iconBtn" id="dBack">←</button><h2 id="dName"></h2></div>
      <div id="dBody"></div>
    </div>
  </div>
  <div id="map"></div>
</div>
<button id="mapToggle" data-i="showMap"></button>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script src="https://unpkg.com/leaflet.markercluster@1.5.3/dist/leaflet.markercluster.js"></script>
<script>
const DATA = __DATA__;
const PR = DATA.precise, OT = DATA.others, RG = DATA.regions;
// PR: 0lat 1lon 2name 3type 4addr 5hours 6acc 7diaper 8h24 9om 10cm 11md 12fd 13agency 14phone 15bell 16cctv
// OT: 0name 1type 2addr 3hours 4acc 5diaper 6h24 7om 8cm 9regionKey
const I18N = {
 ko:{title:'대한민국 공중화장실 지도 (POC)',search:'이름·주소 검색',accessible:'장애인 화장실',openNow:'지금 개방',h24:'24시간',baby:'기저귀교환대',bell:'비상벨',cctv:'CCTV',dataAsOf:'데이터 기준일',found:'개 시설',regions:'개 지역',type:'유형',addr:'주소',hours:'개방시간',agency:'관리기관',phone:'전화',stalls:'장애인 대변기',fixtures:'시설 정보',fxv:(mt,mu,ft)=>`남성 대변기 ${mt<0?'?':mt} · 소변기 ${mu<0?'?':mu} / 여성 대변기 ${ft<0?'?':ft}`,open:'개방 중',closed:'닫힘',acc:'장애인용',noacc:'비장애인만',precise:'정확한 위치',approx:'대략적 위치(시군구)',kakao:'카카오맵 길찾기',google:'Google 지도',back:'전체 지역',apxNote:'이 시설의 좌표는 아직 확보되지 않아 시군구 단위로만 표시됩니다.',stats:(t,p,r)=>`전국 ${t.toLocaleString()}개 시설 · 정밀좌표 ${p.toLocaleString()}개(서울) · ${r}개 시군구`,showMap:'지도 보기',showList:'목록 보기',allSido:'전체 시·도',unknownR:'지역 미상'},
 en:{title:'Korea Public Toilet Map (POC)',search:'Search name or address',accessible:'Accessible',openNow:'Open now',h24:'24 hours',baby:'Baby change',bell:'Emergency bell',cctv:'CCTV',dataAsOf:'Data as of',found:'facilities',regions:'regions',type:'Type',addr:'Address',hours:'Hours',agency:'Operator',phone:'Phone',stalls:'Accessible stalls',fixtures:'Facilities',fxv:(mt,mu,ft)=>`Men ${mt<0?'?':mt} toilets · ${mu<0?'?':mu} urinals / Women ${ft<0?'?':ft} toilets`,open:'Open now',closed:'Closed',acc:'Accessible',noacc:'Not accessible',precise:'Exact location',approx:'Approx. (district level)',kakao:'KakaoMap directions',google:'Google Maps',back:'All regions',apxNote:'Exact coordinates are not yet available for this facility - shown at district level only.',stats:(t,p,r)=>`${t.toLocaleString()} facilities nationwide · ${p.toLocaleString()} precisely mapped (Seoul) · ${r} districts`,showMap:'Show map',showList:'Show list',allSido:'All provinces',unknownR:'Unknown region'}
};
let lang = localStorage.getItem('ktm_lang') || 'ko';
let filters = {accessible:false, openNow:false, h24:false, baby:false};
let sido = '', query = '', regionKey = null, shown = 300;
const T = k => I18N[lang][k];
const now = () => {const d = new Date(); return d.getHours()*60 + d.getMinutes();};

function passRow(acc, dia, h24, om, cm){
  if (filters.accessible && acc !== 1) return false;
  if (filters.baby && dia !== 1) return false;
  if (filters.h24 && !h24) return false;
  if (filters.openNow){
    if (h24) return true;
    if (om < 0) return false;
    const t = now();
    if (!(om < cm ? (t>=om && t<cm) : (t>=om || t<cm))) return false;
  }
  return true;
}
function passPR(p){ return passRow(p[6],p[7],p[8],p[9],p[10]) && matchQ(p[2],p[4]) && matchSido(p[20]); }
function passOT(o){ return passRow(o[4],o[5],o[6],o[7],o[8]) && matchQ(o[0],o[2]) && matchSido(o[9].split('|')[0]); }
function matchQ(a,b){ if(!query) return true; return (a+' '+b).toLowerCase().includes(query.toLowerCase()); }
function matchSido(s){ return !sido || s === sido; }

// ---- map ----
const map = L.map('map').setView([36.35, 127.8], 7);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'&copy; OpenStreetMap'}).addTo(map);
let bubbleLayer = L.layerGroup().addTo(map);
let cluster = null;

function aggregate(){
  const agg = {};
  for (const o of OT){
    if (!passOT(o)) continue;
    const k = o[9];
    (agg[k] = agg[k] || {n:0, a:0}).n++;
    if (o[4] === 1) agg[k].a++;
  }
  return agg;
}
function accColor(share){
  return share >= .6 ? '#1a9850' : share >= .4 ? '#66bd63' : share >= .25 ? '#fdae61' : '#d73027';
}
function renderBubbles(){
  bubbleLayer.clearLayers();
  const agg = aggregate();
  for (const [k, v] of Object.entries(agg)){
    const r = RG[k]; if (!r) continue;
    const share = v.n ? v.a / v.n : 0;
    const m = L.circleMarker([r[1], r[2]], {radius: Math.max(5, Math.min(24, 2.4*Math.sqrt(v.n))),
      fillColor: accColor(share), color:'#fff', weight:1, fillOpacity:.75});
    m.bindTooltip(`<b>${r[0]}</b><br>${v.n.toLocaleString()} ${T('found')} · ${Math.round(share*100)}% ${T('accessible')}`);
    m.on('click', ()=>{ openRegion(k); });
    bubbleLayer.addLayer(m);
  }
}
function renderPins(){
  if (cluster) map.removeLayer(cluster);
  cluster = L.markerClusterGroup({disableClusteringAtZoom:16, chunkedLoading:true});
  PR.forEach((p, i)=>{
    if (!passPR(p)) return;
    const m = L.circleMarker([p[0],p[1]],{radius:6,color:'#fff',weight:1,
      fillColor:p[6]===1?'#1a9850':'#999',fillOpacity:.92});
    m.bindTooltip(p[2]);
    m.on('click', ()=>openDetail('p', i));
    cluster.addLayer(m);
  });
  map.addLayer(cluster);
}

// ---- sidebar ----
function esc(s){return (s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function tagOpen(h24, om, cm){
  if (h24) return `<span class="tag t-24">${T('h24')}</span>`;
  if (om < 0) return '';
  const t = now(), open = om < cm ? (t>=om && t<cm) : (t>=om || t<cm);
  return `<span class="tag ${open?'t-open':'t-closed'}">${open?T('open'):T('closed')}</span>`;
}
function regionRows(){
  const agg = aggregate();
  return Object.entries(agg).map(([k,v])=>({k, label:RG[k]?RG[k][0]:k, ...v}))
    .sort((x,y)=>y.n-x.n);
}
function renderList(){
  const el = document.getElementById('list');
  const crumb = document.getElementById('crumb');
  if (regionKey === null){
    crumb.style.display = 'none';
    let seoulN = PR.filter(passPR).length;
    let html = '';
    if (seoulN)
      html += `<div class="item rg" data-r="__SEOUL__"><div class="nm"><span><span class="tag t-pin">${T('precise')}</span></span><span class="cnt">${seoulN.toLocaleString()}</span></div></div>`;
    for (const r of regionRows().slice(0, 400)){
      const pct = r.n ? Math.round(100*r.a/r.n) : 0;
      html += `<div class="item rg" data-r="${r.k}"><div class="nm"><span>${esc(r.label)}</span><span class="cnt">${r.n.toLocaleString()}</span></div>
        <div class="bar"><i style="width:${pct}%"></i></div>
        <div class="ad">${pct}% ${T('accessible')}</div></div>`;
    }
    el.innerHTML = html;
    el.querySelectorAll('.rg').forEach(it=>it.onclick=()=>openRegion(it.dataset.r));
  } else {
    crumb.style.display = 'block';
    const label = regionKey === '__SEOUL__' ? '서울특별시' : (RG[regionKey]?RG[regionKey][0]:regionKey);
    crumb.innerHTML = `<a id="backLink">← ${T('back')}</a> &nbsp;/&nbsp; <b>${esc(label)}</b>`;
    document.getElementById('backLink').onclick = ()=>{regionKey=null; shown=300; refresh(false);};
    let items = [];
    if (regionKey === '__SEOUL__'){
      PR.forEach((p,i)=>{ if (passPR(p)) items.push({t:'p', i, nm:p[2], ad:p[4], acc:p[6], h:[p[8],p[9],p[10]], pin:1}); });
    } else {
      OT.forEach((o,i)=>{ if (o[9]===regionKey && passOT(o)) items.push({t:'o', i, nm:o[0], ad:o[2], acc:o[4], h:[o[6],o[7],o[8]], pin:0}); });
    }
    const page = items.slice(0, shown);
    el.innerHTML = page.map(it=>`<div class="item" data-t="${it.t}" data-i="${it.i}">
      <div class="nm">${esc(it.nm)}</div><div class="ad">${esc(it.ad)}</div>
      <div class="meta">${it.acc===1?`<span class="tag t-acc">${T('acc')}</span>`:`<span class="tag t-no">${T('noacc')}</span>`}${tagOpen(...it.h)}<span class="tag ${it.pin?'t-pin':'t-apx'}">${it.pin?T('precise'):T('approx')}</span></div>
    </div>`).join('') + (items.length>shown?`<button id="more">▼ ${(items.length-shown).toLocaleString()}</button>`:'');
    el.querySelectorAll('.item').forEach(it=>it.onclick=()=>openDetail(it.dataset.t, +it.dataset.i));
    const mb = document.getElementById('more'); if (mb) mb.onclick = ()=>{shown+=500; renderList();};
  }
}
function openRegion(k){
  regionKey = k; shown = 300;
  document.getElementById('detail').classList.remove('open');
  renderList();
  if (k === '__SEOUL__') { /* keep current view */ }
  else if (RG[k]) map.setView([RG[k][1], RG[k][2]], 11);
  document.getElementById('side').classList.remove('hid');
}
function am(on,label){const c=on===1?'yes':(on===0?'no':'unk');const g=on===1?'✓ ':(on===0?'✗ ':'? ');return `<div class="am ${c}">${g}${label}</div>`;}
function openDetail(t, i){
  const d = document.getElementById('detail');
  let rowsHtml, name, note = '', dirs = '';
  if (t === 'p'){
    const p = PR[i]; name = p[2];
    rowsHtml = `<tr><td>${T('type')}</td><td>${esc(p[3])||'—'}</td></tr>
      <tr><td>${T('addr')}</td><td>${esc(p[4])||'—'}</td></tr>
      <tr><td>${T('hours')}</td><td>${esc(p[5])||'—'}</td></tr>
      <tr><td>${T('fixtures')}</td><td>${I18N[lang].fxv(p[17],p[18],p[19])}</td></tr>
      <tr><td>${T('stalls')}</td><td>${p[11]<0?'?':p[11]} / ${p[12]<0?'?':p[12]}</td></tr>
      <tr><td>${T('agency')}</td><td>${esc(p[13])||'—'}</td></tr>
      <tr><td>${T('phone')}</td><td>${esc(p[14])||'—'}</td></tr>
      <tr><td>${T('dataAsOf')}</td><td>${esc(p[21])||'—'}</td></tr>`;
    note = `<div class="amen">${am(p[7],T('baby'))}${am(p[15],T('bell'))}${am(p[16],T('cctv'))}</div>`;
    dirs = `<div class="dirs">
      <a class="k" target="_blank" href="https://map.kakao.com/link/to/${encodeURIComponent(p[2])},${p[0]},${p[1]}">${T('kakao')}</a>
      <a target="_blank" href="https://www.google.com/maps/dir/?api=1&destination=${p[0]},${p[1]}">${T('google')}</a></div>`;
    map.setView([p[0],p[1]], Math.max(map.getZoom(),16));
  } else {
    const o = OT[i]; name = o[0];
    rowsHtml = `<tr><td>${T('type')}</td><td>${esc(o[1])||'—'}</td></tr>
      <tr><td>${T('addr')}</td><td>${esc(o[2])||'—'}</td></tr>
      <tr><td>${T('hours')}</td><td>${esc(o[3])||'—'}</td></tr>`;
    note = `<div class="note">${T('apxNote')}</div>`;
  }
  document.getElementById('dName').textContent = name;
  document.getElementById('dBody').innerHTML = `<table>${rowsHtml}</table>${note}${dirs}`;
  d.classList.add('open');
}
document.getElementById('dBack').onclick = ()=>document.getElementById('detail').classList.remove('open');

// ---- controls ----
const CHIPS = ['accessible','openNow','h24','baby'];
function buildControls(){
  document.getElementById('chips').innerHTML = CHIPS.map(c=>`<span class="chip ${filters[c]?'on':''}" data-c="${c}">${T(c)}</span>`).join('');
  document.querySelectorAll('.chip').forEach(ch=>ch.onclick=()=>{filters[ch.dataset.c]=!filters[ch.dataset.c]; shown=300; refresh();});
  const sidos = [...new Set(Object.keys(RG).map(k=>k.split('|')[0]).filter(s=>s!=='ZZ'))].sort();
  sidos.unshift('서울특별시');
  document.getElementById('sidoSel').innerHTML = `<option value="">${T('allSido')}</option>` +
    [...new Set(sidos)].map(s=>`<option ${s===sido?'selected':''}>${s}</option>`).join('');
  document.querySelectorAll('[data-i]').forEach(el=>{if(I18N[lang][el.dataset.i])el.textContent=T(el.dataset.i);});
  document.querySelectorAll('[data-ip]').forEach(el=>el.placeholder=T(el.dataset.ip));
  document.getElementById('langBtn').textContent = lang==='ko'?'EN':'한국어';
  document.getElementById('stats').textContent = I18N[lang].stats(PR.length+OT.length, PR.length, Object.keys(RG).length);
}
document.getElementById('sidoSel').onchange = e=>{sido=e.target.value; regionKey=null; shown=300; refresh();};
let deb;
document.getElementById('q').oninput = e=>{clearTimeout(deb); deb=setTimeout(()=>{query=e.target.value.trim(); shown=300; refresh();},250);};
document.getElementById('langBtn').onclick = ()=>{lang=lang==='ko'?'en':'ko'; localStorage.setItem('ktm_lang',lang); buildControls(); refresh(false); };
const mt = document.getElementById('mapToggle');
mt.onclick = ()=>{const s=document.getElementById('side'); s.classList.toggle('hid'); mt.textContent = s.classList.contains('hid')?T('showList'):T('showMap');};

function refresh(redrawPins=true){
  renderBubbles();
  if (redrawPins) renderPins();
  renderList();
}
buildControls();
refresh();
</script>
</body>
</html>'''
open('apps/korea_toilet_finder.html','w',encoding='utf-8').write(APP.replace('__DATA__', payload))
import os
print('written', os.path.getsize('korea_toilet_finder.html')//1024//1024, 'MB')
