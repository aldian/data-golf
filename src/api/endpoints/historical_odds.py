"""Historical Odds API endpoints for DataGolf."""
from typing import Dict, List, Any, Optional
from src.api.client import DataGolfAPIClient


class HistoricalOddsAPI:
    """
    Client for Historical Odds API endpoints.
    
    Provides access to:
    - Event lists for historical odds
    - Outright odds (win, top 5/10/20, make cut)
    - Matchup and 3-ball odds
    """
    
    def __init__(self, client: Optional[DataGolfAPIClient] = None):
        """
        Initialize Historical Odds API client.
        
        Args:
            client: DataGolfAPIClient instance (creates new one if not provided)
        """
        self.client = client or DataGolfAPIClient()
    
    def get_event_list(self, file_format: str = "json") -> List[Dict[str, Any]]:
        """
        Get list of all events with historical odds data.
        
        Args:
            file_format: Response format ('json' or 'csv')
            
        Returns:
            List of event dictionaries with keys:
            - event_id: DataGolf event ID
            - event_name: Tournament name
            - calendar_year: Year
            - tour: Tour name
            - data_available: Types of odds data available
            
        Example:
            >>> api = HistoricalOddsAPI()
            >>> events = api.get_event_list()
            >>> print(events[0])
            {
                'event_id': 12,
                'event_name': 'The Masters',
                'calendar_year': 2024,
                ...
            }
        """
        params = {"file_format": file_format}
        response = self.client.get("historical-odds/event-list", params=params)
        
        if isinstance(response, list):
            return response
        return response.get("events", response)
    
    def get_outright_odds(
        self,
        event_id: str,
        book: str,
        year: Optional[int] = None,
        market: str = "win",
        file_format: str = "json"
    ) -> Dict[str, Any]:
        """
        Get historical outright odds for a tournament from a specific book.
        
        Args:
            event_id: DataGolf event ID
            book: Sportsbook name (e.g., 'draftkings', 'fanduel', 'bet365')
            year: Calendar year
            market: Market type ('win', 'top_5', 'top_10', 'top_20', 'make_cut')
            file_format: Response format ('json' or 'csv')
            
        Returns:
            Dictionary containing outright odds data
        """
        params = {
            "event_id": event_id,
            "book": book,
            "market": market,
            "file_format": file_format
        }
        if year:
            params["year"] = year
            
        return self.client.get("historical-odds/outrights", params=params)
    
    def get_matchup_odds(
        self,
        event_id: str,
        book: str,
        year: Optional[int] = None,
        file_format: str = "json"
    ) -> Dict[str, Any]:
        """
        Get historical matchup and 3-ball odds from a specific book.
        
        Args:
            event_id: DataGolf event ID
            book: Sportsbook name (e.g., 'draftkings', 'fanduel', 'pinnacle')
            year: Calendar year
            file_format: Response format ('json' or 'csv')
            
        Returns:
            Dictionary containing matchup odds data
        """
        params = {
            "event_id": event_id,
            "book": book,
            "file_format": file_format
        }
        if year:
            params["year"] = year
            
        return self.client.get("historical-odds/matchups", params=params)
