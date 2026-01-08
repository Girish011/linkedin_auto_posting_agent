"""Draft post models for generated LinkedIn posts."""

import enum
from datetime import datetime
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, relationship

from src.database.base import Base


class DraftStatus(enum.Enum):
    """Status of draft posts."""
    
    PENDING = "pending"  # Awaiting approval
    APPROVED = "approved"  # Approved, ready to publish
    REJECTED = "rejected"  # Rejected by user
    SCHEDULED = "scheduled"  # Approved and scheduled for publishing
    PUBLISHING = "publishing"  # Currently being published
    PUBLISHED = "published"  # Successfully published
    FAILED = "failed"  # Failed to publish


class DraftPost(Base):
    """Draft LinkedIn post generated from content."""
    
    __tablename__ = "draft_posts"
    
    id = Column(Integer, primary_key=True, index=True)
    content_id = Column(Integer, ForeignKey("discovered_content.id"), nullable=False, index=True)
    text = Column(Text, nullable=False)  # The actual post text
    hashtags = Column(String(500), nullable=True)  # Comma-separated hashtags
    scheduled_time = Column(DateTime, nullable=True, index=True)  # When to publish
    status = Column(
        Enum(DraftStatus),
        default=DraftStatus.PENDING,
        nullable=False,
        index=True,
    )
    relevance_score = Column(
        Float, nullable=True
    )  # Relevance score from content analysis
    generation_metadata = Column(JSON, nullable=True)  # LLM generation metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    approved_at = Column(DateTime, nullable=True)
    rejected_at = Column(DateTime, nullable=True)
    
    # Relationships
    content: Mapped["DiscoveredContent"] = relationship(
        "DiscoveredContent",
        back_populates="drafts",
    )
    feedback: Mapped[List["ApprovalFeedback"]] = relationship(
        "ApprovalFeedback",
        back_populates="draft",
        cascade="all, delete-orphan",
    )
    published_post: Mapped[Optional["PublishedPost"]] = relationship(
        "PublishedPost",
        back_populates="draft",
        uselist=False,
        cascade="all, delete-orphan",
    )
    
    # Indexes for common queries
    __table_args__ = (
        Index("idx_draft_status_created", "status", "created_at"),
        Index("idx_draft_scheduled_time", "scheduled_time"),
        Index("idx_draft_content_status", "content_id", "status"),
    )
    
    def __repr__(self) -> str:
        return f"<DraftPost(id={self.id}, status='{self.status.value}', content_id={self.content_id})>"


class ApprovalFeedback(Base):
    """Feedback provided when approving or rejecting drafts."""
    
    __tablename__ = "approval_feedback"
    
    id = Column(Integer, primary_key=True, index=True)
    draft_id = Column(Integer, ForeignKey("draft_posts.id"), nullable=False, index=True)
    action = Column(String(20), nullable=False)  # "approve", "reject", "edit"
    feedback_text = Column(Text, nullable=True)  # User feedback
    rating = Column(Integer, nullable=True)  # 1-5 star rating
    feedback_categories = Column(JSON, nullable=True)  # Structured feedback
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    draft: Mapped["DraftPost"] = relationship("DraftPost", back_populates="feedback")
    
    def __repr__(self) -> str:
        return f"<ApprovalFeedback(id={self.id}, draft_id={self.draft_id}, action='{self.action}')>"
