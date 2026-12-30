# WANTVIE

날씨와 취향으로 고르는 영화 플레이리스트. Vue 3와 Django REST Framework로 만들었습니다.

![메인 화면](docs/images/main.jpg)

| 날씨별 목록과 평점순 | 플레이리스트 재생 | 영화 상세 |
|---|---|---|
| ![목록](docs/images/lists.jpg) | ![재생](docs/images/player.jpg) | ![상세](docs/images/detail.jpg) |

## 만든 사람과 기간

| 시기 | 형태 | 담당 |
|---|---|---|
| 2024년 11월~ | 2인 팀 프로젝트 | 서유민: 팀장, 프론트엔드, 발표 / 이진형: 백엔드 |
| 2026년 12월 | 개인 개선 | 서유민: 백엔드 재구성, 프론트엔드 구조 정리, 테스트, Docker |

화면 디자인은 2024년 프론트엔드 작업을 유지했습니다. 백엔드는 이진형 님이 만든 기능과 API를 바탕으로 다시 구성했습니다. 2024년 코드는 커밋 `77b4cbb`에서 볼 수 있습니다.

## 실행

Docker만 있으면 됩니다. API 키가 없어도 예시 데이터로 전체 기능이 동작합니다.

```bash
docker compose up --build
```

- 화면: http://localhost:8080 → 로그인 화면의 **가입 없이 둘러보기**
- API 문서: http://localhost:8080/api/docs/

실제 데이터를 쓰려면 `dango_movie/.env.example`을 `dango_movie/.env`로 복사하고 키를 넣습니다. 키가 없는 기능만 예시로 동작합니다.

| 키 | 쓰는 곳 | 없을 때 |
|---|---|---|
| `TMDB_API_KEY` | 영화, 배우 정보 | 예시 영화 57편 |
| `KOBIS_API_KEY` | 박스오피스 | 상영 중 인기 영화 |
| `WEATHER_API_KEY` | 서울 날씨 | 비, 18도 |
| `OPENAI_API_KEY` | 리뷰 요약 | 별점과 원문으로 만든 예시 |

<details>
<summary>Docker 없이 실행</summary>

```bash
# 백엔드 (Python 3.11)
cd dango_movie
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_demo
python manage.py runserver

# 프론트엔드 (Node 22), 새 터미널
cd vue_movie
npm install
npm run dev
```

</details>

## 구조

```mermaid
flowchart LR
  V[Vue 화면] --> ST[stores / composables] --> C[api/client.js]
  C -->|/api/v1| VW[views<br>요청과 응답]
  VW --> SV[services<br>저장, 유효 시간, 순서]
  SV --> DB[(SQLite)]
  SV --> CL[clients<br>외부 호출]
  CL --> T[TMDB]
  CL --> K[KOBIS]
  CL --> W[OpenWeather]
  CL --> O[OpenAI]
  CL --> D[예시 데이터]
```

```text
dango_movie/
  movies/clients/    외부 API 호출. 키가 없으면 demo.py가 대신 응답
  movies/services/   목록 정의, 저장과 재사용, AI 요약
  movies/views/      목록, 좋아요, 리뷰, 플레이리스트
  accounts/          회원, 팔로우, 둘러보기 계정
  community/         영화관 리뷰, 티켓 게시판
vue_movie/src/
  api/               토큰 처리와 공통 오류 문구
  stores/            목록, 좋아요, 계정, 리뷰
  composables/       슬라이더, 좋아요, 로그인 이동, 게시판
```

## 개선한 문제

