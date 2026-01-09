"""Initial data load script - loads players, courses, and tournaments."""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api.endpoints import GeneralUseAPI
from src.etl.loaders.core_loaders import PlayerLoader, CourseLoader, TournamentLoader
from src.models import Session
from src.utils.logger import setup_logger

logger = setup_logger("initial_load", "INFO")


def extract_courses_from_schedule(schedule_data: dict) -> list:
    """Extract unique courses from schedule data."""
    courses = {}
    
    for event in schedule_data.get('schedule', []):
        course_keys = str(event.get('course_key', '')).split(';')
        course_names = str(event.get('course', '')).split(';')
        
        for i, key in enumerate(course_keys):
            if key and key not in courses:
                courses[key] = {
                    'course_id': key,
                    'course_name': course_names[i] if i < len(course_names) else course_names[0],
                    'location': event.get('location'),
                    'latitude': event.get('latitude'),
                    'longitude': event.get('longitude'),
                    'par': event.get('par'),
                }
    
    return list(courses.values())


def extract_tournaments_from_schedule(schedule_data: dict) -> list:
    """Extract tournaments from schedule data."""
    tournaments = []
    season = schedule_data.get('season')
    
    for event in schedule_data.get('schedule', []):
        # Determine calendar year
        start_date = event.get('start_date')
        calendar_year = season
        if start_date and not calendar_year:
            try:
                calendar_year = int(start_date.split('-')[0])
            except (ValueError, IndexError):
                calendar_year = None
        
        # Take first course_id if multiple
        course_id = str(event.get('course_key', '')).split(';')[0]
        event_id = str(event.get('event_id')) if event.get('event_id') else None
                
        tournaments.append({
            'event_id': event_id,
            'event_name': event.get('event_name'),
            'calendar_year': calendar_year,
            'tour': event.get('tour'),
            'course_id': course_id if course_id else None,
            'start_date': start_date,
            'end_date': event.get('end_date'),
        })
    
    return tournaments


def main():
    """Run initial data load for core entities."""
    logger.info("="*60)
    logger.info("Initial Data Load - Core Entities")
    logger.info("="*60 + "\n")
    
    session = Session()
    
    try:
        # Initialize API client
        api = GeneralUseAPI()
        
        # 1. Load Players
        logger.info("Step 1: Loading players...")
        players_data = api.get_player_list()
        player_loader = PlayerLoader(session)
        player_count = player_loader.load_players(players_data)
        
        # 2. Load Courses and Tournaments from schedule
        logger.info("\nStep 2: Loading tournaments and courses...")
        
        tours = ['pga', 'euro', 'kft', 'liv']
        all_courses = []
        all_tournaments = []
        
        for tour in tours:
            logger.info(f"  Fetching {tour.upper()} tour schedule...")
            schedule = api.get_schedule(tour=tour)
            
            courses = extract_courses_from_schedule(schedule)
            tournaments = extract_tournaments_from_schedule(schedule)
            
            all_courses.extend(courses)
            all_tournaments.extend(tournaments)
            
            logger.info(f"    Found {len(tournaments)} events, {len(courses)} courses")
        
        # Remove duplicates
        unique_courses = {c['course_id']: c for c in all_courses if c.get('course_id')}
        unique_tournaments = {t['event_id']: t for t in all_tournaments if t.get('event_id')}
        
        # Load courses first (tournaments reference courses)
        course_loader = CourseLoader(session)
        course_count = course_loader.load_courses(list(unique_courses.values()))
        
        # Load tournaments
        tournament_loader = TournamentLoader(session)
        tournament_count = tournament_loader.load_tournaments(list(unique_tournaments.values()))
        
        # Summary
        logger.info("\n" + "="*60)
        logger.info("Initial Load Complete!")
        logger.info("="*60)
        logger.info(f"Players loaded: {player_count}")
        logger.info(f"Courses loaded: {course_count}")
        logger.info(f"Tournaments loaded: {tournament_count}")
        logger.info("="*60)
        
    except Exception as e:
        logger.error(f"Initial load failed: {e}")
        session.rollback()
        sys.exit(1)
    finally:
        session.close()


if __name__ == "__main__":
    main()
