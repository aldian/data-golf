import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api.endpoints import HistoricalDFSAPI
from src.utils.logger import setup_logger

logger = setup_logger("debug_dfs_list", "INFO")

def main():
    api = HistoricalDFSAPI()
    logger.info("Fetching historical DFS event list...")
    events = api.get_event_list()
    
    if events:
        logger.info(f"Retrieved {len(events)} events")
        for i in range(min(5, len(events))):
            logger.info(f"Event {i}: {events[i]}")
    else:
        logger.warning("No events found")

if __name__ == "__main__":
    main()