| 문제 | 원인 | 해결 |
|---|---|---|
| 목록마다 외부 호출과 저장 방식이 다름 | 뷰마다 따로 구현 | 목록 22개를 한 표로 정의하고 DB에 저장. 유효 시간이 지났을 때만 갱신 |
| 외부 API가 멈추면 화면도 비어 있음 | 실패 처리 없음 | 마지막으로 받은 목록을 보여 주고 5분 뒤 재시도 |
| 단편 영화 조회 500 오류 | 이미 저장된 영화를 다시 생성 | 영화 번호 기준으로 추가 또는 갱신 |
| 목록 하나가 실패하면 다른 목록에도 오류 표시 | 로딩과 오류 상태를 모든 목록이 공유 | 목록별로 상태 분리 |
| 별점이 항상 5점으로 저장 | 화면과 저장소의 필드 이름 불일치 | 이름을 맞추고 테스트 추가 |
| 다른 사람의 댓글이 보이지 않음 | 내 댓글만 주는 주소에서 조회 | 리뷰 응답에 댓글 포함 |
| 화면을 열 때마다 AI 요약 비용 발생 | 결과를 저장하지 않음 | 리뷰가 바뀐 경우에만 생성, 시간당 횟수 제한 |
| AI 요약에 HTML이 있으면 실행됨 | `v-html` 사용 | 글자로만 표시 |
| 게시판 글이 새로고침하면 사라짐 | 화면 메모리에만 저장 | Django 앱과 권한 검사 추가 |

- 백엔드: 2,295줄 `views.py` 하나를 역할별로 분리. 가장 큰 파일은 280줄
- 프론트엔드: 1,046줄 `movie.js`를 목록과 좋아요로 분리, 쓰지 않는 패키지 17개 제거
- 메인 화면 목록 응답 완료: 첫 조회 6.8초, 저장 후 0.8초 (개발 PC에서 TMDB 키만 넣고 1회 측정)

| 2024년 티켓 게시판 | 2026년 티켓 게시판 |
|---|---|
| ![이전](docs/images/ticket-before.jpg) | ![이후](docs/images/ticket.jpg) |

모바일 화면(390px) 이전과 이후

<img src="docs/images/mobile.jpg" alt="모바일 메인 화면 이전과 이후" width="480">

## 데이터 모델

```mermaid
erDiagram
  USER ||--o{ REVIEW : 작성
  USER ||--o{ COMMENT : 작성
  USER ||--o{ PLAYLIST : 생성
  USER }o--o{ USER : 팔로우
  USER }o--o{ MOVIE : 좋아요
  USER }o--o{ PLAYLIST : 좋아요
  USER }o--o{ ACTOR : 좋아요
  MOVIE ||--o{ REVIEW : ""
  MOVIE |o--o| REVIEW_SUMMARY : "AI 요약"
  MOVIE }o--o{ PLAYLIST : 포함
  REVIEW ||--o{ COMMENT : ""
  PLAYLIST |o--o| LIST_SNAPSHOT : "저장된 목록"
  USER ||--o{ THEATER_REVIEW : 작성
  USER ||--o{ TICKET_POST : 작성
  TICKET_POST ||--o{ TICKET_COMMENT : ""
```

## 날씨 추천

서울의 현재 날씨를 장르 두 개와 연결하고, TMDB에서 평점 7점 이상인 인기 영화 8편을 가져옵니다.

| 날씨 | 장르 | 날씨 | 장르 |
|---|---|---|---|
| 맑음 | 코미디, 모험 | 이슬비 | 음악, 로맨스 |
| 흐림 | 미스터리, 범죄 | 천둥번개 | 공포, 스릴러 |
| 비 | 로맨스, 드라마 | 안개 | 미스터리, 공포 |
| 눈 | 판타지, SF | 미세먼지 | 액션, 서부 |

## 테스트

```bash
cd dango_movie && python manage.py test
```

외부 호출을 막은 상태에서 목록 저장, 실패 처리, 권한, AI 호출 횟수를 확인합니다. GitHub Actions가 테스트, 마이그레이션 누락, API 문서, 화면 빌드를 검사합니다.

## 한계

- KOBIS, OpenWeather, OpenAI 연결은 실제 키로 확인하지 않았습니다.
- SQLite와 서버 프로세스 하나를 기준으로 합니다. 접속이 늘면 PostgreSQL로 옮겨야 합니다.

## 출처

This product uses the TMDB API but is not endorsed or certified by [TMDB](https://www.themoviedb.org).
예시 단편 영화의 포스터는 Wikimedia Commons의 퍼블릭 도메인 자료입니다.
