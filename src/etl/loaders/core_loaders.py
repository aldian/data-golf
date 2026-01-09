"""Data loaders for inserting API data into database."""
from typing import List, Dict, Any, Optional
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError

from src.models import Session, Player, Course, Tournament
from src.utils.logger import setup_logger

logger = setup_logger("loaders", "INFO")


class PlayerLoader:
    """Load player data into database."""
    
    def __init__(self, session: Optional[Session] = None):
        """Initialize loader with database session."""
        self.session = session or Session()
    
    def load_players(self, players_data: List[Dict[str, Any]], batch_size: int = 50) -> int:
        """
        Load players into database with upsert logic.
        
        Args:
            players_data: List of player dictionaries from API
            batch_size: Number of records to insert per batch (default: 50)
            
        Returns:
            Number of players loaded/updated
        """
        if not players_data:
            logger.warning("No player data to load")
            return 0
        
        total_loaded = 0
        
        # Process in batches to avoid PostgreSQL parameter limit
        for i in range(0, len(players_data), batch_size):
            batch = players_data[i:i + batch_size]
            
            try:
                # Prepare data for bulk insert
                values_list = []
                for player_dict in batch:
                    values_list.append({
                        'dg_id': player_dict['dg_id'],
                        'player_name': player_dict['player_name'],
                        'country': player_dict.get('country'),
                        'country_code': player_dict.get('country_code'),
                        'amateur': player_dict.get('amateur', False),
                    })
                
                # Use bulk insert with ON CONFLICT
                stmt = insert(Player).values(values_list)
                stmt = stmt.on_conflict_do_update(
                    index_elements=['dg_id'],
                    set_={
                        'player_name': stmt.excluded.player_name,
                        'country': stmt.excluded.country,
                        'country_code': stmt.excluded.country_code,
                        'amateur': stmt.excluded.amateur,
                    }
                )
                
                self.session.execute(stmt)
                self.session.commit()
                
                total_loaded += len(values_list)
                logger.debug(f"Loaded batch {i//batch_size + 1}: {len(values_list)} players")
                
            except Exception as e:
                self.session.rollback()
                logger.error(f"Failed to load batch {i//batch_size + 1}: {e}")
                raise
        
        logger.info(f"✓ Loaded/updated {total_loaded} players")
        return total_loaded


class CourseLoader:
    """Load course data into database."""
    
    def __init__(self, session: Optional[Session] = None):
        """Initialize loader with database session."""
        self.session = session or Session()
    
    def load_courses(self, courses_data: List[Dict[str, Any]], batch_size: int = 50) -> int:
        """
        Load courses into database with upsert logic.
        
        Args:
            courses_data: List of course dictionaries
            batch_size: Number of records to insert per batch (default: 100)
            
        Returns:
            Number of courses loaded/updated
        """
        if not courses_data:
            logger.warning("No course data to load")
            return 0
        
        total_loaded = 0
        
        for i in range(0, len(courses_data), batch_size):
            batch = courses_data[i:i + batch_size]
            
            try:
                values_list = []
                for course_dict in batch:
                    values_list.append({
                        'course_id': course_dict['course_id'],
                        'course_name': course_dict['course_name'],
                        'location': course_dict.get('location'),
                        'latitude': course_dict.get('latitude'),
                        'longitude': course_dict.get('longitude'),
                        'par': course_dict.get('par'),
                    })
                
                stmt = insert(Course).values(values_list)
                stmt = stmt.on_conflict_do_update(
                    index_elements=['course_id'],
                    set_={
                        'course_name': stmt.excluded.course_name,
                        'location': stmt.excluded.location,
                        'latitude': stmt.excluded.latitude,
                        'longitude': stmt.excluded.longitude,
                        'par': stmt.excluded.par,
                    }
                )
                
                self.session.execute(stmt)
                self.session.commit()
                
                total_loaded += len(values_list)
                logger.debug(f"Loaded batch {i//batch_size + 1}: {len(values_list)} courses")
                
            except Exception as e:
                self.session.rollback()
                logger.error(f"Failed to load batch {i//batch_size + 1}: {e}")
                raise
        
        logger.info(f"✓ Loaded/updated {total_loaded} courses")
        return total_loaded


class TournamentLoader:
    """Load tournament data into database."""
    
    def __init__(self, session: Optional[Session] = None):
        """Initialize loader with database session."""
        self.session = session or Session()
    
    def ensure_tournament_exists(self, event_id: str, event_name: Optional[str] = None, tour: Optional[str] = None, year: Optional[int] = None):
        """Ensure a tournament record exists for the given event_id."""
        values = {
            'event_id': event_id,
            'event_name': event_name or f"Tournament {event_id}",
        }
        if tour:
            values['tour'] = tour
        if year:
            values['calendar_year'] = year
            
        stmt = insert(Tournament).values(values)
        stmt = stmt.on_conflict_do_update(
            index_elements=['event_id'],
            set_={
                'event_name': stmt.excluded.event_name,
                'tour': stmt.excluded.tour if tour else Tournament.tour,
                'calendar_year': stmt.excluded.calendar_year if year else Tournament.calendar_year,
            }
        )
        try:
            self.session.execute(stmt)
            self.session.commit()
        except Exception as e:
            self.session.rollback()
            logger.warning(f"Failed to ensure tournament {event_id} exists: {e}")

    def load_tournaments(self, tournaments_data: List[Dict[str, Any]], batch_size: int = 50) -> int:
        """
        Load tournaments into database with upsert logic.
        
        Args:
            tournaments_data: List of tournament dictionaries from API
            batch_size: Number of records to insert per batch (default: 100)
            
        Returns:
            Number of tournaments loaded/updated
        """
        if not tournaments_data:
            logger.warning("No tournament data to load")
            return 0
        
        total_loaded = 0
        
        for i in range(0, len(tournaments_data), batch_size):
            batch = tournaments_data[i:i + batch_size]
            
            try:
                values_list = []
                for tournament_dict in batch:
                    values_list.append({
                        'event_id': tournament_dict['event_id'],
                        'event_name': tournament_dict['event_name'],
                        'calendar_year': tournament_dict['calendar_year'],
                        'tour': tournament_dict['tour'],
                        'course_id': tournament_dict.get('course_id'),
                        'start_date': tournament_dict.get('start_date'),
                        'end_date': tournament_dict.get('end_date'),
                    })
                
                stmt = insert(Tournament).values(values_list)
                stmt = stmt.on_conflict_do_update(
                    index_elements=['event_id'],
                    set_={
                        'event_name': stmt.excluded.event_name,
                        'calendar_year': stmt.excluded.calendar_year,
                        'tour': stmt.excluded.tour,
                        'course_id': stmt.excluded.course_id,
                        'start_date': stmt.excluded.start_date,
                        'end_date': stmt.excluded.end_date,
                    }
                )
                
                self.session.execute(stmt)
                self.session.commit()
                
                total_loaded += len(values_list)
                logger.debug(f"Loaded batch {i//batch_size + 1}: {len(values_list)} tournaments")
                
            except Exception as e:
                self.session.rollback()
                logger.error(f"Failed to load batch {i//batch_size + 1}: {e}")
                raise
        
        logger.info(f"✓ Loaded/updated {total_loaded} tournaments")
        return total_loaded
