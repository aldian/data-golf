"""Loaders for betting and DFS data models."""
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
import json

from src.models import (
    Odds, 
    MatchupOdds, 
    DFSData, 
    Session as DefaultSession
)
from src.utils.logger import setup_logger
from src.config import settings

logger = setup_logger("etl.loaders.betting", settings.log_level)

class BettingLoader:
    """Load betting and DFS data into database."""
    
    def __init__(self, session: Optional[Session] = None):
        """Initialize loader with database session."""
        self.session = session or DefaultSession()
        
    def load_outright_odds(self, odds_data: List[Dict[str, Any]], event_id: str, market_type: str, sportsbook: str, batch_size: int = 100) -> int:
        """
        Load historical outright odds into database.
        
        Args:
            odds_data: List of odds dictionaries from API
            event_id: Tournament event ID
            market_type: 'win', 'top_5', etc.
            sportsbook: Name of the sportsbook
            batch_size: Batch size
            
        Returns:
            Number of odds records loaded
        """
        if not odds_data:
            logger.warning(f"No {market_type} odds data to load for event {event_id}")
            return 0

        # Ensure players exist
        try:
            from src.models import Player
            player_values = [{'dg_id': o['dg_id'], 'player_name': o.get('player_name')} for o in odds_data]
            p_stmt = insert(Player).values(player_values).on_conflict_do_nothing(index_elements=['dg_id'])
            self.session.execute(p_stmt)
            self.session.commit()
        except Exception as e:
            self.session.rollback()
            logger.warning(f"Failed to ensure players exist for outright odds: {e}")
            
        total_loaded = 0
        
        for i in range(0, len(odds_data), batch_size):
            batch = odds_data[i:i + batch_size]
            
            try:
                values_list = []
                for o in batch:
                    values_list.append({
                        'event_id': event_id,
                        'dg_id': o['dg_id'],
                        'market_type': market_type,
                        'sportsbook': sportsbook,
                        'opening_odds': o.get('open_odds'),
                        'closing_odds': o.get('close_odds'),
                        'odds_format': o.get('odds_format', 'decimal'),
                        'odds_timestamp': o.get('close_time') or o.get('timestamp'),
                    })
                
                stmt = insert(Odds).values(values_list)
                # No unique constraint in schema besides PK, but we'll do nothing on conflict if we add one later
                # For now, just insert
                self.session.execute(stmt)
                self.session.commit()
                total_loaded += len(values_list)
                
            except Exception as e:
                self.session.rollback()
                logger.error(f"Failed to load outright odds batch {i//batch_size + 1}: {e}")
                raise
                
        logger.info(f"✓ Loaded {total_loaded} {market_type} odds from {sportsbook} for event {event_id}")
        return total_loaded

    def load_matchup_odds(self, matchups_data: List[Dict[str, Any]], event_id: str, sportsbook: str, batch_size: int = 100) -> int:
        """
        Load historical matchup odds into database.
        
        Args:
            matchups_data: List of matchup dictionaries
            event_id: Tournament event ID
            sportsbook: Name of the sportsbook
            batch_size: Batch size
            
        Returns:
            Number of matchups loaded
        """
        if not matchups_data:
            logger.warning(f"No matchup odds data to load for event {event_id}")
            return 0
            
        total_loaded = 0
        
        for i in range(0, len(matchups_data), batch_size):
            batch = matchups_data[i:i + batch_size]
            
            try:
                values_list = []
                for m in batch:
                    # Determine matchup type and players from historical format
                    m_type = '3ball' if '3-ball' in str(m.get('bet_type', '')).lower() else 'h2h'
                    
                    players = []
                    opening = []
                    closing = []
                    
                    # Extract players p1, p2, p3
                    for p_num in range(1, 4):
                        dg_id = m.get(f'p{p_num}_dg_id')
                        if dg_id:
                            players.append({
                                'dg_id': dg_id,
                                'player_name': m.get(f'p{p_num}_player_name'),
                                'outcome': m.get(f'p{p_num}_outcome'),
                                'outcome_text': m.get(f'p{p_num}_outcome_text')
                            })
                            opening.append(m.get(f'p{p_num}_open'))
                            closing.append(m.get(f'p{p_num}_close'))
                    
                    values_list.append({
                        'event_id': event_id,
                        'matchup_id': str(m.get('matchup_id', f"{event_id}_{m.get('p1_dg_id')}_{m.get('p2_dg_id')}")),
                        'matchup_type': m_type,
                        'players': players, # JSONB
                        'sportsbook': sportsbook,
                        'opening_odds': opening, # JSONB
                        'closing_odds': closing, # JSONB
                        'round_num': m.get('round'),
                        'odds_timestamp': m.get('close_time') or m.get('timestamp'),
                    })
                
                stmt = insert(MatchupOdds).values(values_list)
                self.session.execute(stmt)
                self.session.commit()
                total_loaded += len(values_list)
                
            except Exception as e:
                self.session.rollback()
                logger.error(f"Failed to load matchup odds batch {i//batch_size + 1}: {e}")
                raise
                
        logger.info(f"✓ Loaded {total_loaded} {sportsbook} matchups for event {event_id}")
        return total_loaded

    def load_dfs_data(self, data: Dict[str, Any], batch_size: int = 100) -> int:
        """
        Load historical DFS data into database.
        
        Args:
            data: API response dictionary containing dfs_points and metadata
            batch_size: Batch size
            
        Returns:
            Number of DFS records loaded
        """
        event_id = str(data.get('event_id'))
        site = str(data.get('site', '')).lower()
        records = data.get('dfs_points', [])
        event_name = data.get('event_name')
        
        if not records:
            logger.warning(f"No DFS data to load for event {event_id}")
            return 0
            
        # Ensure tournament exists
        from src.etl.loaders.core_loaders import TournamentLoader
        TournamentLoader(self.session).ensure_tournament_exists(
            event_id, 
            event_name,
            tour=data.get('tour'),
            year=data.get('year')
        )
        
        # Ensure players exist (bulk check/insert)
        try:
            from src.models import Player
            player_values = []
            for r in records:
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
            logger.warning(f"Failed to ensure players exist for DFS: {e}")

        total_loaded = 0
        
        for i in range(0, len(records), batch_size):
            batch = records[i:i + batch_size]
            
            try:
                values_list = []
                for d in batch:
                    val = {
                        'dg_id': d['dg_id'],
                        'event_id': event_id,
                        'finish_position': d.get('fin_text'),
                    }
                    
                    if 'draftkings' in site:
                        val['dk_salary'] = d.get('salary')
                        val['dk_points'] = d.get('total_pts')
                        val['dk_ownership'] = d.get('ownership')
                    elif 'fanduel' in site:
                        val['fd_salary'] = d.get('salary')
                        val['fd_points'] = d.get('total_pts')
                        val['fd_ownership'] = d.get('ownership')
                        
                    values_list.append(val)
                
                stmt = insert(DFSData).values(values_list)
                
                # Build update set based on what we have
                update_set = {
                    'finish_position': stmt.excluded.finish_position,
                }
                if 'draftkings' in site:
                    update_set.update({
                        'dk_salary': stmt.excluded.dk_salary,
                        'dk_points': stmt.excluded.dk_points,
                        'dk_ownership': stmt.excluded.dk_ownership,
                    })
                elif 'fanduel' in site:
                    update_set.update({
                        'fd_salary': stmt.excluded.fd_salary,
                        'fd_points': stmt.excluded.fd_points,
                        'fd_ownership': stmt.excluded.fd_ownership,
                    })

                stmt = stmt.on_conflict_do_update(
                    index_elements=['dg_id', 'event_id'],
                    set_=update_set
                )
                
                self.session.execute(stmt)
                self.session.commit()
                total_loaded += len(values_list)
                
            except Exception as e:
                self.session.rollback()
                logger.error(f"Failed to load DFS data batch {i//batch_size + 1}: {e}")
                raise
                
        logger.info(f"✓ Loaded {total_loaded} {site} DFS records for event {event_id}")
        return total_loaded
