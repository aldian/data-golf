"""Historical DFS Data API endpoints for DataGolf."""
from typing import Dict, List, Any, Optional
from src.api.client import DataGolfAPIClient


class HistoricalDFSAPI:
    """
    Client for Historical DFS Data API endpoints.
    
    Provides access to:
    - Event lists for historical DFS data
    - DFS points and salaries
    - Ownership percentages
    """
    
    def __init__(self, client: Optional[DataGolfAPIClient] = None):
        """
        Initialize Historical DFS API client.
        
        Args:
            client: DataGolfAPIClient instance (creates new one if not provided)
        """
        self.client = client or DataGolfAPIClient()
    
    def get_event_list(self, file_format: str = "json") -> List[Dict[str, Any]]:
        """
        Get list of all events with historical DFS data.
        
        Args:
            file_format: Response format ('json' or 'csv')
            
        Returns:
            List of event dictionaries with keys:
            - event_id: DataGolf event ID
            - event_name: Tournament name
            - calendar_year: Year
            - tour: Tour name
            - dfs_platforms: List of DFS platforms with data
            
        Example:
            >>> api = HistoricalDFSAPI()
            >>> events = api.get_event_list()
            >>> print(events[0])
            {
                'event_id': 12,
                'event_name': 'The Masters',
                'dfs_platforms': ['draftkings', 'fanduel'],
                ...
            }
        """
        params = {"file_format": file_format}
        response = self.client.get("historical-dfs-data/event-list", params=params)
        
        if isinstance(response, list):
            return response
        return response.get("events", response)
    
    def get_dfs_points(
        self,
        event_id: str,
        tour: Optional[str] = None,
        year: Optional[int] = None,
        file_format: str = "json"
    ) -> Dict[str, Any]:
        """
        Get historical DFS points and salaries.
        
        Args:
            event_id: DataGolf event ID
            tour: Tour identifier ('pga', 'euro', 'kft', 'liv')
            year: Calendar year
            file_format: Response format ('json' or 'csv')
            
        Returns:
            Dictionary containing DFS data
        """
        params = {
            "event_id": event_id,
            "file_format": file_format
        }
        if tour:
            params["tour"] = tour
        if year:
            params["year"] = year
            
        return self.client.get("historical-dfs-data/points", params=params)
