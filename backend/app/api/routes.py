from fastapi import APIRouter, Depends

from sqlalchemy.orm import Session

from ..ai.qa_engine import QAResult, answer_question
from ..db.session import SessionLocal
from ..services.data_refresh import refresh_basic_data
from ..services.football_client import FootballAPIClient

router = APIRouter()


def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/health")
async def health_check() -> dict:
    return {"status": "ok"}


@router.get("/test-football-api")
async def test_football_api(query: str = "Messi") -> dict:
    client = FootballAPIClient()
    data = await client.search_players(query=query)
    return {"query": query, "raw": data}


@router.post("/refresh-data")
async def refresh_data() -> dict:
    await refresh_basic_data()
    return {"status": "ok"}


@router.post("/ask")
async def ask(payload: dict, db: Session = Depends(get_db)) -> dict:
    question = str(payload.get("question", "")).strip()
    if not question:
        return {"error": "question field is required"}

    qa: QAResult = await answer_question(db=db, question=question)
    return {
        "answer": qa.answer,
        "bullets": qa.bullets or [],
    }

