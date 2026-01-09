"""Loaders for prediction and ranking models."""
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
from datetime import datetime

from src.models import (
    Ranking, 
    Prediction, 
    PlayerSkill, 
    Session as DefaultSession
)
from src.utils.logger import setup_logger
from src.config import settings

logger = setup_logger("etl.loaders.predictions", settings.log_level)

class RankingLoader:
    """Load ranking data into database."""
    
    def __init__(self, session: Optional[Session] = None):
        """Initialize loader with database session."""
        self.session = session or DefaultSession()
        
    def load_rankings(self, rankings_data: List[Dict[str, Any]], ranking_date: datetime, batch_size: int = 100) -> int:
        """
        Load rankings into database with upsert logic.
        
        Args:
            rankings_data: List of ranking dictionaries
            ranking_date: Date for these rankings
            batch_size: Number of records to insert per batch
            
        Returns:
            Number of rankings loaded/updated
        """
        if not rankings_data:
            logger.warning("No ranking data to load")
            return 0
            
        # Ensure players exist
        try:
            player_values = []
            for r in rankings_data:
                player_values.append({
                    'dg_id': r['dg_id'],
                    'player_name': r.get('player_name'),
                    'country': r.get('country'),
                    'amateur': bool(r.get('am', 0)),
                })
            
            from src.models import Player
            stmt = insert(Player).values(player_values)
            stmt = stmt.on_conflict_do_nothing(index_elements=['dg_id'])
            self.session.execute(stmt)
            self.session.commit()
        except Exception as e:
            self.session.rollback()
            logger.warning(f"Failed to ensure players exist for rankings: {e}")
            
        total_loaded = 0
        
        for i in range(0, len(rankings_data), batch_size):
            batch = rankings_data[i:i + batch_size]
            
            try:
                values_list = []
                for rank_dict in batch:
                    values_list.append({
                        'dg_id': rank_dict['dg_id'],
                        'dg_rank': rank_dict['datagolf_rank'],
                        'dg_skill_estimate': rank_dict.get('dg_skill_estimate'),
                        'owgr_rank': rank_dict.get('owgr_rank'),
                        'primary_tour': rank_dict.get('primary_tour'),
                        'ranking_date': ranking_date.date(),
                    })
                
                stmt = insert(Ranking).values(values_list)
                stmt = stmt.on_conflict_do_update(
                    index_elements=['dg_id', 'ranking_date'],
                    set_={
                        'dg_rank': stmt.excluded.dg_rank,
                        'dg_skill_estimate': stmt.excluded.dg_skill_estimate,
                        'owgr_rank': stmt.excluded.owgr_rank,
                        'primary_tour': stmt.excluded.primary_tour,
                    }
                )
                
                self.session.execute(stmt)
                self.session.commit()
                
                total_loaded += len(values_list)
                logger.debug(f"Loaded batch {i//batch_size + 1}: {len(values_list)} rankings")
                
            except Exception as e:
                self.session.rollback()
                logger.error(f"Failed to load batch {i//batch_size + 1}: {e}")
                raise
                
        logger.info(f"✓ Loaded/updated {total_loaded} rankings for {ranking_date.date()}")
        return total_loaded

