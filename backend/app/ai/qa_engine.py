from dataclasses import dataclass
from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from ..core.config import get_settings
from ..db import models
from ..services.stats import league_goal_stats, team_goal_stats
from .llm_local import generate_answer


LEAGUE_GOAL_TRIGGERS = frozenset({
    "hangi lig en çok gol",
    "en golcü lig",
    "gol ortalaması",
    "lig gol sıralaması",
    "maç başı gol",
    "gol krallığı lig",
    "hangi ligde daha çok gol",
    "liglerin gol ortalaması",
})

TEAM_GOAL_TRIGGERS = frozenset({
    "en çok gol atan takım",
    "gol atan takım",
    "golcü takım",
    "en golcü takım",
    "hangi takım en çok gol",
    "takım gol sıralaması",
    "gol kralı takım",
})

LEAGUE_ALIASES: Dict[str, str] = {
    "süper lig": "Süper Lig",
    "super lig": "Süper Lig",
    "premier league": "Premier League",
    "premier lig": "Premier League",
    "premier": "Premier League",
}

LIST_LEAGUES_TRIGGERS = frozenset({
    "hangi ligler var",
    "veride hangi ligler var",
    "lig listesi",
    "desteklenen ligler",
    "ligler neler",
    "hangi ligler",
})


@dataclass
class QAResult:
    answer: str
    bullets: Optional[List[Dict[str, object]]] = None


def _detect_league(db: Session, question: str) -> Optional[str]:
    lowered = question.lower()
    leagues = db.query(models.League).all()

    for alias, canonical in LEAGUE_ALIASES.items():
        if alias in lowered:
            for league in leagues:
                if league.name == canonical or league.name.lower() == canonical.lower():
                    return league.name

    for league in leagues:
        if league.name.lower() in lowered:
            return league.name
    return None


def _matches_any_trigger(question_lower: str, triggers: frozenset[str]) -> bool:
    return any(phrase in question_lower for phrase in triggers)


def _gather_context(db: Session, question: str) -> str:
    parts: List[str] = []
    league_stats = league_goal_stats(db)
    if league_stats:
        parts.append("Lig gol istatistikleri (maç başı gol ortalamasına göre):")
        for s in league_stats[:8]:
            parts.append(
                f"  - {s['league']}: {s['matches']} maç, toplam {s['total_goals']} gol, "
                f"maç başı ~{s['goals_per_match']:.2f} gol"
            )
    else:
        parts.append("Lig gol istatistiği: veri yok.")

    league_name = _detect_league(db, question)
    if league_name:
        team_stats = team_goal_stats(db, league_name=league_name)
        if team_stats:
            parts.append(f"\n{league_name} – takım gol sayıları (en çok gol atanlar):")
            for t in team_stats[:8]:
                parts.append(f"  - {t['team']}: {t['matches']} maç, {t['goals_scored']} gol")
        else:
            parts.append(f"\n{league_name} takım istatistiği: veri yok.")
    else:
        leagues = db.query(models.League).all()
        if leagues:
            names = [l.name for l in leagues]
            parts.append(f"\nVerideki ligler: {', '.join(names)}.")

    return "\n".join(parts)


async def answer_question(db: Session, question: str) -> QAResult:
    q_lower = question.lower()

    if _matches_any_trigger(q_lower, LIST_LEAGUES_TRIGGERS):
        stats = league_goal_stats(db)
        if not stats:
            return QAResult(
                answer="Şu anda veritabanında lig verisi yok. Önce veri yenileme işlemini çalıştır."
            )
        names = [s["league"] for s in stats]
        answer = f"Şu an veride şu ligler var: {', '.join(names)}."
        return QAResult(answer=answer, bullets=[{"league": s["league"], "matches": s["matches"]} for s in stats[:10]])

    if _matches_any_trigger(q_lower, LEAGUE_GOAL_TRIGGERS):
        stats = league_goal_stats(db)
        if not stats:
            return QAResult(
                answer="Şu anda veritabanında lig istatistiği bulunmuyor. Önce veri yenileme işlemini çalıştırmalısın."
            )

        top = stats[0]
        answer = (
            f"Verilere göre en golcü lig {top['league']}."
            f" Toplam {top['matches']} maçta {top['total_goals']} gol atılmış."
            f" Maç başına gol ortalaması ise yaklaşık {top['goals_per_match']:.2f}."
        )
        return QAResult(answer=answer, bullets=stats[:5])

    if _matches_any_trigger(q_lower, TEAM_GOAL_TRIGGERS):
        league_name = _detect_league(db, question)
        if league_name is None:
            return QAResult(
                answer="Hangi lig için konuştuğunu anlayamadım. Soruya lig adını ekleyerek tekrar sorar mısın?"
            )

        stats = team_goal_stats(db, league_name=league_name)
        if not stats:
            return QAResult(
                answer=f"{league_name} için takım istatistiği bulamadım. Önce bu lig için veriyi yenilemelisin."
            )

        top = stats[0]
        answer = (
            f"{league_name} liginde en çok gol atan takım {top['team']}."
            f" {top['matches']} maçta {top['goals_scored']} gol atmış."
        )
        return QAResult(answer=answer, bullets=stats[:5])

    settings = get_settings()
    if settings.ollama_base_url:
        context = _gather_context(db, question)
        llm_answer = await generate_answer(
            question=question,
            context=context,
            base_url=settings.ollama_base_url,
            model=settings.ollama_model,
        )
        if llm_answer:
            return QAResult(answer=llm_answer, bullets=None)

    return QAResult(
        answer=(
            "Bu soruyu şu anda hazır kurallarım ile tam anlayamadım. "
            "Şu an sadece lig gol ortalamaları ve belirli bir ligde en çok gol atan takımlar hakkında soru sorabilirsin. "
            "Örnek: \"En golcü lig hangisi?\", \"Süper Lig'de en çok gol atan takım kim?\", \"Hangi ligler var?\" "
            "(Ollama kurulu ve OLLAMA_BASE_URL ayarlıysa daha esnek cevaplar alırsın.)"
        )
    )
