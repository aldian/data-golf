import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api.endpoints import GeneralUseAPI
from src.utils.logger import setup_logger

logger = setup_logger("debug_schedule", "INFO")

def main():
    api = GeneralUseAPI()
    logger.info("Fetching PGA schedule...")
    schedule = api.get_schedule(tour='pga')
    
    logger.info(f"Root keys: {list(schedule.keys())}")
    logger.info(f"Current season: {schedule.get('current_season')}")
    
    events = schedule.get('schedule', [])
    if events:
        first_event = events[0]
        logger.info(f"Keys in first event: {list(first_event.keys())}")
        logger.info(f"First event: {first_event}")

if __name__ == "__main__":
    main()
