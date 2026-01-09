"""Prediction and ranking models: Rankings, Predictions, PlayerSkills."""
from sqlalchemy import Column, Integer, String, BigInteger, Date, DECIMAL, ForeignKey, TIMESTAMP, CheckConstraint, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from src.models.base import Base


class Ranking(Base):
    """DataGolf rankings over time."""
    
    __tablename__ = "rankings"
    __table_args__ = (
        UniqueConstraint('dg_id', 'ranking_date', name='uq_player_ranking_date'),
    )
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    dg_id = Column(Integer, ForeignKey("players.dg_id"), nullable=False, index=True)
    dg_rank = Column(Integer, nullable=False, index=True)
    dg_skill_estimate = Column(DECIMAL(6, 3))
    owgr_rank = Column(Integer)
    primary_tour = Column(String(50))
    ranking_date = Column(Date, nullable=False, index=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    # Relationships
    player = relationship("Player", back_populates="rankings")
    
    def __repr__(self):
        return f"<Ranking(player={self.dg_id}, rank={self.dg_rank}, date={self.ranking_date})>"


class Prediction(Base):
    """Pre-tournament and live predictions."""
    
    __tablename__ = "predictions"
    __table_args__ = (
        UniqueConstraint('dg_id', 'event_id', 'prediction_type', 'prediction_time', name='uq_prediction'),
        CheckConstraint("prediction_type IN ('pre_tournament', 'live', 'pre_tournament_baseline', 'pre_tournament_baseline_history_fit')", name='ck_prediction_type'),
    )
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    dg_id = Column(Integer, ForeignKey("players.dg_id"), nullable=False, index=True)
    event_id = Column(String(50), ForeignKey("tournaments.event_id"), nullable=False, index=True)
    prediction_type = Column(String(50), nullable=False, index=True)
    win_prob = Column(DECIMAL(6, 4))
    top_5_prob = Column(DECIMAL(6, 4))
    top_10_prob = Column(DECIMAL(6, 4))
    top_20_prob = Column(DECIMAL(6, 4))
    make_cut_prob = Column(DECIMAL(6, 4))
    baseline_history_fit = Column(DECIMAL(6, 4))
    prediction_time = Column(TIMESTAMP, nullable=False, index=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    # Relationships
    player = relationship("Player", back_populates="predictions")
    tournament = relationship("Tournament", back_populates="predictions")
    
    def __repr__(self):
        return f"<Prediction(player={self.dg_id}, event={self.event_id}, type={self.prediction_type})>"


class PlayerSkill(Base):
    """Player skill decompositions over time."""
    
    __tablename__ = "player_skills"
    __table_args__ = (
        UniqueConstraint('dg_id', 'event_id', 'skill_date', name='uq_player_skill'),
    )
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    dg_id = Column(Integer, ForeignKey("players.dg_id"), nullable=False, index=True)
    event_id = Column(String(50), ForeignKey("tournaments.event_id"))
    sg_ott = Column(DECIMAL(5, 2))
    sg_app = Column(DECIMAL(5, 2))
    sg_arg = Column(DECIMAL(5, 2))
    sg_putt = Column(DECIMAL(5, 2))
    sg_total = Column(DECIMAL(5, 2))
    skill_date = Column(Date, nullable=False, index=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    # Relationships
    player = relationship("Player", back_populates="skills")
    tournament = relationship("Tournament", back_populates="skills")
    
    def __repr__(self):
        return f"<PlayerSkill(player={self.dg_id}, date={self.skill_date})>"
