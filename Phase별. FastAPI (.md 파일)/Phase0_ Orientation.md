# Phase 0. 오리엔테이션 & 개발 환경
 
> **이 Phase의 위치**
> 본격적인 웹 통신 학습(P1) 전에, "왜 FastAPI인가"와 "어떻게 최신 방식으로 환경을 세팅하는가"를 짧게 정리함.
 
---
 
## 🎯 학습 목표

이 Phase를 끝내면 다음을 할 수 있습니다.
 
- [ ] WSGI와 ASGI의 차이를 한 문장으로 설명할 수 있음 (왜 FastAPI가 LLM 서비스에 유리한가)
- [ ] `uv`로 프로젝트를 초기화하고 의존성을 추가할 수 있음
- [ ] FastAPI 앱을 만들어 `fastapi dev`로 띄우고 `/docs`를 열 수 있음
- [ ] `ruff`로 코드를 검사·정렬 가능

---

## 1. 왜 FastAPI인가?

Metric Copilot처럼 **"자연어 → LLM 호출 → BigQuery 실행 → 결과 반환"** 파이프라인을 API로 노출하려면, 세 가지가 중요함.
FastAPI는 이 세 가지를 언어 기본 문법(타입 힌트)만으로 해결함.

| 필요한 것 | 왜 중요한가 (PM/데이터 관점) | FastAPI의 해결 방식|
| -------- | --------------------------- | ----------------- |
| **입력 검증** | 프론트/클라이언트가 이상한 값을 보내면 LLM 토큰만 낭비 | Pydantic이 타입 힌트로 자동 검증 |
| **비동기 처리** | LLM 응답을 기다리는 2~10초 동안 서버가 놀면 안 됨 | ASGI + `async/await` |
| **자동 문서화** | 협업하는 프론트/동료가 API를 바로 이해해야 함 | `/docs` (Swagger UI) 자동 생성 |

> **핵심 직관**
> FastAPI의 "매직"은 대부분 **파이썬 타입 힌트를 진짜로 활용**하는 데서 나옴.
> `metric_id: int`라고 적으면 검증·문서·자동완성이 공짜로 따라옴.
> 그래서 "타입 힌트를 잘 쓰는 것 = FastAPI를 잘 쓰는 것"!

---

## 2. WSGI vs. ASGI - FastAPI가 빠른 진짜 이유?

### 용어 풀이
 
- **WSGI** (Web Server Gateway Interface)
: 파이썬 웹의 **옛날 표준**.
: "요청 하나를 받으면, 그 요청 처리가 끝날 때까지 기다린다(동기)."
: Flask, Django(전통)가 여기 속함.

- **ASGI** (Asynchronous Server Gateway Interface)
: **비동기 표준**.
: "요청을 처리하다가 **기다리는 구간(예: LLM 응답 대기)** 이 생기면, 그 사이에 다른 요청을 처리한다."
: FastAPI가 여기 속함.

식당 비유 (데이터 분석가라면 익숙한 "대기 시간" 개념)

| | WSGI (동기) | ASGI (비동기) |
|---|---|---|
| 상황 | 웨이터 1명이 주방에 주문을 넣고 **음식 나올 때까지 그 자리에 서서 기다림** | 웨이터가 주문만 넣고 **다른 테이블을 받으러 감**, 음식 나오면 그때 전달 |
| LLM 호출 시 | GPT 응답 3초 동안 그 요청에 **묶여 있음** → 처리량 급감 | 3초 대기 동안 **다른 요청 처리** → 처리량 유지 |

> 결론
> Metric Copilot은 "느린 외부 호출(LLM, BigQuery)"이 핵심이라 ASGI(FastAPI)가 구조적으로 유리함.

### uvicorn의 역할?

FastAPI는 "앱(요청을 어떻게 처리할지 정의)"일 뿐, **실제로 네트워크 포트를 열고 요청을 받아주는 서버**가 따로 필요함.
그게 `uvicorn`(대표적인 ASGI)서버

```
[브라우저/클라이언트] → HTTP → [uvicorn: 문을 열고 요청을 받음] → [FastAPI 앱: 요청을 처리]
```

최신 FastAPI는 `fastapi dev` 명령이 내부적으로 uvicorn을 자동 실행해줌. (직접 실행할 수도 있음.)

---

## 3. 좋은 예시 vs 나쁜 예시 — 환경 세팅
 
### ❌ 나쁜 예시: pip + requirements.txt + 전역 설치
 
```bash
# 시스템 전역 파이썬에 그대로 설치 (다른 프로젝트와 버전 충돌 위험)
pip install fastapi uvicorn
 
# 버전 미고정 → "내 컴퓨터에선 되는데" 문제 발생
echo "fastapi" > requirements.txt
```
 
