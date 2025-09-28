# models.py
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
import datetime
from database import Base
from sqlalchemy.ext.declarative import declarative_base


Base = declarative_base()

class MoodQuote(Base):
    __tablename__ = "mood_quotes"

    id = Column(Integer, primary_key=True, index=True)
    mood = Column(String, index=True)
    quote = Column(String)
    author = Column(String)

class Mood(Base):
    __tablename__ = "moods"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(64), unique=True, nullable=False)
    keywords = Column(JSON, nullable=False)   # stored as JSON list
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    quotes = relationship("Quote", back_populates="mood")

class Quote(Base):
    __tablename__ = "quotes"
    id = Column(Integer, primary_key=True, index=True)
    quote = Column(Text, nullable=False)
    author = Column(String(200), nullable=True)
    mood_id = Column(Integer, ForeignKey("moods.id", ondelete="SET NULL"), nullable=True)
    source = Column(String(100), default="zenquotes")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    mood = relationship("Mood", back_populates="quotes")
