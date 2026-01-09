"""Models package - SQLAlchemy ORM models for DataGolf data."""
from src.models.base import Base, Session, engine, get_db, init_db, drop_db
from src.models.core import Player, Course, Tournament
from src.models.performance import Round, StrokesGained, TraditionalStats
from src.models.predictions import Ranking, Prediction, PlayerSkill
from src.models.betting import Odds, MatchupOdds, DFSData

__all__ = [
    # Base
    "Base",
    "Session",
    "engine",
    "get_db",
    "init_db",
    "drop_db",
    # Core entities
    "Player",
    "Course",
    "Tournament",
    # Performance data
    "Round",
    "StrokesGained",
    "TraditionalStats",
    # Predictions & rankings
    "Ranking",
    "Prediction",
    "PlayerSkill",
    # Betting & DFS
    "Odds",
    "MatchupOdds",
    "DFSData",
]
