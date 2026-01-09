"""Debug script to investigate the 500 error from Historical Raw Data API."""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api.endpoints import HistoricalRawDataAPI
from src.utils.logger import setup_logger

logger = setup_logger("debug_500", "DEBUG")


def investigate_500_error():
    """Try to get more details about the 500 error."""
    logger.info("Investigating Historical Raw Data API 500 error...")
    
    try:
        api = HistoricalRawDataAPI()
        
        # Try to get the raw response to see if there's more detail
        logger.info("Attempting to fetch event list...")
        response = api.client.get_raw(
            "historical-raw-data/event-list",
            params={"tour": "pga", "file_format": "json"}
        )
        
        logger.info(f"Status Code: {response.status_code}")
        logger.info(f"Response Headers: {dict(response.headers)}")
        logger.info(f"Response Text: {response.text[:500]}")  # First 500 chars
        
    except Exception as e:
        logger.error(f"Error occurred: {e}")
        logger.error(f"Error type: {type(e).__name__}")
        
        # Try to get more details from the exception
        if hasattr(e, '__cause__') and e.__cause__:
            logger.error(f"Caused by: {e.__cause__}")
        
        # Check if it's a requests exception with response
        if hasattr(e, 'response'):
            logger.error(f"Response available: {e.response}")


if __name__ == "__main__":
    investigate_500_error()
