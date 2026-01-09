"""Test script for DataGolf API client."""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api.client import DataGolfAPIClient
from src.api.endpoints import (
    GeneralUseAPI,
    ModelPredictionsAPI,
    HistoricalRawDataAPI,
    HistoricalOddsAPI,
    BettingToolsAPI,
    HistoricalDFSAPI,
)
from src.utils.logger import setup_logger

logger = setup_logger("test_api", "INFO")


def test_general_use_api():
    """Test General Use API endpoints."""
    logger.info("Testing General Use API...")
    
    try:
        api = GeneralUseAPI()
        
        # Test player list
        logger.info("Fetching player list...")
        players = api.get_player_list()
        logger.info(f"✓ Retrieved {len(players)} players")
        if players:
            logger.info(f"  Sample player: {players[0]}")
        
        # Test schedule
        logger.info("Fetching PGA Tour schedule...")
        schedule = api.get_schedule(tour="pga")
        if "schedule" in schedule:
            logger.info(f"✓ Retrieved schedule with {len(schedule['schedule'])} events")
            if schedule['schedule']:
                logger.info(f"  Sample event: {schedule['schedule'][0]['event_name']}")
        
        logger.info("✓ General Use API tests passed!\n")
        return True
        
    except Exception as e:
        logger.error(f"✗ General Use API test failed: {e}")
        return False


def test_model_predictions_api():
    """Test Model Predictions API endpoints."""
    logger.info("Testing Model Predictions API...")
    
    try:
        api = ModelPredictionsAPI()
        
        # Test rankings
        logger.info("Fetching DG rankings...")
        rankings = api.get_rankings()
        if "rankings" in rankings:
            logger.info(f"✓ Retrieved {len(rankings['rankings'])} player rankings")
            if rankings['rankings']:
                top_player = rankings['rankings'][0]
                logger.info(f"  #1 ranked player: {top_player.get('player_name', 'N/A')}")
        
        logger.info("✓ Model Predictions API tests passed!\n")
        return True
        
    except Exception as e:
        logger.error(f"✗ Model Predictions API test failed: {e}")
        return False


def test_historical_raw_data_api():
    """Test Historical Raw Data API endpoints."""
    logger.info("Testing Historical Raw Data API...")
    
    try:
        api = HistoricalRawDataAPI()
        
        # Test event list
        logger.info("Fetching historical event list...")
        events = api.get_event_list(tour="pga")
        logger.info(f"✓ Retrieved {len(events)} historical events")
        if events:
            logger.info(f"  Sample event: {events[0].get('event_name', 'N/A')} ({events[0].get('calendar_year', 'N/A')})")
        
        logger.info("✓ Historical Raw Data API tests passed!\n")
        return True
        
    except Exception as e:
        logger.error(f"✗ Historical Raw Data API test failed: {e}")
        return False


def test_historical_odds_api():
    """Test Historical Odds API endpoints."""
    logger.info("Testing Historical Odds API...")
    
    try:
        api = HistoricalOddsAPI()
        
        # Test event list
        logger.info("Fetching historical odds event list...")
        events = api.get_event_list()
        logger.info(f"✓ Retrieved {len(events)} events with odds data")
        if events:
            logger.info(f"  Sample event: {events[0].get('event_name', 'N/A')} ({events[0].get('calendar_year', 'N/A')})")
        
        logger.info("✓ Historical Odds API tests passed!\n")
        return True
        
    except Exception as e:
        logger.error(f"✗ Historical Odds API test failed: {e}")
        return False


def test_betting_tools_api():
    """Test Betting Tools API endpoints."""
    logger.info("Testing Betting Tools API...")
    
    try:
        api = BettingToolsAPI()
        
        # Test outright odds
        logger.info("Fetching live outright odds...")
        odds = api.get_outright_odds(tour="pga", market="win")
        if "odds" in odds:
            logger.info(f"✓ Retrieved odds for {len(odds['odds'])} players")
            if odds.get('event_name'):
                logger.info(f"  Event: {odds['event_name']}")
        
        logger.info("✓ Betting Tools API tests passed!\n")
        return True
        
    except Exception as e:
        logger.error(f"✗ Betting Tools API test failed: {e}")
        return False


def test_historical_dfs_api():
    """Test Historical DFS API endpoints."""
    logger.info("Testing Historical DFS API...")
    
    try:
        api = HistoricalDFSAPI()
        
        # Test event list
        logger.info("Fetching historical DFS event list...")
        events = api.get_event_list()
        logger.info(f"✓ Retrieved {len(events)} events with DFS data")
        if events:
            logger.info(f"  Sample event: {events[0].get('event_name', 'N/A')} ({events[0].get('calendar_year', 'N/A')})")
        
        logger.info("✓ Historical DFS API tests passed!\n")
        return True
        
    except Exception as e:
        logger.error(f"✗ Historical DFS API test failed: {e}")
        return False


def main():
    """Run all API tests."""
    logger.info("="*60)
    logger.info("DataGolf API Client Test Suite")
    logger.info("="*60 + "\n")
    
    results = {
        "General Use API": test_general_use_api(),
        "Model Predictions API": test_model_predictions_api(),
        "Historical Raw Data API": test_historical_raw_data_api(),
        "Historical Odds API": test_historical_odds_api(),
        "Betting Tools API": test_betting_tools_api(),
        "Historical DFS API": test_historical_dfs_api(),
    }
    
    logger.info("="*60)
    logger.info("Test Results Summary")
    logger.info("="*60)
    
    for test_name, passed in results.items():
        status = "✓ PASSED" if passed else "✗ FAILED"
        logger.info(f"{test_name}: {status}")
    
    total_passed = sum(results.values())
    total_tests = len(results)
    logger.info(f"\nTotal: {total_passed}/{total_tests} tests passed")
    
    return all(results.values())


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
