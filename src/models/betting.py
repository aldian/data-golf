"""Betting and DFS models: Odds, MatchupOdds, DFSData."""
from sqlalchemy import Column, Integer, String, BigInteger, DECIMAL, ForeignKey, TIMESTAMP, CheckConstraint, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSONB

from src.models.base import Base


class Odds(Base):
    """Historical outright betting odds."""
    
    __tablename__ = "odds"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    event_id = Column(String(50), ForeignKey("tournaments.event_id"), nullable=False, index=True)
    dg_id = Column(Integer, ForeignKey("players.dg_id"), nullable=False, index=True)
    market_type = Column(String(20), nullable=False, index=True)
    sportsbook = Column(String(50), nullable=False, index=True)
    opening_odds = Column(DECIMAL(8, 2))
    closing_odds = Column(DECIMAL(8, 2))
    odds_format = Column(String(20))
    odds_timestamp = Column(TIMESTAMP, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    # Relationships
    tournament = relationship("Tournament", back_populates="odds")
    player = relationship("Player", back_populates="odds")
    
    def __repr__(self):
        return f"<Odds(event={self.event_id}, player={self.dg_id}, market={self.market_type})>"


class MatchupOdds(Base):
    """Matchup and 3-ball betting odds."""
    
    __tablename__ = "matchup_odds"
    __table_args__ = (
        CheckConstraint("matchup_type IN ('h2h', '3ball')", name='ck_matchup_type'),
    )
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    event_id = Column(String(50), ForeignKey("tournaments.event_id"), nullable=False, index=True)
    matchup_id = Column(String(100), nullable=False)
    matchup_type = Column(String(20), nullable=False, index=True)
    players = Column(JSONB, nullable=False)  # Array of player objects
    sportsbook = Column(String(50), nullable=False)
    opening_odds = Column(JSONB)  # Odds for each player
    closing_odds = Column(JSONB)  # Odds for each player
    round_num = Column(Integer)
    odds_timestamp = Column(TIMESTAMP, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    # Relationships
    tournament = relationship("Tournament", back_populates="matchup_odds")
    
    def __repr__(self):
        return f"<MatchupOdds(event={self.event_id}, type={self.matchup_type})>"


class DFSData(Base):
    """DFS (DraftKings, FanDuel) data."""
    
    __tablename__ = "dfs_data"
    __table_args__ = (
        UniqueConstraint('dg_id', 'event_id', name='uq_dfs_player_event'),
    )
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    dg_id = Column(Integer, ForeignKey("players.dg_id"), nullable=False, index=True)
    event_id = Column(String(50), ForeignKey("tournaments.event_id"), nullable=False, index=True)
    dk_salary = Column(Integer)
    dk_points = Column(DECIMAL(6, 2))
    dk_ownership = Column(DECIMAL(5, 2))
    fd_salary = Column(Integer)
    fd_points = Column(DECIMAL(6, 2))
    fd_ownership = Column(DECIMAL(5, 2))
    finish_position = Column(String(20))
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    # Relationships
    player = relationship("Player", back_populates="dfs_data")
    tournament = relationship("Tournament", back_populates="dfs_data")
    
    def __repr__(self):
        return f"<DFSData(player={self.dg_id}, event={self.event_id})>"
