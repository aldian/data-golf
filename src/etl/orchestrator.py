"""Central ETL Orchestrator for DataGolf."""
from typing import List, Dict, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session

from src.models import Session as DefaultSession, Tournament
from src.api.endpoints import (
    GeneralUseAPI,
    ModelPredictionsAPI,
    HistoricalRawDataAPI,
    HistoricalOddsAPI,
    BettingToolsAPI,
    HistoricalDFSAPI
)
from src.etl.loaders import (
    PlayerLoader,
    CourseLoader,
    TournamentLoader,
    RankingLoader,
    PredictionLoader,
    PlayerSkillLoader,
    PerformanceLoader,
    BettingLoader
)
from src.utils.logger import setup_logger
from src.config import settings

logger = setup_logger("etl.orchestrator", settings.log_level)

class ETLOrchestrator:
    """Orchestrates ETL processes between API and Database."""
    
    def __init__(self, session: Optional[Session] = None):
        """Initialize with database session and API clients."""
        self.session = session or DefaultSession()
        
        # API Clients
        self.general_api = GeneralUseAPI()
        self.preds_api = ModelPredictionsAPI()
        self.historical_api = HistoricalRawDataAPI()
        self.odds_api = HistoricalOddsAPI()
        self.betting_api = BettingToolsAPI()
        self.dfs_api = HistoricalDFSAPI()
        
        # Loaders
        self.player_loader = PlayerLoader(self.session)
        self.course_loader = CourseLoader(self.session)
        self.tournament_loader = TournamentLoader(self.session)
        self.ranking_loader = RankingLoader(self.session)
        self.prediction_loader = PredictionLoader(self.session)
        self.skill_loader = PlayerSkillLoader(self.session)
        self.performance_loader = PerformanceLoader(self.session)
        self.betting_loader = BettingLoader(self.session)

    def run_core_load(self):
        """Load players, courses, and current schedule."""
        logger.info("Starting Core ETL Load...")
        
        # 1. Players
        logger.info("Syncing player list...")
        players = self.general_api.get_player_list()
        self.player_loader.load_players(players)
        
        # 2. Schedule & Courses
        tours_to_sync = ['pga', 'euro', 'kft', 'liv']
        
        for tour in tours_to_sync:
            logger.info(f"Syncing schedule and courses ({tour})...")
            try:
                schedule_data = self.general_api.get_schedule(tour=tour)
                
                # Extract courses from schedule
                courses_data = []
                tournaments_data = []
                
                for event in schedule_data.get('schedule', []):
                    event_id = str(event.get('event_id', ''))
                    # Skip if event_id is missing or TBD (prevents PK collisions and data errors)
                    if not event_id or event_id.upper() == 'TBD':
                        continue

                    # Correct course key (DataGolf usually uses 'course' for name in schedule)
                    course_keys = str(event.get('course_key', '')).split(';')
                    course_names = str(event.get('course', event.get('course_name', ''))).split(';')
                    
                    # Use only first course for tournament record if multiple
                    main_course_id = course_keys[0] if course_keys else None
                    
                    # Extract course metadata with safe numeric conversion
                    def safe_num(val):
                        if val is None or str(val).strip() == '' or str(val).upper() in ['TBD', 'TBC', 'N/A']:
                            return None
                        try:
                            return float(val)
                        except:
                            return None

                    latitude = safe_num(event.get('latitude'))
                    longitude = safe_num(event.get('longitude'))
                    location = event.get('location')
                    
                    for cid, cname in zip(course_keys, course_names):
                        if cid:
                            courses_data.append({
                                'course_id': cid,
                                'course_name': cname or cid,
                                'latitude': latitude,
                                'longitude': longitude,
                                'location': location,
                            })
                            
                    tournaments_data.append({
                        'event_id': event_id,
                        'event_name': event['event_name'],
                        'calendar_year': event.get('calendar_year') or (event.get('start_date', '')[:4] if event.get('start_date') else None),
                        'tour': tour,
                        'course_id': main_course_id,
                        'start_date': event.get('start_date'),
                        'end_date': event.get('end_date'),
                    })
                    
                if courses_data:
                    self.course_loader.load_courses(courses_data)
                if tournaments_data:
                    self.tournament_loader.load_tournaments(tournaments_data)
            except Exception as e:
                logger.error(f"Failed to sync schedule for {tour}: {e}")
            
        logger.info("Core ETL Load completed successfully.")

    def run_rankings_load(self):
        """Load current DG rankings."""
        logger.info("Starting Rankings ETL Load...")
        data = self.preds_api.get_rankings()
        rankings = data.get('rankings', [])
        last_updated = data.get('last_updated')
        
        try:
            if last_updated:
                ranking_date = datetime.strptime(last_updated.split('.')[0], "%Y-%m-%d %H:%M:%S")
            else:
                ranking_date = datetime.now()
        except Exception:
            ranking_date = datetime.now()
            
        self.ranking_loader.load_rankings(rankings, ranking_date)
        logger.info("Rankings ETL Load completed.")

    def run_predictions_load(self, event_id: str):
        """Load pre-tournament predictions for a specific event."""
        logger.info(f"Starting Predictions ETL Load for event {event_id}...")
        
        # Pre-tournament
        data = self.preds_api.get_pre_tournament_predictions(event_id=event_id)
        predictions = data.get('predictions', [])
        
        if predictions:
            self.prediction_loader.load_predictions(
                predictions, 
                event_id, 
                'pre_tournament', 
                datetime.now()
            )
        
        # Skill Decompositions
        skill_data = self.preds_api.get_skill_decompositions(event_id=event_id)
        skills = skill_data.get('players', [])
        if skills:
            self.skill_loader.load_skills(skills, datetime.now(), event_id=event_id)
            
        logger.info(f"Predictions ETL Load for event {event_id} completed.")

    def backfill_predictions(self, tour: str, year: int):
        """Backfill historical pre-tournament predictions for a given tour and year."""
        logger.info(f"Backfilling predictions for {tour} {year}...")
        
        # Use performance event list as a reliable source of historical events
        events = self.historical_api.get_event_list(tour=tour)
        year_events = [e for e in events if int(e['calendar_year']) == year]
        
        logger.info(f"Found {len(year_events)} events for predictions backfill")
        
        for event in year_events:
            event_id = str(event['event_id'])
            event_name = event['event_name']
            
            logger.info(f"Loading predictions for: {event_name} ({event_id})")
            
            # Ensure tournament exists
            self._ensure_tournament_exists(event_id, event_name, year, tour)
            
            try:
                # Get historical predictions
                data = self.preds_api.get_historical_predictions(event_id=event_id, year=year)
                
                # archive format returns {model_name: [predictions], ...}
                models_to_load = ['baseline', 'baseline_history_fit']
                for model in models_to_load:
                    predictions = data.get(model, [])
                    if predictions:
                        self.prediction_loader.load_predictions(
                            predictions, 
                            event_id, 
                            f'pre_tournament_{model}', 
                            datetime.now()
                        )
                
            except Exception as e:
                logger.debug(f"Skipping predictions for {event_id}: {e}")
                
        # Skill decompositions/ratings are typically current-only via API
        try:
            logger.info(f"Syncing current skill ratings for {tour}...")
            skill_data = self.preds_api.get_skill_ratings()
            # Handle both 'players' and 'ratings' or top-level list
            skills = []
            if isinstance(skill_data, list):
                skills = skill_data
            elif isinstance(skill_data, dict):
                skills = skill_data.get('players', skill_data.get('ratings', []))
                
            if skills:
                # Skill ratings from this endpoint don't have event_id
                self.skill_loader.load_skills(skills, datetime.now(), event_id=None)
                logger.info(f"✓ Loaded {len(skills)} skill ratings")
        except Exception as e:
            logger.debug(f"Failed to sync skill ratings for {tour}: {e}")
            
        logger.info(f"Predictions backfill for {tour} {year} completed.")

    def backfill_performance(self, tour: str, year: int):
        """Backfill historical rounds and stats for a given tour and year."""
        logger.info(f"Backfilling performance data for {tour} {year}...")
        
        events = self.historical_api.get_event_list(tour=tour)
        year_events = [e for e in events if int(e['calendar_year']) == year]
        
        logger.info(f"Found {len(year_events)} events for {tour} {year}")
        
        for event in year_events:
            event_id = str(event['event_id'])
            eyear = int(event['calendar_year'])
            etour = event.get('tour', tour)
            
            logger.info(f"Loading performance for event: {event['event_name']} ({event_id}) {etour} {eyear}")
            
            # Ensure tournament exists to prevent FK violation
            self._ensure_tournament_exists(event_id, event['event_name'], eyear, etour)
            
            try:
                # Historical raw rounds returns player-centric nested structure ('scores' key)
                data = self.historical_api.get_rounds(event_id=event_id, tour=etour, year=eyear)
                scores = data.get('scores', [])
                
                # Flatten scores into round-level data
                flattened_rounds = []
                for p in scores:
                    dg_id = p.get('dg_id')
                    player_name = p.get('player_name')
                    
                    # Extract round_1 through round_4
                    for r_num in range(1, 5):
                        r_key = f'round_{r_num}'
                        r_data = p.get(r_key)
                        if r_data and isinstance(r_data, dict):
                            # Map historical keys to loader expected keys
                            round_dict = {
                                'dg_id': dg_id,
                                'player_name': player_name,
                                'round_num': r_num,
                                **r_data
                            }
                            flattened_rounds.append(round_dict)
                            
                if flattened_rounds:
                    self.performance_loader.load_performance_data(flattened_rounds, event_id)
                else:
                    logger.debug(f"No valid round data found for {event_id}")
                    
            except Exception as e:
                logger.error(f"Failed to process performance for {event_id}: {e}")
                
        logger.info(f"Backfill for {tour} {year} completed.")

    def backfill_dfs(self, tour: Optional[str] = None, year: Optional[int] = None):
        """Backfill historical DFS data."""
        logger.info(f"Backfilling DFS data {'for year ' + str(year) if year else ''}...")
        events = self.dfs_api.get_event_list()
        
        if tour:
            events = [e for e in events if e.get('tour') == tour]
        if year:
            events = [e for e in events if int(e.get('calendar_year', 0)) == year]
            
        logger.info(f"Found {len(events)} DFS events to process")
        
        for event in events:
            event_id = str(event['event_id'])
            # Historical DFS requires tour and year in most cases to avoid 400
            year = event.get('calendar_year')
            etour = event.get('tour')
            
            logger.info(f"Loading DFS for event: {event['event_name']} ({event_id}) {etour} {year}")
            
            # Ensure tournament exists
            self._ensure_tournament_exists(event_id, event['event_name'], year, etour)

            try:
                data = self.dfs_api.get_dfs_points(event_id=event_id, tour=etour, year=year)
                self.betting_loader.load_dfs_data(data)
            except Exception as e:
                logger.debug(f"Skipping DFS for {event_id}: {e}")
                
        logger.info("DFS Backfill completed.")

    def backfill_odds(self, tour: Optional[str] = None, year: Optional[int] = None, book: str = "draftkings"):
        """Backfill historical odds data."""
        logger.info(f"Backfilling odds data from {book}...")
        events = self.odds_api.get_event_list()
        
        if tour:
            # Check if any event has 'tour' key
            has_tour = any('tour' in e for e in events)
            if has_tour:
                events = [e for e in events if e.get('tour') == tour.lower()]
            else:
                logger.warning(f"Tour filtering requested for '{tour}' but 'tour' key missing in odds event list. Proceeding without tour filter.")
        
        if year:
            events = [e for e in events if int(e.get('calendar_year', 0)) == year]
            
        logger.info(f"Found {len(events)} odds events to process")
        
        for event in events:
            event_id = str(event['event_id'])
            eyear = event.get('calendar_year')
            logger.info(f"Loading {book} odds for event: {event['event_name']} ({event_id}) Year {eyear}...")
            
            # Ensure tournament exists to prevent FK violation
            self._ensure_tournament_exists(event_id, event['event_name'], eyear)
            
            try:
                # Outrights
                if event.get('outrights') == 'yes':
                    for market in ['win', 'top_5', 'top_10', 'top_20', 'make_cut']:
                        try:
                            data = self.odds_api.get_outright_odds(event_id=event_id, book=book, year=eyear, market=market)
                            # Handle inconsistent keys 'odds' vs 'odds_data'
                            odds_list = data.get('odds') or data.get('odds_data')
                            if isinstance(odds_list, list):
                                self.betting_loader.load_outright_odds(odds_list, event_id, market, book)
                            else:
                                logger.info(f"No {market} odds list found for {event_id} ({book}) - Response: {odds_list}")
                        except Exception as e:
                            logger.error(f"Error fetching {market} odds for {event_id}: {e}")
                else:
                    logger.info(f"Skipping outrights for {event_id} (API flag 'outrights' is {event.get('outrights')})")


                
                # Matchups
                if event.get('matchups') == 'yes':
                    try:
                        m_data = self.odds_api.get_matchup_odds(event_id=event_id, book=book, year=eyear)
                        # Handle inconsistent keys 'odds' vs 'matchup_data'
                        matchups = m_data.get('odds') or m_data.get('matchup_data')
                        if isinstance(matchups, list):
                            self.betting_loader.load_matchup_odds(matchups, event_id, book)
                        else:
                            logger.info(f"No matchups list found for {event_id} ({book}) - Response: {matchups}")
                    except Exception as e:
                        logger.error(f"Error fetching matchup odds for {event_id}: {e}")
                else:
                    logger.info(f"Skipping matchups for {event_id} (API flag 'matchups' is {event.get('matchups')})")
                    
            except Exception as e:
                logger.error(f"Failed to process {book} odds for {event_id}: {e}")
                
        logger.info(f"{book.capitalize()} Odds Backfill completed.")

    def close(self):
        """Close the database session."""
        self.session.close()

    def _ensure_tournament_exists(self, event_id: str, event_name: str, year: Optional[int] = None, tour: Optional[str] = None):
        """Lazy load tournament if it doesn't exist."""
        try:
            exists = self.session.query(Tournament.event_id).filter_by(event_id=str(event_id)).first()
            if not exists:
                logger.info(f"Lazy loading missing tournament: {event_name} ({event_id})")
                new_tournament = Tournament(
                    event_id=str(event_id),
                    event_name=event_name,
                    calendar_year=int(year) if year else None,
                    tour=tour,  # Might be None if coming from Odds API
                    # Dates and courses will be null until schedule sync catches it
                )
                self.session.add(new_tournament)
                self.session.commit()
        except Exception as e:
            logger.error(f"Error ensuring tournament exists for {event_id}: {e}")
            self.session.rollback()
