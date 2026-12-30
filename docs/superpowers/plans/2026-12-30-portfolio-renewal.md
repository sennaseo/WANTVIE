# WANTVIE 포트폴리오 개선 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans. 단계는 체크박스로 추적한다.

**Goal:** 화면의 모든 기능이 실제로 동작하고, API 키 없이 실행되는 Vue + Django 풀스택 포트폴리오.

**Architecture:** Django는 `views → services → clients`로 나눈다. 외부 목록은 `ListSnapshot`에 저장해 재사용한다. Vue는 `api → stores → 화면`으로 나누고 기존 화면 모양을 유지한다.

**Tech Stack:** Django 4.2, DRF, dj-rest-auth, drf-spectacular, SQLite / Vue 3, Pinia, Vite

**Spec:** `docs/superpowers/specs/2026-12-30-portfolio-renewal-design.md`

## Global Constraints

- 기존 API 주소 유지. 영화 항목은 `id, title, poster, overview, release_date, vote_average`. `rank, status, runtime`은 필요한 목록에만 추가
- 목록 유효 시간: 날씨 30분, 그 외 6시간
- 테스트에서 외부 API 호출 금지. 테스트는 Django 기본 실행기 사용
- 내부 오류 내용과 비밀값을 응답·로그에 넣지 않음
- 예시 데이터는 화면에 "예시 데이터"로 표시
- 색, 로고, 회전판, 목록 배치 유지
- 푸시·배포 금지. 단계별 커밋만

## 구현 중 추가로 찾은 버그

| 문제 | 원인 | 작업 |
|---|---|---|
| 별점이 항상 5점으로 저장 | 화면은 `rank`, 스토어는 `rating` | 4 |
| 다른 사람 댓글이 안 보임 | "내 댓글" 주소에서 조회 | 2, 4 |
| 좋아요가 다른 목록에 눌릴 수 있음 | 플레이리스트 번호를 화면에 고정 | 1, 4 |
| 다른 사용자 이름이 `User 3`으로 표시 | 프로필 API 없음 | 2, 4 |
| AI 요약을 HTML로 그대로 출력 (XSS) | `v-html` | 4 |
| 비로그인 좋아요 시 빈 화면 | 없는 주소 `/login`으로 이동 | 4 |

## Review Focus

1. 외부 API가 처음부터 실패: 502와 안내 문구. 저장된 목록이 있으면 그 목록 (작업 1)
2. TMDB 영화의 개봉일이 비어 있음: 저장하지 않고 건너뜀 (작업 1)
3. 같은 영화가 두 목록에 있음: 각 목록의 순서 유지 (작업 1)
4. 리뷰 내용에 HTML·스크립트가 있음: 글자로만 표시 (작업 4)
5. 저장된 토큰이 만료됨: 공개 화면은 계속 열리고 로그아웃 상태로 전환 (작업 4)

---

### 작업 1: 외부 호출 분리와 목록 통합

**Files:** Create `movies/clients/{__init__,http,tmdb,kobis,weather,summary,demo}.py`, `movies/services/{catalog,movies}.py`, `movies/demo_data/movies.json`, `movies/tests/` / Modify `mypjt/settings.py`, `movies/models.py`

**Interfaces — Produces:**
- `clients.UpstreamError`, `clients.catalog()` → TMDB 또는 예시 제공자
- `services.movies.save_movies(items: list[dict]) -> list[Movie]`
- `services.catalog.get_list(key: str) -> dict` → `{"playlist_id": int, "movies": [...]}`
- `ListSnapshot(key, payload, playlist, updated_at)`

- [ ] 테스트: 두 번째 조회는 외부 호출 0회 / 만료 후 실패 시 이전 목록 / 저장된 목록 없이 실패하면 `UpstreamError` / 개봉일 없는 영화 제외 / 두 목록의 순서 유지 / 이미 저장된 단편 영화가 있어도 200
- [ ] 실패 확인 → 구현 → `python manage.py test movies` 통과 → 커밋

### 작업 2: 뷰 분리와 버그 수정

**Files:** Create `movies/views/{catalog,likes,reviews,playlists}.py`, `accounts/tests.py` / Delete `movies/views.py` / Modify `accounts/{views,urls}.py`

**Interfaces — Produces:** `GET /api/v1/status/` → `{"demo": bool}`, `GET /api/v1/users/<id>/`, 리뷰 응답의 `comments`, 목록 응답의 `playlist_id`

- [ ] 테스트: 모든 공개 주소가 비로그인 200 / 좋아요한 배우 200 / 리뷰·댓글·플레이리스트 타인 수정 403 또는 404 / 다른 사람 댓글 포함
- [ ] 구현 → 통과 → 커밋

### 작업 3: 게시판, AI 요약 저장, 예시 데이터

**Files:** Create `community/`, `movies/services/summary.py`, `movies/management/commands/seed_demo.py` / Modify `movies/models.py`

**Interfaces — Produces:** `ReviewSummary(movie, content, fingerprint)`, `/api/v1/theater-reviews/`, `/api/v1/tickets/`, `/api/v1/tickets/<id>/comments/`, `seed_demo`

- [ ] 테스트: 리뷰가 그대로면 AI 호출 1회, 바뀌면 2회 / 비로그인 생성 401 / 횟수 초과 429 / 게시글 삭제는 작성자만 / `seed_demo` 두 번 실행해도 개수 동일
- [ ] 구현 → 통과 → 커밋

### 작업 4: Vue 구조 정리와 기능 연결

**Files:** Create `src/api/client.js`, `src/stores/{catalog,likes,community}.js`, `src/composables/{useSlider,usePlaylistLike}.js` / Delete `src/stores/{movie,auth}.js`, 미사용 컴포넌트 / Modify 모든 화면

- [ ] 목록별 로딩·오류 분리, 위 버그 표의 작업 4 항목 수정
- [ ] 플레이리스트 만들기 창, 게시판 서버 연결
- [ ] `npm run build` 통과 → 브라우저로 주요 흐름 확인 → 커밋

### 작업 5: 화면 보완과 모바일

- [ ] 어두운 게시판, 회전판 클릭 이동, 390px 가로 넘침 없음, 키보드 조작, 움직임 줄이기
- [ ] 1920px·390px 화면 확인 → 커밋

### 작업 6: README, 자동 검사, Docker

- [ ] 새 폴더에 복제한 뒤 명령 하나로 실행 확인
- [ ] GitHub Actions 설정, README, 개선 전후 수치 → 커밋

### 작업 7: 배포

별도 승인 후 진행.
