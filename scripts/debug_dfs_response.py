import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api.endpoints import HistoricalDFSAPI
from src.utils.logger import setup_logger

logger = setup_logger("debug_dfs_response", "INFO")

def main():
    api = HistoricalDFSAPI()
    events = api.get_event_list()
    event = events[2]
    logger.info(f"Fetching DFS for {event['event_name']}...")
    data = api.get_dfs_points(event_id=str(event['event_id']), tour=event['tour'], year=event['calendar_year'])
    logger.info(f"Keys: {list(data.keys())}")
    for key in data.keys():
        if isinstance(data[key], list):
            logger.info(f"List key '{key}' has {len(data[key])} items")
            if data[key]:
                logger.info(f"Sample item from '{key}': {data[key][0]}")

if __name__ == "__main__":
    main()
