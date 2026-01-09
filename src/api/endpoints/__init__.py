"""API endpoints package."""
from src.api.endpoints.general_use import GeneralUseAPI
from src.api.endpoints.model_predictions import ModelPredictionsAPI
from src.api.endpoints.historical_raw_data import HistoricalRawDataAPI
from src.api.endpoints.historical_odds import HistoricalOddsAPI
from src.api.endpoints.betting_tools import BettingToolsAPI
from src.api.endpoints.historical_dfs import HistoricalDFSAPI

__all__ = [
    "GeneralUseAPI",
    "ModelPredictionsAPI",
    "HistoricalRawDataAPI",
    "HistoricalOddsAPI",
    "BettingToolsAPI",
    "HistoricalDFSAPI",
]
