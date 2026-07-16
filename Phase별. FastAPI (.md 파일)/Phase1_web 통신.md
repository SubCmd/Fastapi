# Phase 1. 웹 서버 통신의 기초
 
> **이 Phase의 위치**: FastAPI 문법을 배우기 **전에**, 그 문법이 다루는 대상인 **HTTP 통신 그 자체**를 이해해야 함.
> 여기서 배우는 개념(메서드·상태코드·REST)은 FastAPI뿐 아니라 **모든 웹 API에 공통**임
 
---
 
## 🎯 학습 목표
 
- [ ] HTTP 요청/응답이 어떤 부품(메서드·URL·헤더·바디)으로 이루어지는지 그림으로 설명할 수 있음
- [ ] GET/POST/PUT/PATCH/DELETE를 언제 쓰는지, "안전성·멱등성" 기준으로 구분할 수 있음
- [ ] 상태 코드 2xx/4xx/5xx의 의미를 구분하고, 흔한 코드(200/201/204/400/401/403/404/422/500)를 설명할 수 있음
- [ ] REST 원칙에 따라 "동사가 아닌 자원(명사)" 중심으로 URL을 설계할 수 있음

---

## 1. 클라이언트-서버 모델 - 큰 그림

웹 API는 결국 **"클라이언트가 요청을 보내고, 서버가 응답을 돌려주는"** 편지 주고받기임.

```
[클라이언트]                                         [서버(FastAPI)]
프론트엔드/모바일/curl        ─── 요청(Request) ──▶
                            ◀── 응답(Response) ───
```

Metric Copilot로 예를 들면:

```
[대시보드 프론트]  ── POST /queries {"question": "지난주 DAU 추이 보여줘"} ──▶  [Metric Copilot API]
                  ◀── 200 OK {"sql": "SELECT ...", "rows": [...]} ─────────
```

핵심은 **"요청과 응답 각각이 정해진 구조(부품)를 가진다"** 는 점
그 구조를 지금부터 뜯어볼 예정임.

---

## 2. HTTP 요청(Request)의 4가지 부품

하나의 요청은 아래 4부품으로 구성됩니다.
 
| 부품 | 역할 | Metric Copilot 예시 |
|---|---|---|
| **메서드(Method)** | 무엇을 할지 (동작의 종류) | `POST` (쿼리 생성) |
| **URL / 경로(Path)** | 어떤 자원에 대해 할지 | `/queries` |
| **헤더(Headers)** | 부가 정보(인증·형식 등) | `Authorization: Bearer xxx` |
| **바디(Body)** | 실어 보내는 데이터 | `{"question": "지난주 DAU"}` |

실제 HTTP 요청은 이렇게 생김 (원문 형태):

```http
POST /queries HTTP/1.1
Host: api.metric-copilot.com
Authorization: Bearer eyJhbGciOi...
Content-Type: application/json
 
{"question": "지난주 DAU 추이 보여줘"}
```

> **Method(메서드)**
> GET, POST, PUT, PATCH, DELETE가 있음.
> **GET** : 조회(Read)
> **POST** : 생성(Create)
> **PUT** : 전체 수정(Update)
> **PATCH** : 일부 수정(Update)
> **Delete** : 삭제(Delete)

> **용어 풀이 — 헤더 vs 바디**
> - **헤더**: 편지 봉투에 적는 정보(누가 보냈나, 안에 뭐가 들었나=`Content-Type`, 인증 토큰).
> - **바디**: 편지 내용물(실제 데이터). GET은 보통 바디가 없고, POST/PUT/PATCH는 바디에 데이터를 실습니다.


### 쿼리 파라미터(Query String) vs 경로 파라미터(Path Parameter)

URL에 값을 실어 보내는 두 방식입니다. (P2에서 FastAPI로 다루기 전에 개념부터)

```
/metrics/dau?start=2026-01-01&limit=7
         └─┬─┘ └────────────┬───────────┘
      경로 파라미터        쿼리 파라미터
     (어떤 자원인가)     (그 자원을 어떻게 거를까)
```
 
- **경로 파라미터**
: 자원 자체를 식별. (특정 리소스 식별)
: `/metrics/dau`, `/users/42`
: 회원번호, 게시글번호

- **쿼리 파라미터**
: 필터·정렬·페이지네이션 같은 **부가 조건**. (조회 조건 전달)
: `?start=...&limit=...`
: 검색, 정렬, 필터

---
 
## 3. HTTP 메서드 — 언제 무엇을 쓰나
 
메서드는 "이 요청이 자원을 **어떻게 다루려는가**"를 나타냅니다.
 
| 메서드 | 의미 | 안전성 | 멱등성 | 바디 | Metric Copilot 예시 |
|---|---|:---:|:---:|:---:|---|
| **GET** | 조회 | ✅ | ✅ | ✕ | `GET /queries/42` (저장된 쿼리 조회) |
| **POST** | 생성 | ✕ | ✕ | ✅ | `POST /queries` (새 분석 요청 생성) |
| **PUT** | 전체 교체 | ✕ | ✅ | ✅ | `PUT /dashboards/7` (대시보드 전체 덮어쓰기) |
| **PATCH** | 부분 수정 | ✕ | ✕* | ✅ | `PATCH /dashboards/7` (제목만 수정) |
| **DELETE** | 삭제 | ✕ | ✅ | ✕ | `DELETE /queries/42` (쿼리 삭제) |
 
> \* PATCH의 멱등성은 구현에 따라 다릅니다(예: "카운터 +1" 같은 부분수정은 비멱등).