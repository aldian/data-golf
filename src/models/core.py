"""Core entity models: Players, Courses, Tournaments."""
from sqlalchemy import Column, Integer, String, Boolean, Date, DECIMAL, ForeignKey, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from src.models.base import Base


class Player(Base):
    """Player master data."""
    
    __tablename__ = "players"
    
    dg_id = Column(Integer, primary_key=True, autoincrement=False)
    player_name = Column(String(255), nullable=False, index=True)
    country = Column(String(100), index=True)
    country_code = Column(String(10))  # Some codes are longer than 3 chars
    amateur = Column(Boolean, default=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    rounds = relationship("Round", back_populates="player", cascade="all, delete-orphan")
    rankings = relationship("Ranking", back_populates="player", cascade="all, delete-orphan")
    predictions = relationship("Prediction", back_populates="player", cascade="all, delete-orphan")
    skills = relationship("PlayerSkill", back_populates="player", cascade="all, delete-orphan")
    dfs_data = relationship("DFSData", back_populates="player", cascade="all, delete-orphan")
    odds = relationship("Odds", back_populates="player", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Player(dg_id={self.dg_id}, name='{self.player_name}')>"


class Course(Base):
    """Golf course information."""
    
    __tablename__ = "courses"
    
    course_id = Column(String(50), primary_key=True, autoincrement=False)
    course_name = Column(String(255), nullable=False, index=True)
    location = Column(String(255), index=True)
    latitude = Column(DECIMAL(10, 8))
    longitude = Column(DECIMAL(11, 8))
    par = Column(Integer)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    tournaments = relationship("Tournament", back_populates="course")
    
    def __repr__(self):
        return f"<Course(id={self.course_id}, name='{self.course_name}')>"


class Tournament(Base):
    """Tournament/event information."""
    
    __tablename__ = "tournaments"
    
    event_id = Column(String(50), primary_key=True, autoincrement=False)
    event_name = Column(String(255), nullable=False)
    calendar_year = Column(Integer, nullable=True, index=True)
    tour = Column(String(50), nullable=True, index=True)
    course_id = Column(String(50), ForeignKey("courses.course_id"))
    start_date = Column(Date, index=True)
    end_date = Column(Date, index=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    course = relationship("Course", back_populates="tournaments")
    rounds = relationship("Round", back_populates="tournament", cascade="all, delete-orphan")
    predictions = relationship("Prediction", back_populates="tournament", cascade="all, delete-orphan")
    skills = relationship("PlayerSkill", back_populates="tournament")
    odds = relationship("Odds", back_populates="tournament", cascade="all, delete-orphan")
    matchup_odds = relationship("MatchupOdds", back_populates="tournament", cascade="all, delete-orphan")
    dfs_data = relationship("DFSData", back_populates="tournament", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Tournament(id={self.event_id}, name='{self.event_name}', year={self.calendar_year})>"
