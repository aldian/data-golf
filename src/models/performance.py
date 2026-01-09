"""Performance data models: Rounds, StrokesGained, TraditionalStats."""
from sqlalchemy import Column, Integer, String, BigInteger, DECIMAL, ForeignKey, TIMESTAMP, CheckConstraint, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from src.models.base import Base


class Round(Base):
    """Round-level scoring data."""
    
    __tablename__ = "rounds"
    __table_args__ = (
        UniqueConstraint('dg_id', 'event_id', 'round_num', name='uq_player_event_round'),
        CheckConstraint('round_num >= 1 AND round_num <= 4', name='ck_round_num'),
    )
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    dg_id = Column(Integer, ForeignKey("players.dg_id"), nullable=False, index=True)
    event_id = Column(String(50), ForeignKey("tournaments.event_id"), nullable=False, index=True)
    round_num = Column(Integer, nullable=False)
    course_num = Column(Integer)
    round_score = Column(Integer)
    total_score = Column(Integer)
    finish_position = Column(String(20))
    tee_time = Column(TIMESTAMP)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    # Relationships
    player = relationship("Player", back_populates="rounds")
    tournament = relationship("Tournament", back_populates="rounds")
    strokes_gained = relationship("StrokesGained", back_populates="round", uselist=False, cascade="all, delete-orphan")
    traditional_stats = relationship("TraditionalStats", back_populates="round", uselist=False, cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Round(id={self.id}, player={self.dg_id}, event={self.event_id}, round={self.round_num})>"


class StrokesGained(Base):
    """Strokes-gained statistics per round."""
    
    __tablename__ = "strokes_gained"
    
    round_id = Column(BigInteger, ForeignKey("rounds.id", ondelete="CASCADE"), primary_key=True)
    sg_ott = Column(DECIMAL(5, 2))
    sg_app = Column(DECIMAL(5, 2))
    sg_arg = Column(DECIMAL(5, 2))
    sg_putt = Column(DECIMAL(5, 2))
    sg_total = Column(DECIMAL(5, 2))
    sg_bs = Column(DECIMAL(5, 2))
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    # Relationships
    round = relationship("Round", back_populates="strokes_gained")
    
    def __repr__(self):
        return f"<StrokesGained(round_id={self.round_id}, total={self.sg_total})>"


class TraditionalStats(Base):
    """Traditional golf statistics per round."""
    
    __tablename__ = "traditional_stats"
    
    round_id = Column(BigInteger, ForeignKey("rounds.id", ondelete="CASCADE"), primary_key=True)
    driving_dist = Column(DECIMAL(5, 1))
    driving_acc = Column(DECIMAL(5, 2))
    gir = Column(DECIMAL(5, 2))
    scrambling = Column(DECIMAL(5, 2))
    putts_per_round = Column(Integer)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    # Relationships
    round = relationship("Round", back_populates="traditional_stats")
    
    def __repr__(self):
        return f"<TraditionalStats(round_id={self.round_id})>"
