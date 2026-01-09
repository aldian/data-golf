import sys
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api.endpoints import ModelPredictionsAPI
from src.etl.loaders import RankingLoader
from src.models import Session
from src.utils.logger import setup_logger

logger = setup_logger("load_rankings", "INFO")

def main():
    session = Session()
    try:
        api = ModelPredictionsAPI()
        logger.info("Fetching current DG rankings...")
        data = api.get_rankings()
        
        rankings = data.get('rankings', [])
        last_updated = data.get('last_updated')
        
        # Convert last_updated to datetime
        # Example format: "2024-05-20 12:00:00" or similar
        # If not present, use now
        try:
            if last_updated:
                ranking_date = datetime.strptime(last_updated.split('.')[0], "%Y-%m-%d %H:%M:%S")
            else:
                ranking_date = datetime.now()
        except:
            ranking_date = datetime.now()
            
        loader = RankingLoader(session)
        count = loader.load_rankings(rankings, ranking_date)
        logger.info(f"Successfully loaded {count} rankings")
        
    finally:
        session.close()

if __name__ == "__main__":
    main()
