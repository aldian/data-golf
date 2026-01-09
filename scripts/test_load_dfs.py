import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api.endpoints import HistoricalDFSAPI
from src.etl.loaders import BettingLoader
from src.models import Session
from src.utils.logger import setup_logger

logger = setup_logger("load_dfs", "INFO")

def main():
    session = Session()
    try:
        api = HistoricalDFSAPI()
        logger.info("Fetching historical DFS event list...")
        events = api.get_event_list()
        
        if not events:
            logger.warning("No DFS events found")
            return
            
        # Try event 2 (Hero World Challenge, id 478, year 2025, tour pga)
        event = events[2]
        event_id = str(event['event_id'])
        year = event['calendar_year']
        tour = event['tour']
        logger.info(f"Loading DFS data for event {event_id} ({event['event_name']}) {tour} {year}...")
        
        data = api.get_dfs_points(event_id=event_id, tour=tour, year=year)
        
        loader = BettingLoader(session)
        count = loader.load_dfs_data(data)
        logger.info(f"Successfully loaded {count} DFS records")
        
    except Exception as e:
        logger.error(f"Error loading DFS data: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    main()
