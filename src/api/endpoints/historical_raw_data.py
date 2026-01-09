"""Historical Raw Data API endpoints for DataGolf."""
from typing import Dict, List, Any, Optional
from src.api.client import DataGolfAPIClient


class HistoricalRawDataAPI:
    """
    Client for Historical Raw Data API endpoints.
    
    Provides access to:
    - Event lists for historical data
    - Round-level scoring data
    - Strokes-gained statistics
    - Traditional statistics
    """
    
    def __init__(self, client: Optional[DataGolfAPIClient] = None):
        """
        Initialize Historical Raw Data API client.
        
        Args:
            client: DataGolfAPIClient instance (creates new one if not provided)
        """
        self.client = client or DataGolfAPIClient()
    
    def get_event_list(
        self,
        tour: str = "pga",
        file_format: str = "json"
    ) -> List[Dict[str, Any]]:
        """
        Get list of all events available in historical raw data archive.
        
        Args:
            tour: Tour identifier ('pga', 'euro', 'kft', 'liv', 'alt', 'all')
            file_format: Response format ('json' or 'csv')
            
        Returns:
            List of event dictionaries.
        """
        params = {
            "file_format": file_format
        }
        # DataGolf support says 'tour' is not supported on this endpoint
        response = self.client.get("historical-raw-data/event-list", params=params)
        
        events = response if isinstance(response, list) else response.get("events", [])
        
        if tour and tour.lower() != "all":
            events = [e for e in events if e.get('tour') == tour.lower()]
            
        return events
    
    def get_rounds(
        self,
        event_id: str,
        tour: str,
        year: int,
        file_format: str = "json"
    ) -> Dict[str, Any]:
        """
        Get round-level scoring and statistics data.
        
        Args:
            event_id: DataGolf event ID
            tour: Tour identifier ('pga', 'euro', etc.)
            year: Calendar year
            file_format: Response format ('json' or 'csv')
            
        Returns:
            Dictionary containing round data
        """
        params = {
            "event_id": event_id,
            "tour": tour,
            "year": year,
            "file_format": file_format
        }
        return self.client.get("historical-raw-data/rounds", params=params)
    
    def get_stats(
        self,
        event_id: str,
        tour: str,
        year: int,
        file_format: str = "json"
    ) -> Dict[str, Any]:
        """
        Get tournament-level statistics.
        
        Args:
            event_id: DataGolf event ID
            tour: Tour identifier ('pga', 'euro', etc.)
            year: Calendar year
            file_format: Response format ('json' or 'csv')
            
        Returns:
            Dictionary containing tournament stats
        """
        params = {
            "event_id": event_id,
            "tour": tour,
            "year": year,
            "file_format": file_format
        }
        return self.client.get("historical-raw-data/stats", params=params)
