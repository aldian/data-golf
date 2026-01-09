import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api.endpoints import GeneralUseAPI
from src.utils.logger import setup_logger

logger = setup_logger("debug_multi_course", "INFO")

def main():
    api = GeneralUseAPI()
    for tour in ['pga', 'euro', 'kft', 'liv']:
        logger.info(f"Checking {tour}...")
        schedule = api.get_schedule(tour='pga')
        for event in schedule.get('schedule', []):
            course_key = event.get('course_key')
            if course_key and ';' in course_key:
                logger.info(f"Multi-course event: {event['event_name']}")
                logger.info(f"  course_key: {course_key}")
                logger.info(f"  course: {event.get('course')}")
                # Just show one and break
                return

if __name__ == "__main__":
    main()
