import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api.endpoints import HistoricalOddsAPI
from src.utils.logger import setup_logger

logger = setup_logger("debug_odds", "INFO")

def main():
    api = HistoricalOddsAPI()
    logger.info("Fetching historical odds event list...")
    events = api.get_event_list()
    
    if events:
        event_id = events[0]['event_id']
        logger.info(f"Fetching outright odds for event {event_id} ({events[0]['event_name']})...")
        odds_data = api.get_outright_odds(event_id=str(event_id), market='win')
        
        logger.info(f"Root keys: {list(odds_data.keys())}")
        if 'odds' in odds_data and odds_data['odds']:
            logger.info(f"Sample odds record: {odds_data['odds'][0]}")
    else:
        logger.warning("No events found")

if __name__ == "__main__":
    main()
