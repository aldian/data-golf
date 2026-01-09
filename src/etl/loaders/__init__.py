"""ETL loaders package."""
from src.etl.loaders.core_loaders import PlayerLoader, CourseLoader, TournamentLoader
from src.etl.loaders.prediction_loaders import RankingLoader, PredictionLoader, PlayerSkillLoader
from src.etl.loaders.performance_loaders import PerformanceLoader
from src.etl.loaders.betting_loaders import BettingLoader

__all__ = [
    "PlayerLoader",
    "CourseLoader",
    "TournamentLoader",
    "RankingLoader",
    "PredictionLoader",
    "PlayerSkillLoader",
    "PerformanceLoader",
    "BettingLoader",
]
