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
<title>서울 화장실 지도 · Kakao Map</title>
<style>
:root{--g:#1a9850;--blue:#2563eb;--line:#e5e7eb}
*{box-sizing:border-box}
html,body{margin:0;height:100%;font-family:'Apple SD Gothic Neo','Malgun Gothic',sans-serif;font-size:14px}
#map{width:100%;height:100%}
#bar{position:absolute;top:10px;left:10px;right:10px;z-index:10;display:flex;gap:6px;flex-wrap:wrap;align-items:center}
#q{padding:9px 12px;border:1px solid var(--line);border-radius:9px;font-size:14px;width:240px;box-shadow:0 1px 4px rgba(0,0,0,.15)}
.chip{border:1px solid var(--line);border-radius:15px;padding:6px 12px;cursor:pointer;background:#fff;font-size:12.5px;box-shadow:0 1px 4px rgba(0,0,0,.12);user-select:none}
.chip.on{background:var(--blue);color:#fff;border-color:var(--blue)}
#card{position:absolute;left:10px;bottom:10px;z-index:10;background:#fff;border-radius:12px;box-shadow:0 2px 14px rgba(0,0,0,.25);padding:14px 16px;max-width:340px;display:none}
#card h2{margin:0 0 6px;font-size:15px}
#card table{font-size:12.5px;border-spacing:0}
#card td{padding:2px 6px 2px 0;vertical-align:top}
#card td:first-child{color:#666;white-space:nowrap}
#card .x{position:absolute;top:8px;right:10px;border:0;background:none;font-size:16px;cursor:pointer}
#card a.k{display:inline-block;margin-top:8px;background:#fee500;border-radius:8px;padding:8px 14px;text-decoration:none;color:#000;font-size:13px}
.amrow{margin:8px 0 2px;display:flex;gap:6px;flex-wrap:wrap}
.am{border:1px solid var(--line);border-radius:8px;padding:4px 8px;font-size:11.5px;color:#999}
.am.yes{border-color:var(--g);color:var(--g);font-weight:600}
.am.no{border-color:#fca5a5;color:#dc2626}
.am.unk{border-style:dashed}
.vbx{margin-top:10px;border-top:1px solid var(--line);padding-top:8px;font-size:12.5px}
.vbx button{border:1px solid var(--line);border-radius:7px;padding:5px 13px;cursor:pointer;background:#fff;margin-right:6px}
.vbx button.sel{background:#2563eb;color:#fff;border-color:#2563eb}
.tag{font-size:11px;border-radius:9px;padding:1px 7px;color:#fff}
#setup{position:absolute;inset:0;background:rgba(255,255,255,.97);z-index:99;padding:40px;font-size:14px;line-height:1.8;overflow:auto}
#setup code{background:#f3f4f6;padding:2px 6px;border-radius:4px}
#cnt{background:#fff;border-radius:15px;padding:6px 12px;font-size:12.5px;box-shadow:0 1px 4px rgba(0,0,0,.12)}
</style>
</head>
<body>
<div id="map"></div>
<div id="bar">
  <input id="q" placeholder="이름·주소 검색">
  <span class="chip" data-c="accessible">장애인 화장실</span>
  <span class="chip" data-c="openNow">지금 개방</span>
  <span class="chip" data-c="h24">24시간</span>
  <span class="chip" data-c="baby">기저귀교환대</span>
  <span id="cnt"></span>
</div>
<div id="card"></div>
<div id="setup">
  <h2>Kakao 지도 설정 (1회)</h2>
  <ol>
    <li><a href="https://developers.kakao.com" target="_blank">developers.kakao.com</a> → 내 애플리케이션 → PortaDash → <b>앱 키</b>에서 <b>JavaScript 키</b> 복사</li>
    <li>같은 앱 → <b>플랫폼</b> → <b>Web 플랫폼 등록</b> → 사이트 도메인에 <code>http://localhost:8000</code> 추가</li>
    <li>이 파일을 텍스트 편집기로 열어 아래쪽의 <code>KAKAO_JS_KEY = ""</code> 안에 키 붙여넣기</li>
    <li>터미널에서: <code>cd ~/Downloads && python3 -m http.server 8000</code></li>
    <li>브라우저에서 <code>http://localhost:8000/seoul_toilet_finder_kakao.html</code> 열기</li>
  </ol>
  <p>키가 입력되면 이 안내는 자동으로 사라집니다.</p>
</div>
<script>
const KAKAO_JS_KEY = "";   // ← paste your JavaScript key here (developers.kakao.com > 앱 키)
const P = __DATA__;
// 0lat 1lon 2name 3type 4addr 5hours 6agency 7phone 8md 9fd 10acc 11diaper 12bell 13cctv 14h24 15om 16cm 17gu 18id 19mt 20mu 21ft
let filters = {accessible:false, openNow:false, h24:false, baby:false}, query = '';
const now = () => {const d=new Date(); return d.getHours()*60+d.getMinutes();};
function pass(p){
  if (filters.accessible && p[10]!==1) return false;
  if (filters.baby && p[11]!==1) return false;
  if (filters.h24 && !p[14]) return false;
  if (filters.openNow){
    if (!p[14]){ if (p[15]<0) return false;
      const t=now(); if (!(p[15]<p[16] ? (t>=p[15]&&t<p[16]) : (t>=p[15]||t<p[16]))) return false; } }
  if (query && !(p[2]+' '+p[4]).toLowerCase().includes(query.toLowerCase())) return false;
  return true;
}
const ICON_WHEEL = 'M12 2c1.1 0 2 .9 2 2s-.9 2-2 2-2-.9-2-2 .9-2 2-2zm7 9v-2c-1.54.02-3.09-.75-4.07-1.83l-1.29-1.43c-.17-.19-.38-.34-.61-.45-.01 0-.01-.01-.02-.01H13c-.35-.2-.75-.3-1.19-.26C10.76 5.11 10 6.04 10 7.09V13c0 1.1.9 2 2 2h5v7h2v-7.5c0-1.1-.9-2-2-2h-3v-3.45c1.29 1.07 3.25 1.94 5 1.95zm-6.17 5c-.41 1.16-1.52 2-2.83 2-1.66 0-3-1.34-3-3 0-1.31.84-2.41 2-2.83V10.1c-2.28.46-4 2.48-4 4.9 0 2.76 2.24 5 5 5 2.42 0 4.44-1.72 4.9-4h-2.07z';
const ICON_WC = 'M5.5 22v-7.5H4V9c0-1.1.9-2 2-2h3c1.1 0 2 .9 2 2v5.5H9.5V22h-4zM18 22v-6h3l-2.54-7.63C18.18 7.55 17.42 7 16.56 7h-.12c-.86 0-1.63.55-1.9 1.37L12 16h3v6h3zM7.5 6c1.11 0 2-.89 2-2s-.89-2-2-2-2 .89-2 2 .89 2 2 2zm9 0c1.11 0 2-.89 2-2s-.89-2-2-2-2 .89-2 2 .89 2 2 2z';
function pinSvg(color, icon){
  const s = `<svg xmlns="http://www.w3.org/2000/svg" width="30" height="40" viewBox="0 0 32 42">`
    + `<path d="M16 1C7.7 1 1 7.7 1 16c0 10.5 15 25 15 25s15-14.5 15-25C31 7.7 24.3 1 16 1z" fill="${color}" stroke="white" stroke-width="1.5"/>`
    + `<g transform="translate(6.5,5.5) scale(0.79)"><path d="${icon}" fill="white"/></g></svg>`;
  return 'data:image/svg+xml;base64,' + btoa(s);
}
function boot(){
  if (!KAKAO_JS_KEY){ return; }
  document.getElementById('setup').style.display = 'none';
  const s = document.createElement('script');
  s.src = `https://dapi.kakao.com/v2/maps/sdk.js?appkey=${KAKAO_JS_KEY}&libraries=clusterer&autoload=false`;
  s.onload = ()=> kakao.maps.load(init);
  s.onerror = ()=>{ document.getElementById('setup').style.display='block';
    document.getElementById('setup').innerHTML = '<h2>SDK 로딩 실패</h2><p>JavaScript 키와 Web 플랫폼 도메인(<code>http://localhost:8000</code>) 등록을 확인하세요. file:// 로 직접 열면 동작하지 않습니다 — 안내의 4~5단계를 따라 로컬 서버로 여세요.</p>';
  };
  document.head.appendChild(s);
}
let map, clusterer, imgs;
function init(){
  map = new kakao.maps.Map(document.getElementById('map'),
    {center: new kakao.maps.LatLng(37.5665,126.978), level: 8});
  const opt = {offset: new kakao.maps.Point(15,40)};
  imgs = {
    1: new kakao.maps.MarkerImage(pinSvg('#1a9850',ICON_WHEEL), new kakao.maps.Size(30,40), opt),
    0: new kakao.maps.MarkerImage(pinSvg('#3d5a80',ICON_WC), new kakao.maps.Size(30,40), opt),
    2: new kakao.maps.MarkerImage(pinSvg('#74add1',ICON_WC), new kakao.maps.Size(30,40), opt)
  };
  clusterer = new kakao.maps.MarkerClusterer({map, averageCenter:true, minLevel:6});
  render();
}
function tag(txt,bg){return `<span class="tag" style="background:${bg}">${txt}</span>`;}
function card(p){
  const el = document.getElementById('card');
  const acc = p[10]===1?tag('장애인용','#1a9850'):tag('비장애인만','#888');
  const open = p[14]?tag('24시간','#7c3aed'):'';
  el.innerHTML = `<button class="x" onclick="this.parentNode.style.display='none'">✕</button>
    <h2>${p[2]} ${acc}${open}</h2><table>
    <tr><td>유형</td><td>${p[3]||'—'}</td></tr>
    <tr><td>주소</td><td>${p[4]||'—'}</td></tr>
    <tr><td>개방시간</td><td>${p[5]||'—'}</td></tr>
    <tr><td>시설 정보</td><td>남성 대변기 ${p[19]<0?'?':p[19]} · 소변기 ${p[20]<0?'?':p[20]} / 여성 대변기 ${p[21]<0?'?':p[21]}</td></tr>
    <tr><td>장애인 대변기</td><td>남 ${p[8]<0?'?':p[8]} · 여 ${p[9]<0?'?':p[9]}</td></tr>
    <tr><td>관리기관</td><td>${p[6]||'—'}</td></tr>
    <tr><td>데이터 기준일</td><td>${p[22]||'—'}</td></tr></table>
    <div class="amrow">${am(p[11],'기저귀교환대')}${am(p[12],'비상벨')}${am(p[13],'CCTV')}</div>
    <a class="k" target="_blank" href="https://map.kakao.com/link/to/${encodeURIComponent(p[2])},${p[0]},${p[1]}">카카오맵 길찾기</a>
    <div class="vbx" id="vbx"></div>`;
  renderVerify(p);
  el.style.display = 'block';
}
function am(on,label){const c=on===1?'yes':(on===0?'no':'unk');const g=on===1?'✓ ':(on===0?'✗ ':'? ');return `<span class="am ${c}">${g}${label}</span>`;}
function getV(){ try{return JSON.parse(localStorage.getItem('ktm_verif')||'{}');}catch(e){return {};} }
function renderVerify(p){
  const V=getV(), v=V[p[18]];
  const b=document.getElementById('vbx');
  b.innerHTML = `<b>이 정보가 맞나요?</b><br><button id="vy" class="${v&&v.v===1?'sel':''}">예</button><button id="vn" class="${v&&v.v===0?'sel':''}">아니요</button>${v?`<div style="color:#059669;margin-top:4px">✓ 현장 확인됨 · ${v.t.slice(0,16).replace('T',' ')}</div>`:''}`;
  const save=(val)=>{const V2=getV(); V2[p[18]]={v:val,t:new Date().toISOString(),n:p[2]}; localStorage.setItem('ktm_verif',JSON.stringify(V2)); renderVerify(p);};
  document.getElementById('vy').onclick=()=>save(1);
  document.getElementById('vn').onclick=()=>save(0);
}
function render(){
  clusterer.clear();
  const ms = [];
  let n = 0;
  for (const p of P){
    if (!pass(p)) continue;
    n++;
    const m = new kakao.maps.Marker({position: new kakao.maps.LatLng(p[0],p[1]), image: imgs[p[10]]});
    kakao.maps.event.addListener(m, 'click', ()=>card(p));
    ms.push(m);
  }
  clusterer.addMarkers(ms);
  document.getElementById('cnt').textContent = n.toLocaleString() + '개 시설';
}
document.querySelectorAll('.chip').forEach(ch=>ch.onclick=()=>{ch.classList.toggle('on');filters[ch.dataset.c]=!filters[ch.dataset.c];render();});
let deb; document.getElementById('q').oninput=e=>{clearTimeout(deb);deb=setTimeout(()=>{query=e.target.value.trim();render();},250);};
boot();
</script>
</body>
</html>'''
open('apps/seoul_toilet_finder_kakao.html','w',encoding='utf-8').write(APP.replace('__DATA__', payload))
import os
print('written', os.path.getsize('seoul_toilet_finder_kakao.html')//1024, 'KB')
