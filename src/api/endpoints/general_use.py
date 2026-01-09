"""General Use API endpoints for DataGolf."""
from typing import Dict, List, Any, Optional
from src.api.client import DataGolfAPIClient


class GeneralUseAPI:
    """
    Client for General Use API endpoints.
    
    Provides access to:
    - Player lists and IDs
    - Tour schedules
    - Field updates (tee times, DFS salaries, WDs)
    """
    
    def __init__(self, client: Optional[DataGolfAPIClient] = None):
        """
        Initialize General Use API client.
        
        Args:
            client: DataGolfAPIClient instance (creates new one if not provided)
        """
        self.client = client or DataGolfAPIClient()
    
    def get_player_list(self, file_format: str = "json") -> List[Dict[str, Any]]:
        """
        Get list of all players with their DataGolf IDs.
        
        Returns names, DG IDs, country, and amateur status for all major tour
        players since 2018.
        
        Args:
            file_format: Response format ('json' or 'csv')
            
        Returns:
            List of player dictionaries with keys:
            - dg_id: DataGolf player ID
            - player_name: Player's full name
            - country: Player's country
            - amateur: Boolean indicating amateur status
            
        Example:
            >>> api = GeneralUseAPI()
            >>> players = api.get_player_list()
            >>> print(players[0])
            {
                'dg_id': 14636,
                'player_name': 'Scottie Scheffler',
                'country': 'United States',
                'amateur': False
            }
        """
        params = {"file_format": file_format}
        response = self.client.get("get-player-list", params=params)
        
        # Response is a list of players
        if isinstance(response, list):
            return response
        # Some endpoints return {"players": [...]}
        return response.get("players", response)
    
    def get_schedule(
        self,
        tour: str = "pga",
        file_format: str = "json"
    ) -> Dict[str, Any]:
        """
        Get tour schedule with event and course information.
        
        Args:
            tour: Tour identifier ('pga', 'euro', 'kft', 'liv', 'alt')
            file_format: Response format ('json' or 'csv')
            
        Returns:
            Dictionary containing schedule data with keys:
            - schedule: List of tournament dictionaries
            - current_season: Current season year
            
        Each tournament includes:
            - event_id: DataGolf event ID
            - event_name: Tournament name
            - course_name: Course name
            - course_id: DataGolf course ID
            - start_date: Tournament start date
            - end_date: Tournament end date
            - calendar_year: Year
            - latitude: Course latitude
            - longitude: Course longitude
            - tour: Tour name
            
        Example:
            >>> api = GeneralUseAPI()
            >>> schedule = api.get_schedule(tour='pga')
            >>> print(schedule['schedule'][0])
            {
                'event_id': 12,
                'event_name': 'The Masters',
                'course_name': 'Augusta National Golf Club',
                ...
            }
        """
        params = {
            "tour": tour,
            "file_format": file_format
        }
        return self.client.get("get-schedule", params=params)
    
    def get_field_updates(
        self,
        tour: str = "pga",
        file_format: str = "json"
    ) -> Dict[str, Any]:
        """
        Get current field updates including WDs, tee times, and DFS salaries.
        
        Provides real-time updates on current tournament fields.
        
        Args:
            tour: Tour identifier ('pga', 'euro', 'kft', 'liv')
            file_format: Response format ('json' or 'csv')
            
        Returns:
            Dictionary containing field update data with keys:
            - event_name: Current tournament name
            - event_id: DataGolf event ID
            - year: Tournament year
            - field: List of player field entries
            
        Each field entry includes:
            - dg_id: DataGolf player ID
            - player_name: Player name
            - country: Player country
            - amateur: Amateur status
            - tee_time: Tee time (if available)
            - course: Course assignment (if multiple courses)
            - dk_salary: DraftKings salary
            - fd_salary: FanDuel salary
            - odds: Tournament odds
            
        Example:
            >>> api = GeneralUseAPI()
            >>> field = api.get_field_updates(tour='pga')
            >>> print(field['event_name'])
            'The Masters'
        """
        params = {
            "tour": tour,
            "file_format": file_format
        }
        return self.client.get("field-updates", params=params)
