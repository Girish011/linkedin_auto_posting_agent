"""Published post models for LinkedIn posts."""

import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, relationship

from src.database.base import Base


class PublishedStatus(enum.Enum):
    """Status of published posts."""
    
    PUBLISHED = "published"  # Successfully published
    FAILED = "failed"  # Failed to publish
    DELETED = "deleted"  # Deleted from LinkedIn


class PublishedPost(Base):
    """Published LinkedIn post."""
    
    __tablename__ = "published_posts"
    
    id = Column(Integer, primary_key=True, index=True)
    draft_id = Column(Integer, ForeignKey("draft_posts.id"), nullable=False, unique=True, index=True)
    linkedin_post_id = Column(String(255), unique=True, nullable=True, index=True)  # LinkedIn URN
    linkedin_post_url = Column(String(500), nullable=True)  # Public URL to the post
    text = Column(Text, nullable=False)  # The published text
    hashtags = Column(String(500), nullable=True)
    published_at = Column(DateTime, nullable=False, index=True)
    status = Column(
        Enum(PublishedStatus),
        default=PublishedStatus.PUBLISHED,
        nullable=False,
        index=True,
    )
    engagement_data = Column(JSON, nullable=True)  # Likes, comments, shares, etc.
    last_engagement_check = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    draft: Mapped["DraftPost"] = relationship("DraftPost", back_populates="published_post")
    
    # Indexes for common queries
    __table_args__ = (
        Index("idx_published_status_date", "status", "published_at"),
        Index("idx_published_linkedin_id", "linkedin_post_id"),
    )
    
    def __repr__(self) -> str:
        return f"<PublishedPost(id={self.id}, linkedin_post_id='{self.linkedin_post_id}', status='{self.status.value}')>"
