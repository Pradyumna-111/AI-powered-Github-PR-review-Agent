from sqlalchemy import Column, String, Integer, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime, timezone
import uuid

Base = declarative_base()

class Review(Base):
    __tablename__ = 'reviews'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    repo = Column(String(255), nullable=False)
    pr_number = Column(Integer, nullable=False)
    pr_url = Column(String(255), nullable=False)
    status = Column(String(50), nullable=False)
    issues_found = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    suggestions_rel = relationship("Suggestion", back_populates="review", cascade="all, delete")

class Suggestion(Base):
    __tablename__ = 'suggestions'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    review_id = Column(UUID(as_uuid=True), ForeignKey('reviews.id', ondelete='CASCADE'))
    file_path = Column(String, nullable=False)
    line_number = Column(Integer, nullable=True)
    severity = Column(String(50), nullable=False)
    category = Column(String(100), nullable=False)
    message = Column(String, nullable=False)
    suggestion = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    review = relationship("Review", back_populates="suggestions_rel")
