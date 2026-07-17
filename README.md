# PortaDash Korea · 화장실 아틀라스

전국 공중화장실 53,461곳 (좌표 보유 52,197곳) 지도 앱. — "어디에 있지? 쓸 수 있을까? 쓰고 싶을까?"

**앱 (flagship):** [`korea_toilet_finder_kakao.html`](korea_toilet_finder_kakao.html) — Kakao 지도, 긴급 모드, 동행카드, 현장 확인.

전체 컨텍스트와 로드맵은 [ROADMAP.md](ROADMAP.md) 참고.

## 저장소 구조

```
korea_toilet_finder_kakao.html   빌드된 flagship 앱 (GitHub Pages 서빙 대상 — 직접 수정 금지)
index.html                       Pages 진입점 (앱으로 리다이렉트)
data/                            CSV 원본 + 지역 인덱스 + 앱 페이로드 (스키마는 append-only)
pipeline/                        빌드 파이프라인 (아래 순서로 실행)
apps/                            앱 소스 (atlas_template.html — 여기를 수정) + 레거시 앱/생성기
docs/                            기획 문서
```

## 파이프라인 (전체 재빌드)

```bash
python3 pipeline/rebuild_payloads.py   # data/*.csv -> 페이로드 JSON
python3 pipeline/build_regions.py      # 페이로드 -> data/regions_index.json
python3 pipeline/korea_kakao_app.py    # apps/atlas_template.html + 페이로드 -> korea_toilet_finder_kakao.html
```

어느 디렉토리에서 실행해도 됩니다 (스크립트가 저장소 루트 기준으로 동작). 표준 라이브러리만 사용.

**주의:** 빌드된 HTML은 절대 직접 수정하지 말 것 — `apps/atlas_template.html`을 수정한 뒤 재빌드.
페이로드 필드 인덱스는 `atlas_template.html` 주석에 문서화되어 있으며, 필드 추가는 append-only.

## 데이터 출처

행정안전부 공중화장실정보 (localdata.go.kr, 2026-06) + 서울시 OA-22586 + Kakao 지오코딩. 행별 provenance는 `coord_source` 컬럼.
