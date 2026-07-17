# PortaDash Korea · 화장실 아틀라스 — Roadmap & Handoff Brief
July 2026 · Prepared at the close of the Cowork data/prototype sessions.
**Purpose:** hand this file + the asset files to a Claude Code session in a fresh git repo. It contains full context.

---

## 0. Mission — the Three Questions
PortaDash answers three questions, in order of difficulty:
1. **어디에 있지? (Where is it?)** — 52k pins, 긴급 모드, walk times. [solved]
2. **쓸 수 있을까? (Can I use it?)** — hours/open-now, 등급 A/AA/AAA, body-needs attributes, 동행카드. [built; verification keeps it true]
3. **쓰고 싶을까? (Do I want to use it?)** — cleanliness. NOT an attribute but a *state* that degrades within hours
   (clean at 7am ≠ usable at 3pm). Needs its own signal type — see Phase 2. This is the daily-use engine for the
   mass market (esp. women) and the B2B/B2G data product.
Help people with disabilities, IBD, ostomies, and incontinence leave their homes and live daily life;
serve everyone with the same data. North star (AAPD): **"full experience without prior planning."**
Pitch line: "어디에 있지? 쓸 수 있을까? 쓰고 싶을까? — 세 가지 모두 답합니다."

## 1. What exists today (assets to copy into the repo)

### Data (all UTF-8-BOM CSVs, English headers, Korean values)
| File | Contents |
|---|---|
| `korea_public_toilets.csv` | 53,461 facilities nationwide, 29 cols. 52,197 (97.6%) with coords. Cols incl. `id` (관리번호, stable govt key), `coord_source` (seoul_oa22586_* / kakao_geocode / osm_name), `dup_group`/`dup_kind`, full fixture counts, tri-state amenities, `data_reference_date` |
| `seoul_public_toilets.csv` | 5,592 Seoul rows, 98% coords (official city coords preferred over geocoded) |
| `duplicate_review_worklist.csv` | 3,558 rows in 1,591 same-location groups (1,256 exact-clone, 335 similar-suspect) — first community worklist |
| `regions_index.json`, `sgg_centroids.json`, `sido_centroids.json`, `dong_exact.json`, `dong_base.json` | region hierarchy + centroids (from facility coords & vuski/admdongkor) |
| `finder_payload.json`, `korea_payload.json` | app payloads (regenerable) |

### Apps (static HTML, self-contained)
| File | What it is |
|---|---|
| `korea_toilet_finder_kakao.html` | **THE flagship — "화장실 아틀라스."** Kakao basemap, 52k pins w/ zoom-level clustering, viewport-synced list, cascading 시도/시군구/동 dropdowns, filters (accessible/open-now/24h/baby + type 공중/개방/간이·이동), 긴급 모드 (geolocate, walk minutes, auto open-now), 동행카드 (access card overlay), verify flow w/ 6 body-needs toggles + localStorage + CSV export, duplicate collapsing/badging, WebGL aurora intro, hanji/celadon design system, large-text toggle, persisted prefs. ~13 MB |
| `korea_toilet_finder.html` | OSM/Leaflet nationwide version (no key needed) |
| `seoul_toilet_finder.html`, `seoul_toilet_finder_kakao.html` | Seoul-only versions |

### Pipeline (run in this order to rebuild everything)
```
python3 rebuild_payloads.py    # CSVs -> finder_payload.json + korea_payload.json (all enrichment: dup flags, hours parsing, tri-state)
python3 build_regions.py      # payload -> regions_index.json
python3 korea_kakao_app.py    # atlas_template.html + payloads -> korea_toilet_finder_kakao.html
```
`atlas_template.html` is the app source (edit this, never the built HTML). `geocode_toilets.py` = Kakao/Naver/Google geocoder for future refreshes (stdlib only, resumable).

### Docs
`commercial_venues_plan.md` — barrier-free data sources + 화장실 동행 가게 pledge program spec.

