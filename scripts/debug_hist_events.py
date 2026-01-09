import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api.endpoints import HistoricalRawDataAPI
from src.utils.logger import setup_logger

logger = setup_logger("debug_hist_events", "INFO")

def main():
    api = HistoricalRawDataAPI()
    logger.info("Fetching Historical Event List...")
    events = api.get_event_list()
    
    if events:
        first_event = events[0]
        logger.info(f"Keys in first event: {list(first_event.keys())}")
        logger.info(f"First event: {first_event}")
    else:
        logger.warning("No events found")

if __name__ == "__main__":
    main()
