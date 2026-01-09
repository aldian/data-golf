import sys
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api.endpoints import ModelPredictionsAPI
from src.utils.logger import setup_logger

logger = setup_logger("debug_rankings_keys", "INFO")

def main():
    api = ModelPredictionsAPI()
    data = api.get_rankings()
    rankings = data.get('rankings', [])
    if rankings:
        logger.info(f"Keys in ranking: {list(rankings[0].keys())}")
        logger.info(f"Sample ranking: {rankings[0]}")
    else:
        logger.warning("No rankings found")

if __name__ == "__main__":
    main()