## 2. Key data facts & caveats
- Source: 행정안전부 공중화장실정보 (localdata.go.kr) June 2026 + 서울시 OA-22586 + Kakao geocoding. Provenance per row.
- Coords were REMOVED from govt source Feb 2025 → future data refreshes need re-geocoding of new rows only (join by `id`).
- Staleness: only ~30% of rows re-certified 2025-26; ~50% date to 2024; 개방화장실 (40% of data) rot fastest.
- "0 disabled stalls" is ambiguous (default-zero problem); 436 asymmetric 남/여 rows likely = unisex rooms recorded inconsistently.
- 8 rows blank type; 275 rows unparseable region; 1,303 rows still no coords.
- 전남광주통합특별시 = 2025/26 merger of Jeonnam+Gwangju (parser handles old+new names).

## 3. Decisions made (do not relitigate casually)
1. **Korea-first.** Global PortaDash (OSM, 177 countries) waits; per-country *presentation*, single product.
2. **One canonical schema, layered sources** (OSM baseline < govt < community). Internal UUIDs, source IDs as references. Community layer (verifications/photos/pledges) attaches to internal entities, is source-agnostic and globally identical.
3. **Data pledge:** community access & contributed data free forever. Publish before launch.
4. **Entity: Nanuda Labs LLC (Virginia, USA) already exists and operates PortaDash** — app stores, developer accounts
   (Kakao/NCP/GitHub → move to company email; keys = LLC assets), hosting, data pledge, ToS all under it.
   Deferred: Korean-side structure only, with triggers — municipal contracts (KR procurement needs KR entity),
   KR grant programs, or nonprofit-commons split → then a Korean partner org/branch/사회적기업.
   Lawyer-review list: US LLC serving KR users falls under Korean PIPA extraterritorial reach — privacy policy
   written accordingly. Revenue candidates unchanged: municipal verification-as-a-service, retail 동행 certification,
   CSR sponsorship. Never ads-in-urgency, never paywall the sick.
   NCP note: sign up as 사업자 회원 (foreign corporation, VA docs + EIN) so Maps free tier binds to the business;
   personal account acceptable stopgap if foreign-entity verification drags.
5. **Audience:** broad-market launch (finding side works for everyone) + small committed seed crew for verifications (90-9-1 rule; friends w/ districts to own). School = heads-up users, not the program.
6. **Identity model (backend):** authenticate privately (Kakao Login), attribute pseudonymously (nickname + track record). Browsing/urgent mode NEVER requires login. Append-only event log; everything revertible.
7. **Competition:** 계단뿌셔클럽 = entrances/wheelchair; we = toilets/IBD·ostomy·urgency. Partner, don't rebuild entrance mapping. 화장실24 = validation; we exceed on data currency + trust layer.