**무엇이 문제인가**
- 전역 설치는 프로젝트 A(FastAPI 0.100)와 프로젝트 B(FastAPI 0.115)가 **충돌**함.
- 버전을 안 박으면 협업자·서버마다 **다른 버전이 깔려** 재현이 안 됩니다("잠금 파일" 부재).


### ✅ 좋은 예시: uv + pyproject.toml + 잠금 파일
 
```bash
# 1) 프로젝트 초기화 (pyproject.toml 생성)
uv init metric-copilot-api
cd metric-copilot-api
 
# 2) 의존성 추가 (자동으로 가상환경 생성 + uv.lock에 정확한 버전 기록)
uv add "fastapi[standard]"   # [standard]는 uvicorn, fastapi-cli 등 실전 필수 세트 포함
 
# 3) 개발 도구는 별도 그룹으로
uv add --dev ruff pytest
```

**무엇이 더 나은가**
- `uv`는 **가상환경을 자동 관리**해 전역 오염이 없음.
- `uv.lock`이 **정확한 버전을 잠가서**, 협업자·CI·서버가 완전히 동일한 환경을 재현함.
- `uv`는 Rust로 작성되어 `pip`보다 설치가 훨씬 빠름.

> **용어 풀이 — 잠금 파일(lock file)이란?**
> `pyproject.toml`은 "FastAPI 최신 버전 아무거나"처럼 **느슨하게** 적고, `uv.lock`은 "FastAPI 정확히 0.115.6, 그게 의존하는 starlette 0.41.3…"처럼 **모든 하위 의존성까지 못박은** 파일임.
> 데이터 분석에서 "분석 재현성"을 위해 시드(seed)를 고정하는 것과 같은 개념임.
 
---

## 4. 첫 FastAPI 앱 - 실행 가능한 코드

`app/main.py`를 만듬

```python
# app/main.py
from fastapi import FastAPI

# FastAPI 인스턴스 = 우리 API 애플리케이션 그 자체
# title/version은 자동 생성되는 /docs 문서에 그대로 표시됨
app = FastAPI(
    title="Metric Copilot API",
    version="0.1.0",
    description="자연어를 BigQuery SQL로 변환하는 분석 에이전트 API",
)


# @app.get("/") = "GET 방식으로 '/' 경로에 요청이 오면 아래 함수를 실행하라"
# (GET/POST가 무엇인지는 Phase 1에서 자세히 다룹니다)
@app.get("/")
def read_root() -> dict[str, str]:
    # 반환한 dict는 FastAPI가 자동으로 JSON으로 변환해 응답함
    return {"service": "metric-copilot", "status": "ok"}


# 헬스체크 엔드포인트: 배포 후 "서버 살아있나?" 확인용 (P11에서 활용)
@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "healthy"}
```

```bash
# 개발 모드: 코드 변경 시 자동 재시작 + uvicorn 자동 실행
uv run fastapi dev app/main.py

# 실행되면 브라우저에서:
#   http://127.0.0.1:8000        → {"service": "metric-copilot", "status": "ok"}
#   http://127.0.0.1:8000/docs   → 자동 생성된 인터랙티브 API 문서 (Swagger UI)
```

> `fastapi dev` vs `fastapi run`
> - `fastapi dev`: 개발용. 코드 수정 시 자동 재시작(`--reload`), 상세 로그.
> - `fastapi run`: 배포용. 재시작 없음, 성능 최적화. (P11에서 다룸)

---
 
## 5. ruff 세팅 — 린터 & 포매터
 
`pyproject.toml`에 아래를 추가하기
 
```toml
# pyproject.toml
[tool.ruff]
line-length = 88          # 한 줄 최대 길이 (black 기본값과 동일)
target-version = "py312"  # 타겟 파이썬 버전
 
[tool.ruff.lint]
# E,F: 기본 오류  I: import 정렬  UP: 최신 문법 권장  B: 흔한 버그 패턴
select = ["E", "F", "I", "UP", "B"]
```
 
사용:
 
```bash
uv run ruff check .          # 문제 검사
uv run ruff check . --fix    # 자동 수정 가능한 것 수정
uv run ruff format .         # 코드 포매팅(정렬)
```
 
> **용어 풀이 — 린터(linter) vs 포매터(formatter)**
> - **린터**: "이 코드에 버그·안티패턴이 있나?"를 잡아줌 (예: 안 쓰는 import).
> - **포매터**: "코드 모양(들여쓰기·따옴표·줄바꿈)"을 일관되게 정렬.
> `ruff` 하나가 둘 다 합니다. 예전엔 `flake8`(린터) + `black`(포매터) + `isort`(import 정렬)를 따로 썼는데, 지금은 `ruff` 하나로 통합하는 추세임.
 
---