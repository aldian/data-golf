"""Initialize database and create all tables."""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models import init_db, Base, engine
from src.utils.logger import setup_logger

logger = setup_logger("init_db", "INFO")


def main():
    """Initialize database by creating all tables."""
    logger.info("Initializing database...")
    logger.info(f"Database URL: {engine.url}")
    
    try:
        # Create all tables
        init_db()
        
        # List created tables
        logger.info("Successfully created tables:")
        for table_name in Base.metadata.tables.keys():
            logger.info(f"  - {table_name}")
        
        logger.info(f"\nTotal tables created: {len(Base.metadata.tables)}")
        logger.info("✓ Database initialization complete!")
        
    except Exception as e:
        logger.error(f"✗ Database initialization failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
