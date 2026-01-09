"""Model Predictions API endpoints for DataGolf."""
from typing import Dict, List, Any, Optional
from src.api.client import DataGolfAPIClient


class ModelPredictionsAPI:
    """
    Client for Model Predictions API endpoints.
    
    Provides access to:
    - DataGolf rankings
    - Pre-tournament predictions
    - Player skill decompositions
    - Live model predictions
    """
    
    def __init__(self, client: Optional[DataGolfAPIClient] = None):
        """
        Initialize Model Predictions API client.
        
        Args:
            client: DataGolfAPIClient instance (creates new one if not provided)
        """
        self.client = client or DataGolfAPIClient()
    
    def get_rankings(self, file_format: str = "json") -> Dict[str, Any]:
        """
        Get current DataGolf rankings.
        
        Returns top 500 players with DG skill ratings and OWGR ranks.
        
        Args:
            file_format: Response format ('json' or 'csv')
            
        Returns:
            Dictionary containing rankings data with keys:
            - rankings: List of player ranking dictionaries
            - last_updated: Timestamp of last update
            
        Each ranking includes:
            - dg_id: DataGolf player ID
            - player_name: Player name
            - primary_tour: Player's primary tour
            - dg_skill_estimate: DataGolf skill rating
            - dg_rank: DataGolf ranking
            - owgr_rank: Official World Golf Ranking
            - country: Player country
            
        Example:
            >>> api = ModelPredictionsAPI()
            >>> rankings = api.get_rankings()
            >>> print(rankings['rankings'][0])
            {
                'dg_id': 14636,
                'player_name': 'Scottie Scheffler',
                'dg_rank': 1,
                'dg_skill_estimate': 3.2,
                ...
            }
        """
        params = {"file_format": file_format}
        return self.client.get("preds/get-dg-rankings", params=params)
    
    def get_pre_tournament_predictions(
        self,
        tour: str = "pga",
        add_position: str = "win",
        market: str = "all",
        odds_format: str = "percent",
        file_format: str = "json"
    ) -> Dict[str, Any]:
        """
        Get pre-tournament predictions for upcoming events.
        
        Provides probabilistic forecasts for tournament outcomes.
        
        Args:
            tour: Tour identifier ('pga', 'euro', 'kft', 'liv', 'alt')
            add_position: Position to predict ('win', 'top_5', 'top_10', 'top_20', 'make_cut')
            market: Market type ('all', 'win', 'matchup')
            odds_format: Format for odds ('percent', 'american', 'decimal', 'fraction')
            file_format: Response format ('json' or 'csv')
            
        Returns:
            Dictionary containing prediction data with keys:
            - event_name: Tournament name
            - event_id: DataGolf event ID
            - predictions: List of player prediction dictionaries
            
        Each prediction includes:
            - dg_id: DataGolf player ID
            - player_name: Player name
            - country: Player country
            - win_prob: Win probability
            - top_5_prob: Top 5 probability
            - top_10_prob: Top 10 probability
            - top_20_prob: Top 20 probability
            - make_cut_prob: Make cut probability
            - baseline_history_fit: Model fit score
            
        Example:
            >>> api = ModelPredictionsAPI()
            >>> preds = api.get_pre_tournament_predictions(tour='pga')
            >>> print(preds['event_name'])
            'The Masters'
        """
        params = {
            "tour": tour,
            "add_position": add_position,
            "market": market,
            "odds_format": odds_format,
            "file_format": file_format
        }
        return self.client.get("preds/pre-tournament", params=params)

    def get_historical_predictions(
        self,
        event_id: str,
        year: int,
        odds_format: str = "percent",
        file_format: str = "json"
    ) -> Dict[str, Any]:
        """
        Get historical pre-tournament predictions for archived events.
        
        Args:
            event_id: DataGolf event ID
            year: Calendar year
            odds_format: Format for odds ('percent', 'american', 'decimal', 'fraction')
            file_format: Response format ('json' or 'csv')
            
        Returns:
            Dictionary containing historical prediction data.
        """
        params = {
            "event_id": event_id,
            "year": year,
            "odds_format": odds_format,
            "file_format": file_format
        }
        return self.client.get("preds/pre-tournament-archive", params=params)
    
    def get_skill_decompositions(
        self,
        tour: str = "pga",
        file_format: str = "json"
    ) -> Dict[str, Any]:
        """
        Get player skill decompositions.
        
        Provides detailed breakdown of player skills across different aspects
        of the game (off-the-tee, approach, around-the-green, putting).
        
        Args:
            tour: Tour identifier ('pga', 'euro')
            file_format: Response format ('json' or 'csv')
            
        Returns:
            Dictionary containing skill decomposition data with keys:
            - event_name: Tournament name
            - event_id: DataGolf event ID
            - decompositions: List of player skill dictionaries
            
        Each decomposition includes:
            - dg_id: DataGolf player ID
            - player_name: Player name
            - sg_ott: Strokes-gained off-the-tee
            - sg_app: Strokes-gained approach
            - sg_arg: Strokes-gained around-the-green
            - sg_putt: Strokes-gained putting
            - sg_total: Total strokes-gained
            
        Example:
            >>> api = ModelPredictionsAPI()
            >>> skills = api.get_skill_decompositions(tour='pga')
            >>> print(skills['decompositions'][0])
            {
                'player_name': 'Scottie Scheffler',
                'sg_ott': 0.5,
                'sg_app': 1.2,
                ...
            }
        """
        params = {
            "tour": tour,
            "file_format": file_format
        }
        return self.client.get("preds/skill-decompositions", params=params)
    
    def get_skill_ratings(self, file_format: str = "json") -> List[Dict[str, Any]]:
        """
        Get player skill ratings.
        
        Returns detailed skill estimates for all players.
        
        Args:
            file_format: Response format ('json' or 'csv')
            
        Returns:
            List of player skill rating dictionaries with keys:
            - dg_id: DataGolf player ID
            - player_name: Player name
            - primary_tour: Primary tour
            - sg_ott: Off-the-tee skill rating
            - sg_app: Approach skill rating
            - sg_arg: Around-the-green skill rating
            - sg_putt: Putting skill rating
            - sg_total: Total skill rating
            
        Example:
            >>> api = ModelPredictionsAPI()
            >>> ratings = api.get_skill_ratings()
            >>> print(ratings[0])
            {
                'player_name': 'Scottie Scheffler',
                'sg_total': 3.2,
                ...
            }
        """
        params = {"file_format": file_format}
        response = self.client.get("preds/skill-ratings", params=params)
        
        if isinstance(response, list):
            return response
        return response.get("ratings", response)
    
    def get_live_predictions(
        self,
        tour: str = "pga",
        dead_heat: str = "no",
        odds_format: str = "percent",
        file_format: str = "json"
    ) -> Dict[str, Any]:
        """
        Get live tournament predictions.
        
        Updated every 5 minutes during tournament play.
        
        Args:
            tour: Tour identifier ('pga', 'euro', 'kft', 'liv')
            dead_heat: Include dead heat adjustments ('yes' or 'no')
            odds_format: Format for odds ('percent', 'american', 'decimal', 'fraction')
            file_format: Response format ('json' or 'csv')
            
        Returns:
            Dictionary containing live prediction data with keys:
            - event_name: Tournament name
            - event_id: DataGolf event ID
            - last_updated: Timestamp of last update
            - predictions: List of player live prediction dictionaries
            
        Each prediction includes:
            - dg_id: DataGolf player ID
            - player_name: Player name
            - current_position: Current leaderboard position
            - total_score: Current total score
            - thru: Holes completed
            - win_prob: Win probability
            - top_5_prob: Top 5 probability
            - top_10_prob: Top 10 probability
            - top_20_prob: Top 20 probability
            - make_cut_prob: Make cut probability
            
        Example:
            >>> api = ModelPredictionsAPI()
            >>> live = api.get_live_predictions(tour='pga')
            >>> print(live['event_name'])
            'The Masters'
        """
        params = {
            "tour": tour,
            "dead_heat": dead_heat,
            "odds_format": odds_format,
            "file_format": file_format
        }
        return self.client.get("preds/in-play", params=params)
