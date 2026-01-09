"""Betting Tools API endpoints for DataGolf."""
from typing import Dict, List, Any, Optional
from src.api.client import DataGolfAPIClient


class BettingToolsAPI:
    """
    Client for Betting Tools API endpoints.
    
    Provides access to:
    - Live outright odds
    - Live matchup and 3-ball odds
    - All possible pairings odds
    """
    
    def __init__(self, client: Optional[DataGolfAPIClient] = None):
        """
        Initialize Betting Tools API client.
        
        Args:
            client: DataGolfAPIClient instance (creates new one if not provided)
        """
        self.client = client or DataGolfAPIClient()
    
    def get_outright_odds(
        self,
        tour: str = "pga",
        market: str = "win",
        odds_format: str = "percent",
        file_format: str = "json"
    ) -> Dict[str, Any]:
        """
        Get live outright betting odds.
        
        Compares current sportsbook odds to DataGolf model predictions.
        
        Args:
            tour: Tour identifier ('pga', 'euro', 'kft', 'liv')
            market: Market type ('win', 'top_5', 'top_10', 'top_20', 'make_cut')
            odds_format: Format for odds ('percent', 'american', 'decimal', 'fraction')
            file_format: Response format ('json' or 'csv')
            
        Returns:
            Dictionary containing outright odds data with keys:
            - event_name: Tournament name
            - event_id: DataGolf event ID
            - last_updated: Timestamp of last update
            - odds: List of player odds dictionaries
            
        Each odds entry includes:
            - dg_id: DataGolf player ID
            - player_name: Player name
            - dg_odds: DataGolf model odds
            - sportsbook_odds: Dictionary of odds from various sportsbooks
            - edge: Calculated betting edge
            
        Example:
            >>> api = BettingToolsAPI()
            >>> odds = api.get_outright_odds(tour='pga', market='win')
            >>> print(odds['event_name'])
            'The Masters'
        """
        params = {
            "tour": tour,
            "market": market,
            "odds_format": odds_format,
            "file_format": file_format
        }
        return self.client.get("betting-tools/outrights", params=params)
    
    def get_matchup_odds(
        self,
        tour: str = "pga",
        odds_format: str = "percent",
        file_format: str = "json"
    ) -> Dict[str, Any]:
        """
        Get live matchup and 3-ball betting odds.
        
        Args:
            tour: Tour identifier ('pga', 'euro', 'kft', 'liv')
            odds_format: Format for odds ('percent', 'american', 'decimal', 'fraction')
            file_format: Response format ('json' or 'csv')
            
        Returns:
            Dictionary containing matchup odds data with keys:
            - event_name: Tournament name
            - event_id: DataGolf event ID
            - last_updated: Timestamp of last update
            - matchups: List of matchup dictionaries
            
        Each matchup includes:
            - matchup_id: Unique matchup identifier
            - matchup_type: Type ('h2h' or '3ball')
            - players: List of players in matchup
            - dg_odds: DataGolf model odds for each player
            - sportsbook_odds: Dictionary of odds from various sportsbooks
            - edge: Calculated betting edge
            
        Example:
            >>> api = BettingToolsAPI()
            >>> matchups = api.get_matchup_odds(tour='pga')
            >>> print(matchups['event_name'])
            'The Masters'
        """
        params = {
            "tour": tour,
            "odds_format": odds_format,
            "file_format": file_format
        }
        return self.client.get("betting-tools/matchups", params=params)
    
    def get_all_pairings(
        self,
        tour: str = "pga",
        round_num: int = 1,
        file_format: str = "json"
    ) -> Dict[str, Any]:
        """
        Get DataGolf-calculated odds for all possible pairings.
        
        Provides model-generated odds for every possible head-to-head matchup
        in the next round.
        
        Args:
            tour: Tour identifier ('pga', 'euro', 'kft', 'liv')
            round_num: Round number (1-4)
            file_format: Response format ('json' or 'csv')
            
        Returns:
            Dictionary containing all pairings data with keys:
            - event_name: Tournament name
            - event_id: DataGolf event ID
            - round: Round number
            - pairings: List of all possible pairing dictionaries
            
        Each pairing includes:
            - player1_dg_id: First player's DG ID
            - player1_name: First player's name
            - player2_dg_id: Second player's DG ID
            - player2_name: Second player's name
            - player1_win_prob: Probability player 1 wins
            - player2_win_prob: Probability player 2 wins
            
        Example:
            >>> api = BettingToolsAPI()
            >>> pairings = api.get_all_pairings(tour='pga', round_num=1)
            >>> print(len(pairings['pairings']))
            4950  # For 100 players: C(100,2)
        """
        params = {
            "tour": tour,
            "round": round_num,
            "file_format": file_format
        }
        return self.client.get("betting-tools/matchups-all-pairings", params=params)
