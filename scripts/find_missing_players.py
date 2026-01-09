import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api.endpoints import ModelPredictionsAPI
from src.models import Session, Player
from src.utils.logger import setup_logger

logger = setup_logger("find_missing_players", "INFO")

def main():
    session = Session()
    api = ModelPredictionsAPI()
    data = api.get_rankings()
    rankings = data.get('rankings', [])
    
    missing = []
    for r in rankings:
        exists = session.query(Player).filter_by(dg_id=r['dg_id']).first()
        if not exists:
            missing.append(r)
            
    logger.info(f"Found {len(missing)} players in rankings that are missing from players table")
    if missing:
        for m in missing[:5]:
            logger.info(f"  Missing: {m['player_name']} (dg_id: {m['dg_id']})")
            
    session.close()

if __name__ == "__main__":
    main()
