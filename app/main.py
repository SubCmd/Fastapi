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