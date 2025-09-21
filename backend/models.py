# models.py

from sqlalchemy import Column, Integer, Text, DateTime, String
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()

class ResumeScore(Base):
    __tablename__ = 'resume_scores'

    id = Column(Integer, primary_key=True)
    resume_text = Column(Text, nullable=False)
    job_description = Column(Text, nullable=False)
    jd_keywords = Column(Text)  # Optional: comma-separated keywords
    score = Column(Integer, nullable=False)  # Store percentage score (e.g., 85)
    match_type = Column(String(50))  # e.g., 'hard', 'semantic', 'hybrid'
    timestamp = Column(DateTime, default=datetime.utcnow)
