"""Content models for discovered content and sources."""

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
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database.base import Base


class ContentStatus(enum.Enum):
    """Status of content in the discovery and analysis pipeline."""
    
    DISCOVERED = "discovered"
    ANALYZING = "analyzing"
    ANALYZED = "analyzed"
    GENERATING = "generating"
    GENERATED = "generated"
    FAILED = "failed"
    SKIPPED = "skipped"  # Content that was filtered out


class ContentSource(Base):
    """Source of content (ArXiv, Hacker News, etc.)."""
    
    __tablename__ = "content_sources"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    type = Column(String(50), nullable=False, index=True)  # arxiv, hackernews, blog, etc.
    url = Column(String(500), nullable=False)
    last_checked = Column(DateTime, nullable=True)
    active = Column(Boolean, default=True, nullable=False, index=True)
    config = Column(JSON, nullable=True)  # Source-specific configuration
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    discovered_content: Mapped[List["DiscoveredContent"]] = relationship(
        "DiscoveredContent",
        back_populates="source",
        cascade="all, delete-orphan",
    )
    
    def __repr__(self) -> str:
        return f"<ContentSource(id={self.id}, name='{self.name}', type='{self.type}')>"


class DiscoveredContent(Base):
    """Content discovered from various sources."""
    
    __tablename__ = "discovered_content"
    
    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("content_sources.id"), nullable=False, index=True)
    title = Column(String(500), nullable=False, index=True)
    url = Column(String(1000), unique=True, nullable=False, index=True)
    content = Column(Text, nullable=True)  # Full content text
    summary = Column(Text, nullable=True)  # AI-generated summary
    published_date = Column(DateTime, nullable=True, index=True)
    discovered_date = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    relevance_score = Column(Float, nullable=True, index=True)  # 0.0 to 10.0
    status = Column(
        Enum(ContentStatus),
        default=ContentStatus.DISCOVERED,
        nullable=False,
        index=True,
    )
    analysis_data = Column(JSON, nullable=True)  # Store analysis results
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    source: Mapped["ContentSource"] = relationship("ContentSource", back_populates="discovered_content")
    drafts: Mapped[List["DraftPost"]] = relationship(
        "DraftPost",
        back_populates="content",
        cascade="all, delete-orphan",
    )
    
    # Indexes for common queries
    __table_args__ = (
        Index("idx_content_status_score", "status", "relevance_score"),
        Index("idx_content_discovered_date", "discovered_date"),
        Index("idx_content_source_status", "source_id", "status"),
    )
    
    def __repr__(self) -> str:
        return f"<DiscoveredContent(id={self.id}, title='{self.title[:50]}...', status='{self.status.value}')>"