## 4. Phase 1 — Claude Code session 1 (repo + launch)
1. **Repo setup:** copy assets, `git init`, commit. Structure suggestion: `/data`, `/pipeline`, `/apps` (atlas_template.html + generators), `/docs`, built HTML at root or `/docs` for Pages.
2. **GitHub Pages deploy:** push, enable Pages. Add `https://<user>.github.io` to the Kakao JS key's 허용 도메인 (developers.kakao.com → 앱 → 플랫폼 키 → JavaScript 키). Commit the key into the built file (JS keys are public-by-design; domain list is the protection). Kill the localhost ritual.
3. **Trust-system build** (fully spec'd, queued):
   - **등급 medallion A/AA/AAA** on list items + cards, per AAPD Inclusive Spaces tier logic (A=meets legal basics, AA=exceeds most, AAA=full use *without prior planning*). Freshness-gated: unverified/stale records cannot show top tier. Composite + existing persona icons (never one score for different bodies).
   - **Wizard verify flow:** one-question-per-screen, big buttons, organized by journey stages 찾기→진입→사용→관리. Items (AAPD-derived, field-checkable): exists/open? · 별도 장애인화장실? · closed-fist door test · 칸 안 세면대 · 선반(플립다운/턱) · 온수 · 비데 · 성인용 교환대 · **남자 장애인 칸 내 휴지통** (ostomy disposal) · touchless fixtures · occupancy indicator. Optional **확인자 닉네임** field → rides in CSV export.
   - **현장 확인 badge with decay:** gold ≤90d, standard ≤1yr, faded "재확인 필요" beyond. Per-attribute half-lives (physical 2-3yr, operational ~90d). Negative reports don't auto-fade. Expired → re-verification worklist.
4. **English version (i18n retrofit):** wrap Atlas UI strings (~80) in an I18N dict — the pattern already exists in
   seoul_toilet_finder.html (KR/EN toggle, ktm_lang persistence); default from navigator.language.
   Facility data stays Korean (no machine romanization — Google Maps deep link serves non-Korean navigation);
   동행카드 already bilingual. Show a small "map labels are in Korean" hint (Kakao basemap renders KR regardless).
   Audience: 15M+/yr foreign visitors, esp. travelers w/ IBD/ostomy (underserved, English-searching, high anxiety);
   also proves the per-country presentation architecture — JA/ZH later are dictionary files only.
5. **Fetchable-now data:** try Seoul 장애인편의시설 curl (in commercial_venues_plan.md, OA-23030 pattern — same datafile.seoul.go.kr server that worked before).
6. Announce: Instagram/에브리타임/Naver IBD cafes. Seed crew gets districts + export ritual.
   English channels too: r/korea, r/CrohnsDisease travel threads, expat FB groups — the EN version is its own launch.

## 5. Phase 2 — Backend (PortaDash server v1)
- Canonical schema doc first (entities w/ UUID, source_refs, per-attribute provenance+timestamp; event-log writes).
- Kakao Login; pseudonymous profiles; contributor levels/badges (검증 N곳).
- Sync verifications (replaces localStorage); shared free-text notes.
- **Photos — legal posture (lawyer-review before launch):**
  - Exterior/entrance photos: permission-optional norm (public view); blur passers-by; owner takedown honored.
  - Public-toilet interiors: strict-protocol volunteer task (empty room, announce, door open, fixtures only, no mirrors-with-people, seconds not minutes, lanyard visible).
  - Private/commercial interiors: **owner-provided only** — captured during 동행 가게 onboarding by/with the owner. No volunteer solo photography inside businesses.
  - Platform duties: report/takedown button on every photo; human review pre-publication (early phase); EXIF-GPS stripping; hard rule = any photo containing any person is rejected.
  - Korea context: 성폭력처벌법 camera provisions + 몰카 sensitivity mean restroom cameras are presumed hostile — design must make misuse structurally impossible, not merely prohibited.
- **Photos — guided "proctored capture" system (foolproof by construction):**
  - **Standard 5-shot list** with ghost-outline overlays + level indicator: ① door closed from outside (signage/handle) ② wide interior from doorway ③ toilet + grab bars ④ sink + clearance ⑤ amenities (shelf/bell/changing table). Same frames for every restroom in Korea → comparable 5-tile grid per facility card.
  - **Person-detection shutter lock:** on-device model (MediaPipe/TF.js in mobile browser) disables the shutter while any person/face is in frame — catches mirror reflections too. The 몰카 risk becomes physically impossible, not policy-dependent.
  - **Gates:** capture-only-in-app (no gallery upload); GPS ≤ ~75m of facility during active verify session; announcement step first ("안에 계신 분 있나요?" + tap-confirm "빈 화장실 확인") before camera unlocks; auto quality checks (blur/exposure/tilt → retake); post-capture second person-scan auto-reject; EXIF strip on upload.
  - **Owner mode:** identical flow via web link (getUserMedia, no install) + authority checkbox ("이 시설의 관리 권한이 있습니다"). Owner and volunteer photos end up indistinguishable in standard & privacy posture.
  - Human moderation as final gate initially; automation shrinks the queue.
  - **Image pipeline (size + privacy in one design):** all resizing happens ON DEVICE before upload via canvas re-encode —
    display version 1600px long edge, WebP q~75 (~150-250 KB); thumbnail 400px (~20 KB); **original discarded on device, never uploaded**
    (canvas re-encode also strips EXIF for free; no high-res restroom imagery ever exists server-side).
    Lists/grids lazy-load thumbnails only; display version on tap. Storage: object store w/ free egress (e.g. Cloudflare R2).
    Cost math: 5-shot set ≈ 1.1 MB/facility → 1,000 facilities ≈ 1 GB; even all 52k facilities ≈ 55 GB ≈ <$1/mo storage, $0 bandwidth.
    Moderation capacity, not storage, is the real scaling limit.
  - Future: standardized shots become training data — vision model pre-fills wizard answers (grab-bar/shelf detection) and cross-checks human input.
- Duplicate + stale-record worklists become in-app community missions.
- **Cleanliness signal (Question 3 — own signal type, NOT an attribute):**
  - One-tap post-visit report "방금 다녀왔어요": 😊 깨끗해요 / 😐 보통 / 😞 이용 어려움. No login for this signal
    (device rate-limited); logged-in reports weigh more. 3-second friction — the highest-frequency contribution loop
    and the answer to 90-9-1.
  - Display: freshest report + age ("오늘 오전 '깨끗해요' · 3시간 전"); decay in HOURS (half-life ~1 day);
    stale → "청결 정보 없음" (never lie). Later: time-of-day pattern ("보통 오전에 깨끗합니다").
  - Recency-weighted aggregate feeds the 등급 medallion's operational component.
  - B2B/B2G: stores display high ratings (pledge synergy); municipalities buy degradation patterns for cleaning-schedule
    optimization. Marketing: mass-market/여성 라이프스타일 creator niche rides Q3.
  - **Anti-abuse (grudge/misreport defense) — key insight: cleanliness is self-healing (hours-scale decay means a false
    report must out-volume real foot traffic forever; contrast w/ attribute vandalism which persists):**
    1. GPS gate: tap registers only within ~50-75m → attack requires physical presence; attacker economics favor
       existing channels (Naver reviews) over us.
    2. Corroboration: single anonymous 😞 never flips public state — negative display requires 2+ independent devices
       within the decay window. Always show distribution ("최근 5건: 😊4 😞1"), never a lone verdict.
    3. Identity-tier weighting: anonymous = base weight (seasons, never controls) < logged-in < established verifier.
    4. Rate limits per device; anomaly patterns (one device × one facility) shadow-discounted (appears accepted, weight→0).
    5. Owner response: pledge stores get "청소 완료/이의 제기" → resets display to neutral pending fresh reports.
    6. **Staged rollout:** Phase 2a = logged-in-only taps + full instrumentation during seed phase; open anonymous
       reporting (Phase 2b) only after measuring real abuse rates and tuning corroboration on actual data.
  - **Steward notification loop (report → alert → fix → recover):**
    - Corroborated negative report (same 2+ device threshold as public display — never single taps) triggers
      KakaoTalk 알림톡/email to the facility's steward: pledge stores = owner (contact from onboarding);
      public facilities = 관리기관 (names/phones already in dataset).
    - Alert deep-links to "청소 완료/조치 완료" response → display resets to neutral pending fresh reports.
    - Public card shows "가게에서 조치했습니다 · N시간 전" — **responsiveness itself is a trust signal.**
      Fast responders earn "관리 우수" badge → owners compete to fix, reports improve toilets rather than just describe them.
    - Reframes pledge pitch: joining = free real-time restroom monitoring (service, not surveillance).
    - **B2G product emerges here:** municipal dashboard = same routing at scale ("귀 구의 시설 34곳 중 6곳 민원 활성,
      평균 조치 시간 8시간") — this IS verification-as-a-service for 지자체.
    - **Hard privacy rule:** steward NEVER sees reporter identity — no nickname, timestamps blurred to ~hour
      ("오후 2시경") — prevents retaliation; one confrontation incident would poison system trust.
- TourAPI 무장애 여행 (dataset 15101897, needs data.go.kr key via VPN/friend) → commercial venue layer.
- Moderation ladder: attribution → community flag → soft-hide → moderator.

## 6. Phase 3 — 동행 가게 pledge network + partnerships
- Program spec in commercial_venues_plan.md (GoHere model). Store asks: honor the 동행카드. Store gets: sticker + gold pin.
- ROI pitch ammo (AAPD playbook): Target restroom upgrade → **+14% millennial foot traffic/18mo**; $1 accessibility → ~$9 return; Nielsen 66% pay more for social impact.
- Partners: 계단뿌셔클럽 (joint outings — their entrance data + our toilet checklist), 한국장루장애인협회, IBD 환우회, 지자체 복지과.
- Compensate disabled co-creation participants (AAPD norm). Checklist standard reviewed annually.

## 6.5 Growth — viral/influencer loop (Cal AI lesson: build the demo into the product)
- **Magic moment = 긴급 모드 speedrun** (open → red button → nearest open toilet + walk minutes → navigate). Keep this path
  flawless and 15-second-filmable; it's the product's self-demo. Challenge format: creators race the walk-time estimate.
- **Shareable outputs (Phase 1, client-side canvas — no backend needed):**
  1. Facility deep links that unfurl as designed cards (name, 등급 medallion, badges, mini-map) in KakaoTalk/IG.
  2. Personal 검증 리포트 카드 (Spotify-Wrapped style): "이번 달 강남구 12곳 검증 · 지킴이 3위" — story-sized image; doubles as seed-crew retention.
  3. 동네 화장실 성적표: auto-graded neighborhood graphic (count, %accessible, %24h, letter grade) — pride/outrage shares + ready-made journalist material (AAPD: earned media > paid).
  4. 동네 정복 챌린지 badge (StairCrusher-proven framing) — filmable quest with trophy.
- **Creator niches → matching feature:** 휠체어/접근성 유튜버 → 등급+필터 · IBD/크론/장루 브이로거 → 동행카드 story ("이 카드로 밖에 나가요") ·
  육아 인플루언서 → 기저귀교환대 filter · 자취/생활꿀팁 계정 → clean-restroom mass angle. Pitch = "your audience's feature exists," not "cover us."
- Prerequisite: public URL (GitHub Pages) — virality is impossible from localhost. OG-image unfurls need pre-rendered pages or an edge function (Phase 2); downloadable canvas share-images work day one.
- **Collective goal + leaderboards ("1M beers" mechanic):**
  - National progress bar as the app's shared quest: "52,197곳 중 N곳 확인 완료 (X%)" — finite, concrete, everyone owns the number.
    Every 1,000 verifications = shareable milestone card ("우리가 10,000곳을 확인했습니다").
  - Leaderboard design: per-district boards (newcomer can lead 마포구 in a weekend) + weekly resets (fresh races for
    late joiners) + all-time hall of fame. Feeds the report-card share images.
  - **Team mode:** school clubs / 환우회 chapters / company 동호회 compete as crews — StairCrusher 정복 outing formalized;
    how seed crews self-recruit.
  - **"No Baby Guinness" rules (Goodhart defense):** only accepted verifications score (GPS-gated, corroborated,
    quality-weighted); anomalies shadow-discounted; random audits of top rankers; **re-verifying stale records scores
    full points** (else rankers chase virgin territory and the decay worklist starves — decay + ranking = competitive
    maintenance, the holy grail of crowdsourcing).
  - Pseudonyms only on all boards (identity model decision #6).

## 6.7 Mobile integration — Korea module × the EXISTING PortaDash native apps
**Reality: PortaDash already ships on iOS + Android (OSM data, 177 countries).** Korea integrates via three connectors:
1. **Data first (do regardless, immediate):** write an outward adapter exporting korea_public_toilets.csv into the
   existing app's data format → global app's Korea coverage jumps from ~790 OSM Seoul toilets to 52,197 national
   records with hours/accessibility. Zero UI work, instant credibility in Korea.
2. **Korea experience as embedded module:** existing app detects KR locale/geo → presents the web Atlas in a WebView.
   Kakao SDK constraint disappears (it's web); 긴급 모드/동행카드/wizard ship inside the store apps; updates via
   git push, no store releases. This realizes "one product, per-country presentation" — global app = shell,
   Korea = first rich country module. Atlas URL keeps independent life (marketing, KakaoTalk shares, PWA).
3. **Native convergence (later, earned):** features proven in the Korea module graduate to the native codebase
   on the existing app's own stack. [OPEN QUESTION: what stack is the existing app? RN/Expo → embed is one
   component + convergence natural; Flutter/native → embed identical, convergence cost differs.]
- Standalone-web notes still apply for the Atlas itself: PWA (offline-cached payload → 긴급 모드 in dead zones),
  Capacitor available if a separate Korea-branded store listing is ever wanted.
- Key constraint retained: **Kakao Maps SDK is web-only** — the WebView route is why this is a feature, not a bug.
- **Map provider decision:** keep Kakao for web Atlas through launch (keys/domains done, generous free tier).
  Phase-1 task: wrap map calls in a thin adapter (map.addPin/flyTo etc.) so Kakao↔Naver swap stays a one-file change.
  Naver becomes the likely choice at native convergence (official iOS/Android SDKs — Kakao has none) or if Kakao
  pricing/rendering becomes a problem. NCP caveat: Maps free tier = representative account only (phone-number-bound),
  billing risk if misconfigured; free tier shrank in recent pricing changes. Nav deep links already serve both apps
  regardless of basemap.

## 7. Technical gotchas (learned the hard way)
- Korean govt servers geo-block foreign IPs and/or require Referer. Working curl pattern (user's machine):
  `curl -L -A "Mozilla/5.0" -e "<dataset page URL>" "<download URL>"`. National file: `file.localdata.go.kr/file/download/public_restroom_info/info` (referer = same host `/info` page). Seoul sheets: `datafile.seoul.go.kr/bigfile/iot/sheet/csv/download.do?srvType=S&infId=OA-XXXXX&serviceKind=1`.
- data.go.kr may refuse browser connections from some US networks while curl works.
- NEVER edit HTML with TextEdit (rich-text corruption). Use editors/sed only.
- Kakao: REST key ≠ JavaScript key. JS key needs the serving domain in its 허용 도메인 list. 카카오맵 product toggle required for Local/geocoding REST APIs.
- Payload field indices are documented in comments inside `atlas_template.html` (`// 0lat 1lon ...`). Keep in sync with rebuild_payloads.py when adding fields (append-only).
- The built Kakao HTML is ~13 MB (embedded data) — fine for GitHub Pages; consider splitting payload to a fetched .json later.

## 8. Suggested kickoff prompt for Claude Code
> This repo is PortaDash Korea (화장실 아틀라스) — read ROADMAP.md fully first.
> Task 1: organize the repo (data/pipeline/apps/docs), verify `python3 rebuild_payloads.py && python3 build_regions.py && python3 korea_kakao_app.py` reproduces the app, set up GitHub Pages serving korea_toilet_finder_kakao.html with my Kakao JS key baked in.
> Task 2: implement the Phase-1 trust system exactly as specified in §4.3.
> Constraints: never break the 긴급 모드 no-login path; keep all data files' schemas append-only; Korean-first UI.

## 9. Scope discipline (the founder has many ideas — this is by design)
- New ideas go to **IDEAS.md** (two lines each), never directly into this roadmap.
- This roadmap changes only when something SHIPS. No Phase-2 item starts before Phase 1 is live at a public URL.
- Gate question for any idea: "Which of the Three Questions does this answer, and for whom?" No answer = parking lot.
- Claude Code: if asked to add scope mid-phase, write it to IDEAS.md and gently point back to this section.
