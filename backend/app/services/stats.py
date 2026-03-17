from typing import Dict, List

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..db import models


def league_goal_stats(db: Session) -> List[Dict[str, object]]:
    stmt = (
        select(
            models.League.name.label("league"),
            func.count(models.Match.id).label("matches"),
            func.sum(models.Match.goals_home + models.Match.goals_away).label("total_goals"),
            func.avg(models.Match.goals_home + models.Match.goals_away).label("goals_per_match"),
        )
        .join(models.Match, models.Match.league_id == models.League.id)
        .group_by(models.League.id)
        .order_by(func.avg(models.Match.goals_home + models.Match.goals_away).desc())
    )

    rows = db.execute(stmt).all()
    return [
        {
            "league": row.league,
            "matches": int(row.matches or 0),
            "total_goals": int(row.total_goals or 0),
            "goals_per_match": float(row.goals_per_match or 0.0),
        }
        for row in rows
    ]


def team_goal_stats(db: Session, league_name: str) -> List[Dict[str, object]]:
    stmt = (
        select(
            models.Team.name.label("team"),
            func.count(models.Match.id).label("matches"),
            func.sum(
                func.case(
                    (models.Match.home_team_id == models.Team.id, models.Match.goals_home),
                    else_=models.Match.goals_away,
                )
            ).label("goals_scored"),
        )
        .join(models.League, models.Team.league_id == models.League.id)
        .join(
            models.Match,
            (models.Match.home_team_id == models.Team.id)
            | (models.Match.away_team_id == models.Team.id),
        )
        .where(models.League.name == league_name)
        .group_by(models.Team.id)
        .order_by(func.sum(models.Match.goals_home + models.Match.goals_away).desc())
    )

    rows = db.execute(stmt).all()
    return [
        {
            "team": row.team,
            "matches": int(row.matches or 0),
            "goals_scored": int(row.goals_scored or 0),
        }
        for row in rows
    ]