class PredictionLoader:
    """Load prediction data into database."""
    
    def __init__(self, session: Optional[Session] = None):
        """Initialize loader with database session."""
        self.session = session or DefaultSession()
        
    def load_predictions(
        self, 
        predictions_data: List[Dict[str, Any]], 
        event_id: str, 
        prediction_type: str, 
        prediction_time: datetime,
        batch_size: int = 100
    ) -> int:
        """
        Load predictions into database with upsert logic.
        """
        if not predictions_data:
            logger.warning(f"No {prediction_type} prediction data to load for event {event_id}")
            return 0
            
        # Ensure tournament exists
        from src.etl.loaders.core_loaders import TournamentLoader
        TournamentLoader(self.session).ensure_tournament_exists(event_id)
        
        # Ensure players exist
        try:
            from src.models import Player
            player_values = []
            for r in predictions_data:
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
            logger.warning(f"Failed to ensure players exist for predictions: {e}")

        total_loaded = 0
        
        for i in range(0, len(predictions_data), batch_size):
            batch = predictions_data[i:i + batch_size]
            
            try:
                values_list = []
                for pred_dict in batch:
                    # API uses 'win' in archive, but 'win_prob' in live; handle both
                    values_list.append({
                        'dg_id': pred_dict['dg_id'],
                        'event_id': event_id,
                        'prediction_type': prediction_type,
                        'win_prob': pred_dict.get('win_prob') or pred_dict.get('win'),
                        'top_5_prob': pred_dict.get('top_5_prob') or pred_dict.get('top_5'),
                        'top_10_prob': pred_dict.get('top_10_prob') or pred_dict.get('top_10'),
                        'top_20_prob': pred_dict.get('top_20_prob') or pred_dict.get('top_20'),
                        'make_cut_prob': pred_dict.get('make_cut_prob') or pred_dict.get('make_cut'),
                        'baseline_history_fit': pred_dict.get('baseline_history_fit'),
                        'prediction_time': prediction_time,
                    })
                
                stmt = insert(Prediction).values(values_list)
                stmt = stmt.on_conflict_do_update(
                    constraint='uq_prediction',
                    set_={
                        'win_prob': stmt.excluded.win_prob,
                        'top_5_prob': stmt.excluded.top_5_prob,
                        'top_10_prob': stmt.excluded.top_10_prob,
                        'top_20_prob': stmt.excluded.top_20_prob,
                        'make_cut_prob': stmt.excluded.make_cut_prob,
                        'baseline_history_fit': stmt.excluded.baseline_history_fit,
                    }
                )
                
                self.session.execute(stmt)
                self.session.commit()
                
                total_loaded += len(values_list)
                
            except Exception as e:
                self.session.rollback()
                logger.error(f"Failed to load batch {i//batch_size + 1}: {e}")
                raise
                
        logger.info(f"✓ Loaded/updated {total_loaded} {prediction_type} predictions for event {event_id}")
        return total_loaded

class PlayerSkillLoader:
    """Load player skill ratings and decompositions into database."""
    
    def __init__(self, session: Optional[Session] = None):
        """Initialize loader with database session."""
        self.session = session or DefaultSession()
        
    def load_skills(
        self, 
        skills_data: List[Dict[str, Any]], 
        skill_date: datetime, 
        event_id: Optional[str] = None,
        batch_size: int = 100
    ) -> int:
        """
        Load skill ratings/decompositions into database with upsert logic.
        """
        if not skills_data:
            logger.warning("No skill data to load")
            return 0
            
        # Ensure tournament exists if event_id provided
        if event_id:
            from src.etl.loaders.core_loaders import TournamentLoader
            TournamentLoader(self.session).ensure_tournament_exists(event_id)
            
        # Ensure players exist
        try:
            from src.models import Player
            player_values = []
            for r in skills_data:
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
            logger.warning(f"Failed to ensure players exist for skills: {e}")

        total_loaded = 0
        
        for i in range(0, len(skills_data), batch_size):
            batch = skills_data[i:i + batch_size]
            
            try:
                values_list = []
                for skill_dict in batch:
                    values_list.append({
                        'dg_id': skill_dict['dg_id'],
                        'event_id': event_id,
                        'skill_date': skill_date.date(),
                        'sg_ott': skill_dict.get('sg_ott'),
                        'sg_app': skill_dict.get('sg_app'),
                        'sg_arg': skill_dict.get('sg_arg'),
                        'sg_putt': skill_dict.get('sg_putt'),
                        'sg_total': skill_dict.get('sg_total'),
                    })
                
                stmt = insert(PlayerSkill).values(values_list)
                stmt = stmt.on_conflict_do_update(
                    index_elements=['dg_id', 'event_id', 'skill_date'],
                    set_={
                        'sg_ott': stmt.excluded.sg_ott,
                        'sg_app': stmt.excluded.sg_app,
                        'sg_arg': stmt.excluded.sg_arg,
                        'sg_putt': stmt.excluded.sg_putt,
                        'sg_total': stmt.excluded.sg_total,
                    }
                )
                
                self.session.execute(stmt)
                self.session.commit()
                
                total_loaded += len(values_list)
                
            except Exception as e:
                self.session.rollback()
                logger.error(f"Failed to load batch {i//batch_size + 1}: {e}")
                raise
                
        logger.info(f"✓ Loaded/updated {total_loaded} skill ratings for {skill_date.date()}")
        return total_loaded
