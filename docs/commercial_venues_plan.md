# 상업시설 화장실 접근 — 데이터 소스 & 동행 가게 프로그램
### Commercial venue restroom access: data sources and the pledge network
PortaDash Korea · July 2026

---

## Part 1 — 확보 가능한 데이터 소스 (Barrier-free venue data)

### A. 서울시 장애인편의시설 목록 (사회보장정보원) — **지금 바로 가능**
Building-level accessibility features (incl. 장애인용 화장실) for public-use buildings in Seoul,
from the national 편의시설 survey mandated by 장애인등편의법.

Fetch with the proven curl pattern (same server that gave us OA-22586):
```bash
curl -L -o ~/Downloads/seoul_accessibility.csv \
  -A "Mozilla/5.0" \
  -e "https://data.seoul.go.kr/dataList/OA-23030/S/1/datasetView.do" \
  "https://datafile.seoul.go.kr/bigfile/iot/sheet/csv/download.do?srvType=S&infId=OA-23030&serviceKind=1"
head -c 400 ~/Downloads/seoul_accessibility.csv   # verify it's CSV, then drop into chat
```
If OA-23030 returns HTML, try sibling datasets OA-23024 (사회복지시설 목록) and search
data.seoul.go.kr for "장애인편의시설" — several sheet IDs exist.

### B. 한국관광공사 무장애 여행 정보 (TourAPI) — **VPN/키 확보 후**
- OpenAPI: data.go.kr dataset **15101897** (무장애 여행 정보_GW), endpoint family `apis.data.go.kr/B551011/KorWithService*`
- Covers 관광지·음식점·숙박 with per-venue accessibility fields (장애인 화장실, 경사로, 주차 등)
- Companion portal: **access.visitkorea.or.kr** (열린관광 모두의 여행) — 25 accessibility attributes per venue
- Needs a data.go.kr service key → same blocker as before (Korean IP for signup). Route: VPN session or 친구 계정.
- Probe (run once you have KEY): 
```bash
curl -s "https://apis.data.go.kr/B551011/KorWithService2/areaBasedList2?serviceKey=KEY&MobileOS=ETC&MobileApp=atlas&numOfRows=5&_type=json" | head -c 600
```

### C. 계단뿌셔클럽 (StairCrusher Club) — **파트너십**
Korean crowdsourced accessibility mapping (step-free entrances, some restroom data).
Active open-collaboration community; data exchange or co-campaign is the play, not scraping.

### D. 지자체 개방화장실 지정 가게
Some districts designate private shops/cafes as 개방화장실 with signage & small subsidies.
These already flow into our 개방화장실 layer — ask districts for their 지정 현황 lists to enrich names/categories.

---

## Part 2 — 화장실 동행 가게 (Restroom Ally Network) 프로그램 스펙

**Model:** GoHere (Crohn's & Colitis Canada) + UK Community Toilet Scheme, adapted for Korea.

### 개요
가게(카페·식당·편의점 등)가 "의료적 긴급 상황의 방문자에게 화장실을 개방한다"고
약속하면, 스티커와 지도 등재를 제공하는 자발적 네트워크.

### 가게에게 주는 것
- 출입문 스티커 (동행 가게 마크 — Atlas 금색 핀 디자인)
- 화장실 아틀라스 / PortaDash 지도에 금색 "동행 가게" 핀 등재
- 방문자 증가 + 지역 언론/SNS 노출 ("우리 동네 착한 가게")

### 가게에게 요구하는 것 (전부)
- 동행카드를 제시하는 사람에게 구매 여부와 관계없이 화장실 사용 허용
- 그것뿐. 시설 개선·비용 없음.

### 자원봉사자 온보딩 스크립트 (현장용)
> "안녕하세요, 저희는 장애인·IBD·장루 환자분들을 위한 화장실 지도를 만들고 있는
> [학교/단체명]입니다. 겉으로 보이지 않는 질환 때문에 화장실이 갑자기 급해지는
> 분들이 계신데, 이런 분이 카드를 보여드리면 화장실을 쓰게 해주실 수 있을까요?
> 참여해 주시면 저희 지도에 '동행 가게'로 소개해 드리고 스티커를 드립니다."

거절해도 감사 인사. 승낙 시 기록: 가게명 / 주소 / 업종 / 화장실 위치(층·비밀번호 여부) /
장애인 접근 가능 여부 / 동의자 이름·직위 / 날짜.

### 데이터 스키마 (pledge_stores.csv)
```
store_id, name, category, road_address, lat, lng, floor, door_code_required,
wheelchair_accessible, pledge_date, pledged_by, verifier, notes, status(active/lapsed)
```
→ Atlas에 금색 별도 핀 레이어로 표시. 관리번호 체계와 분리된 `PS-` 접두 ID 사용.

### 시범 운영 (친구 학교 = 1호 검증 커뮤니티)
1주차: 학교 반경 1km 카페·편의점 30곳 방문 → 목표 10곳 서약
2주차: 지도 등재 + 스티커 부착, IBD/장루 커뮤니티에 공유
3~4주차: 이용 후기 수집, 이탈 가게 확인, 스크립트 개선
성공 지표: 서약률(목표 30%), 30일 후 유지율, 동행카드 사용 성공 사례 수

### 확장 파트너 후보
한국장루장애인협회 · 대한장연구학회 환우회 · 계단뿌셔클럽 · 지자체 복지과(개방화장실 예산 연계)

---
*이 문서는 화장실 아틀라스의 디지털 동행카드(앱 내 탑재 완료)와 한 세트로 동작합니다:
카드는 오늘 모든 가게에서 작동하고, 동행 가게 네트워크는 그 승낙을 미리 받아두는 것입니다.*
