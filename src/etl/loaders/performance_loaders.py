"""Loaders for performance data models: Rounds and Stats."""
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy import select

from src.models import (
    Round,
    StrokesGained, 
    TraditionalStats,
    Session as DefaultSession
)
from src.utils.logger import setup_logger
from src.config import settings

logger = setup_logger("etl.loaders.performance", settings.log_level)

class PerformanceLoader:
    """Load round-level performance data into database."""
    
    def __init__(self, session: Optional[Session] = None):
        """Initialize loader with database session."""
        self.session = session or DefaultSession()
        
    def load_performance_data(self, rounds_data: List[Dict[str, Any]], event_id: str, batch_size: int = 50) -> int:
        """
        Load rounds and associated statistics into database.
        """
        if not rounds_data:
            logger.warning(f"No performance data to load for event {event_id}")
            return 0
            
        # Ensure tournament exists
        from src.etl.loaders.core_loaders import TournamentLoader
        TournamentLoader(self.session).ensure_tournament_exists(event_id)
        
        # Ensure players exist
        try:
            from src.models import Player
            player_values = []
            for r in rounds_data:
                player_values.append({
                    'dg_id': r['dg_id'],
                    'player_name': r.get('player_name'),
                })
            p_stmt = insert(Player).values(player_values)
            p_stmt = p_stmt.on_conflict_do_nothing(index_elements=['dg_id'])
            self.session.execute(p_stmt)
            self.session.commit()
        except Exception as e:
            self.session.rollback()
            logger.warning(f"Failed to ensure players exist for performance: {e}")

        total_loaded = 0
        
        # Process in batches
        for i in range(0, len(rounds_data), batch_size):
            batch = rounds_data[i:i + batch_size]
            
            try:
                # 1. UPSERT Rounds and get their IDs
                round_values = []
                for r in batch:
                    round_values.append({
                        'dg_id': r['dg_id'],
                        'event_id': event_id,
                        'round_num': r['round_num'],
                        'course_num': r.get('course_num'),
                        'round_score': r.get('round_score'),
                        'total_score': r.get('total_score'),
                        'finish_position': r.get('finish_position'),
                        'tee_time': r.get('tee_time'),
                    })
                
                # Use individual inserts for simplicity to get IDs, 
                # or bulk with RETURNING
                # Since psycopg2/SQLAlchemy handle returning for multi-row inserts on PG, we can use it.
                
                stmt = insert(Round).values(round_values)
                stmt = stmt.on_conflict_do_update(
                    index_elements=['dg_id', 'event_id', 'round_num'],
                    set_={
                        'course_num': stmt.excluded.course_num,
                        'round_score': stmt.excluded.round_score,
                        'total_score': stmt.excluded.total_score,
                        'finish_position': stmt.excluded.finish_position,
                        'tee_time': stmt.excluded.tee_time,
                    }
                ).returning(Round.id, Round.dg_id, Round.round_num)
                
                result = self.session.execute(stmt)
                round_id_map = {(row.dg_id, row.round_num): row.id for row in result}
                
                # 2. Prepare Stats data
                sg_values = []
                trad_values = []
                
                for r in batch:
                    round_id = round_id_map.get((r['dg_id'], r['round_num']))
                    if not round_id:
                        continue
                        
                    # Strokes Gained
                    if any(r.get(k) is not None for k in ['sg_ott', 'sg_app', 'sg_arg', 'sg_putt', 'sg_total']):
                        sg_values.append({
                            'round_id': round_id,
                            'sg_ott': r.get('sg_ott'),
                            'sg_app': r.get('sg_app'),
                            'sg_arg': r.get('sg_arg'),
                            'sg_putt': r.get('sg_putt'),
                            'sg_total': r.get('sg_total'),
                            'sg_bs': r.get('sg_bs'),
                        })
                        
                    # Traditional Stats
                    if any(r.get(k) is not None for k in ['driving_dist', 'driving_acc', 'gir', 'scrambling', 'putts_per_round']):
                        trad_values.append({
                            'round_id': round_id,
                            'driving_dist': r.get('driving_dist'),
                            'driving_acc': r.get('driving_acc'),
                            'gir': r.get('gir'),
                            'scrambling': r.get('scrambling'),
                            'putts_per_round': r.get('putts_per_round'),
                        })
                
                # 3. UPSERT Stats
                if sg_values:
                    sg_stmt = insert(StrokesGained).values(sg_values)
                    sg_stmt = sg_stmt.on_conflict_do_update(
                        index_elements=['round_id'],
                        set_={
                            'sg_ott': sg_stmt.excluded.sg_ott,
                            'sg_app': sg_stmt.excluded.sg_app,
                            'sg_arg': sg_stmt.excluded.sg_arg,
                            'sg_putt': sg_stmt.excluded.sg_putt,
                            'sg_total': sg_stmt.excluded.sg_total,
                            'sg_bs': sg_stmt.excluded.sg_bs,
                        }
                    )
                    self.session.execute(sg_stmt)
                    
                if trad_values:
                    trad_stmt = insert(TraditionalStats).values(trad_values)
                    trad_stmt = trad_stmt.on_conflict_do_update(
                        index_elements=['round_id'],
                        set_={
                            'driving_dist': trad_stmt.excluded.driving_dist,
                            'driving_acc': trad_stmt.excluded.driving_acc,
                            'gir': trad_stmt.excluded.gir,
                            'scrambling': trad_stmt.excluded.scrambling,
                            'putts_per_round': trad_stmt.excluded.putts_per_round,
                        }
                    )
                    self.session.execute(trad_stmt)
                
                self.session.commit()
                total_loaded += len(batch)
                
            except Exception as e:
                self.session.rollback()
                logger.error(f"Failed to load performance batch {i//batch_size + 1}: {e}")
                raise
                
        logger.info(f"✓ Loaded/updated {total_loaded} rounds and stats for event {event_id}")
        return total_loaded
