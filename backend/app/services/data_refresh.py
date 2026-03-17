from typing import List

from sqlalchemy import text
from sqlalchemy.orm import Session

from ..db import models
from ..db.session import SessionLocal
from .football_client import FootballAPIClient


TARGET_LEAGUES: List[str] = [
    "Premier League",
    "La Liga",
    "Serie A",
    "Bundesliga",
    "Ligue 1",
    "Süper Lig",
]


async def refresh_basic_data() -> None:
    _ = FootballAPIClient()
    db: Session = SessionLocal()
    try:
        db.execute(text("SELECT 1"))
    finally:
        db.close()

