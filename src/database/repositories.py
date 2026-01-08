"""Repository pattern for database access layer.

Provides clean abstraction over database operations with CRUD methods
and domain-specific query methods.
"""

from datetime import datetime, timedelta
from typing import List, Optional, Type, TypeVar

from sqlalchemy import and_, desc, func, or_
from sqlalchemy.orm import Session

from src.database.base import Base
from src.models.content import (
    ContentSource,
    ContentStatus,
    DiscoveredContent,
)
from src.models.draft import ApprovalFeedback, DraftPost, DraftStatus
from src.models.published import PublishedPost, PublishedStatus
from src.utils.logging import get_logger

logger = get_logger(__name__)

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository:
    """Base repository with common CRUD operations."""

    def __init__(self, session: Session, model: Type[ModelType]):
        """Initialize repository.
        
        Args:
            session: Database session
            model: SQLAlchemy model class
        """
        self.session = session
        self.model = model

    def create(self, **kwargs) -> ModelType:
        """Create a new record.
        
        Args:
            **kwargs: Model attributes
            
        Returns:
            Created model instance
        """
        instance = self.model(**kwargs)
        self.session.add(instance)
        self.session.flush()
        logger.debug(f"Created {self.model.__name__}: {instance.id}")
        return instance

    def get_by_id(self, id: int) -> Optional[ModelType]:
        """Get record by ID.
        
        Args:
            id: Record ID
            
        Returns:
            Model instance or None
        """
        return self.session.query(self.model).filter(self.model.id == id).first()

    def get_all(self, limit: Optional[int] = None, offset: int = 0) -> List[ModelType]:
        """Get all records.
        
        Args:
            limit: Maximum number of records
            offset: Number of records to skip
            
        Returns:
            List of model instances
        """
        query = self.session.query(self.model)
        if limit:
            query = query.limit(limit).offset(offset)
        return query.all()

    def update(self, id: int, **kwargs) -> Optional[ModelType]:
        """Update a record.
        
        Args:
            id: Record ID
            **kwargs: Attributes to update
            
        Returns:
            Updated model instance or None
        """
        instance = self.get_by_id(id)
        if instance:
            for key, value in kwargs.items():
                setattr(instance, key, value)
            self.session.flush()
            logger.debug(f"Updated {self.model.__name__}: {id}")
        return instance

    def delete(self, id: int) -> bool:
        """Delete a record.
        
        Args:
            id: Record ID
            
        Returns:
            True if deleted, False if not found
        """
        instance = self.get_by_id(id)
        if instance:
            self.session.delete(instance)
            self.session.flush()
            logger.debug(f"Deleted {self.model.__name__}: {id}")
            return True
        return False

    def count(self) -> int:
        """Count total records.
        
        Returns:
            Total count
        """
        return self.session.query(func.count(self.model.id)).scalar()


class ContentRepository:
    """Repository for content sources and discovered content."""

    def __init__(self, session: Session):
        """Initialize content repository.
        
        Args:
            session: Database session
        """
        self.session = session
        self.source_repo = BaseRepository(session, ContentSource)
        self.content_repo = BaseRepository(session, DiscoveredContent)

    # ContentSource methods
    def create_source(
        self,
        name: str,
        source_type: str,
        url: str,
        active: bool = True,
        config: Optional[dict] = None,
    ) -> ContentSource:
        """Create a new content source.
        
        Args:
            name: Source name
            source_type: Type of source (arxiv, hackernews, etc.)
            url: Source URL
            active: Whether source is active
            config: Source-specific configuration
            
        Returns:
            Created ContentSource instance
        """
        return self.source_repo.create(
            name=name,
            type=source_type,
            url=url,
            active=active,
            config=config,
        )

    def get_source_by_id(self, id: int) -> Optional[ContentSource]:
        """Get content source by ID."""
        return self.source_repo.get_by_id(id)

    def get_source_by_name(self, name: str) -> Optional[ContentSource]:
        """Get content source by name.
        
        Args:
            name: Source name
            
        Returns:
            ContentSource or None
        """
        return self.session.query(ContentSource).filter(ContentSource.name == name).first()

    def get_active_sources(self) -> List[ContentSource]:
        """Get all active content sources.
        
        Returns:
            List of active ContentSource instances
        """
        return (
            self.session.query(ContentSource)
            .filter(ContentSource.active == True)
            .all()
        )

    def update_source_last_checked(self, source_id: int) -> None:
        """Update last checked timestamp for a source.
        
        Args:
            source_id: Source ID
        """
        source = self.get_source_by_id(source_id)
        if source:
            source.last_checked = datetime.utcnow()
            self.session.flush()

    # DiscoveredContent methods
    def create_content(
        self,
        source_id: int,
        title: str,
        url: str,
        content: Optional[str] = None,
        published_date: Optional[datetime] = None,
        relevance_score: Optional[float] = None,
    ) -> DiscoveredContent:
        """Create discovered content.
        
        Args:
            source_id: Content source ID
            title: Content title
            url: Content URL
            content: Full content text
            published_date: Publication date
            relevance_score: Relevance score (0-10)
            
        Returns:
            Created DiscoveredContent instance
        """
        return self.content_repo.create(
            source_id=source_id,
            title=title,
            url=url,
            content=content,
            published_date=published_date,
            relevance_score=relevance_score,
            status=ContentStatus.DISCOVERED,
        )

    def get_content_by_id(self, id: int) -> Optional[DiscoveredContent]:
        """Get discovered content by ID."""
        return self.content_repo.get_by_id(id)

    def get_content_by_url(self, url: str) -> Optional[DiscoveredContent]:
        """Get discovered content by URL.
        
        Args:
            url: Content URL
            
        Returns:
            DiscoveredContent or None
        """
        return (
            self.session.query(DiscoveredContent)
            .filter(DiscoveredContent.url == url)
            .first()
        )

    def get_recent_content(
        self,
        limit: int = 20,
        days: int = 7,
        status: Optional[ContentStatus] = None,
    ) -> List[DiscoveredContent]:
        """Get recently discovered content.
        
        Args:
            limit: Maximum number of records
            days: Number of days to look back
            status: Optional status filter
            
        Returns:
            List of DiscoveredContent instances
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        query = (
            self.session.query(DiscoveredContent)
            .filter(DiscoveredContent.discovered_date >= cutoff_date)
            .order_by(desc(DiscoveredContent.discovered_date))
        )
        
        if status:
            query = query.filter(DiscoveredContent.status == status)
        
        return query.limit(limit).all()

    def get_content_by_status(
        self, status: ContentStatus, limit: Optional[int] = None
    ) -> List[DiscoveredContent]:
        """Get content by status.
        
        Args:
            status: Content status
            limit: Maximum number of records
            
        Returns:
            List of DiscoveredContent instances
        """
        query = (
            self.session.query(DiscoveredContent)
            .filter(DiscoveredContent.status == status)
            .order_by(desc(DiscoveredContent.discovered_date))
        )
        
        if limit:
            query = query.limit(limit)
        
        return query.all()

    def get_high_relevance_content(
        self, min_score: float = 7.0, limit: int = 10
    ) -> List[DiscoveredContent]:
        """Get content with high relevance scores.
        
        Args:
            min_score: Minimum relevance score
            limit: Maximum number of records
            
        Returns:
            List of DiscoveredContent instances
        """
        return (
            self.session.query(DiscoveredContent)
            .filter(DiscoveredContent.relevance_score >= min_score)
            .order_by(desc(DiscoveredContent.relevance_score))
            .limit(limit)
            .all()
        )

    def update_content_status(
        self, content_id: int, status: ContentStatus, analysis_data: Optional[dict] = None
    ) -> Optional[DiscoveredContent]:
        """Update content status.
        
        Args:
            content_id: Content ID
            status: New status
            analysis_data: Optional analysis data to store
            
        Returns:
            Updated DiscoveredContent or None
        """
        content = self.get_content_by_id(content_id)
        if content:
            content.status = status
            if analysis_data:
                content.analysis_data = analysis_data
            self.session.flush()
        return content


class DraftRepository:
    """Repository for draft posts and approval feedback."""

    def __init__(self, session: Session):
        """Initialize draft repository.
        
        Args:
            session: Database session
        """
        self.session = session
        self.draft_repo = BaseRepository(session, DraftPost)
        self.feedback_repo = BaseRepository(session, ApprovalFeedback)

    # DraftPost methods
    def create_draft(
        self,
        content_id: int,
        text: str,
        hashtags: Optional[str] = None,
        relevance_score: Optional[float] = None,
        generation_metadata: Optional[dict] = None,
    ) -> DraftPost:
        """Create a new draft post.
        
        Args:
            content_id: Associated content ID
            text: Draft text
            hashtags: Comma-separated hashtags
            relevance_score: Relevance score
            generation_metadata: LLM generation metadata
            
        Returns:
            Created DraftPost instance
        """
        return self.draft_repo.create(
            content_id=content_id,
            text=text,
            hashtags=hashtags,
            relevance_score=relevance_score,
            generation_metadata=generation_metadata,
            status=DraftStatus.PENDING,
        )

    def get_draft_by_id(self, id: int) -> Optional[DraftPost]:
        """Get draft by ID."""
        return self.draft_repo.get_by_id(id)

    def get_pending_drafts(
        self, limit: Optional[int] = None, order_by: str = "created_at"
    ) -> List[DraftPost]:
        """Get all pending drafts.
        
        Args:
            limit: Maximum number of records
            order_by: Field to order by (created_at, relevance_score)
            
        Returns:
            List of pending DraftPost instances
        """
        query = (
            self.session.query(DraftPost)
            .filter(DraftPost.status == DraftStatus.PENDING)
        )
        
        if order_by == "relevance_score":
            query = query.order_by(desc(DraftPost.relevance_score))
        else:
            query = query.order_by(desc(DraftPost.created_at))
        
        if limit:
            query = query.limit(limit)
        
        return query.all()

    def get_drafts_by_status(
        self, status: DraftStatus, limit: Optional[int] = None
    ) -> List[DraftPost]:
        """Get drafts by status.
        
        Args:
            status: Draft status
            limit: Maximum number of records
            
        Returns:
            List of DraftPost instances
        """
        query = (
            self.session.query(DraftPost)
            .filter(DraftPost.status == status)
            .order_by(desc(DraftPost.created_at))
        )
        
        if limit:
            query = query.limit(limit)
        
        return query.all()

    def get_scheduled_drafts(
        self, before: Optional[datetime] = None
    ) -> List[DraftPost]:
        """Get drafts scheduled for publishing.
        
        Args:
            before: Get drafts scheduled before this time (default: now)
            
        Returns:
            List of scheduled DraftPost instances
        """
        if before is None:
            before = datetime.utcnow()
        
        return (
            self.session.query(DraftPost)
            .filter(
                and_(
                    DraftPost.status == DraftStatus.SCHEDULED,
                    DraftPost.scheduled_time <= before,
                )
            )
            .order_by(DraftPost.scheduled_time)
            .all()
        )

    def approve_draft(
        self, draft_id: int, scheduled_time: Optional[datetime] = None
    ) -> Optional[DraftPost]:
        """Approve a draft.
        
        Args:
            draft_id: Draft ID
            scheduled_time: Optional scheduled publishing time
            
        Returns:
            Updated DraftPost or None
        """
        draft = self.get_draft_by_id(draft_id)
        if draft:
            draft.status = DraftStatus.SCHEDULED if scheduled_time else DraftStatus.APPROVED
            draft.approved_at = datetime.utcnow()
            if scheduled_time:
                draft.scheduled_time = scheduled_time
            self.session.flush()
            logger.info(f"Approved draft {draft_id}")
        return draft

    def reject_draft(self, draft_id: int) -> Optional[DraftPost]:
        """Reject a draft.
        
        Args:
            draft_id: Draft ID
            
        Returns:
            Updated DraftPost or None
        """
        draft = self.get_draft_by_id(draft_id)
        if draft:
            draft.status = DraftStatus.REJECTED
            draft.rejected_at = datetime.utcnow()
            self.session.flush()
            logger.info(f"Rejected draft {draft_id}")
        return draft

    def update_draft_text(self, draft_id: int, text: str) -> Optional[DraftPost]:
        """Update draft text.
        
        Args:
            draft_id: Draft ID
            text: New draft text
            
        Returns:
            Updated DraftPost or None
        """
        return self.draft_repo.update(draft_id, text=text)

    # ApprovalFeedback methods
    def create_feedback(
        self,
        draft_id: int,
        action: str,
        feedback_text: Optional[str] = None,
        rating: Optional[int] = None,
        feedback_categories: Optional[dict] = None,
    ) -> ApprovalFeedback:
        """Create approval feedback.
        
        Args:
            draft_id: Draft ID
            action: Action taken (approve, reject, edit)
            feedback_text: Feedback text
            rating: Rating (1-5)
            feedback_categories: Structured feedback
            
        Returns:
            Created ApprovalFeedback instance
        """
        return self.feedback_repo.create(
            draft_id=draft_id,
            action=action,
            feedback_text=feedback_text,
            rating=rating,
            feedback_categories=feedback_categories,
        )

    def get_feedback_for_draft(self, draft_id: int) -> List[ApprovalFeedback]:
        """Get all feedback for a draft.
        
        Args:
            draft_id: Draft ID
            
        Returns:
            List of ApprovalFeedback instances
        """
        return (
            self.session.query(ApprovalFeedback)
            .filter(ApprovalFeedback.draft_id == draft_id)
            .order_by(desc(ApprovalFeedback.created_at))
            .all()
        )


class PublishedRepository:
    """Repository for published posts."""

    def __init__(self, session: Session):
        """Initialize published repository.
        
        Args:
            session: Database session
        """
        self.session = session
        self.published_repo = BaseRepository(session, PublishedPost)

    def create_published(
        self,
        draft_id: int,
        text: str,
        linkedin_post_id: Optional[str] = None,
        linkedin_post_url: Optional[str] = None,
        hashtags: Optional[str] = None,
    ) -> PublishedPost:
        """Create a published post record.
        
        Args:
            draft_id: Associated draft ID
            text: Published text
            linkedin_post_id: LinkedIn post URN
            linkedin_post_url: LinkedIn post URL
            hashtags: Hashtags used
            
        Returns:
            Created PublishedPost instance
        """
        return self.published_repo.create(
            draft_id=draft_id,
            text=text,
            linkedin_post_id=linkedin_post_id,
            linkedin_post_url=linkedin_post_url,
            hashtags=hashtags,
            published_at=datetime.utcnow(),
            status=PublishedStatus.PUBLISHED,
        )

    def get_published_by_id(self, id: int) -> Optional[PublishedPost]:
        """Get published post by ID."""
        return self.published_repo.get_by_id(id)

    def get_published_by_draft_id(self, draft_id: int) -> Optional[PublishedPost]:
        """Get published post by draft ID.
        
        Args:
            draft_id: Draft ID
            
        Returns:
            PublishedPost or None
        """
        return (
            self.session.query(PublishedPost)
            .filter(PublishedPost.draft_id == draft_id)
            .first()
        )

    def get_published_by_linkedin_id(
        self, linkedin_post_id: str
    ) -> Optional[PublishedPost]:
        """Get published post by LinkedIn post ID.
        
        Args:
            linkedin_post_id: LinkedIn post URN
            
        Returns:
            PublishedPost or None
        """
        return (
            self.session.query(PublishedPost)
            .filter(PublishedPost.linkedin_post_id == linkedin_post_id)
            .first()
        )

    def get_recent_published(
        self, limit: int = 20, days: int = 30
    ) -> List[PublishedPost]:
        """Get recently published posts.
        
        Args:
            limit: Maximum number of records
            days: Number of days to look back
            
        Returns:
            List of PublishedPost instances
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        return (
            self.session.query(PublishedPost)
            .filter(PublishedPost.published_at >= cutoff_date)
            .order_by(desc(PublishedPost.published_at))
            .limit(limit)
            .all()
        )

    def update_engagement_data(
        self, published_id: int, engagement_data: dict
    ) -> Optional[PublishedPost]:
        """Update engagement data for a published post.
        
        Args:
            published_id: Published post ID
            engagement_data: Engagement metrics (likes, comments, shares)
            
        Returns:
            Updated PublishedPost or None
        """
        published = self.get_published_by_id(published_id)
        if published:
            published.engagement_data = engagement_data
            published.last_engagement_check = datetime.utcnow()
            self.session.flush()
        return published

    def get_posts_needing_engagement_check(
        self, hours: int = 24, limit: int = 50
    ) -> List[PublishedPost]:
        """Get published posts that need engagement data updates.
        
        Args:
            hours: Hours since last check
            limit: Maximum number of records
            
        Returns:
            List of PublishedPost instances
        """
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        return (
            self.session.query(PublishedPost)
            .filter(
                or_(
                    PublishedPost.last_engagement_check == None,
                    PublishedPost.last_engagement_check < cutoff_time,
                )
            )
            .filter(PublishedPost.status == PublishedStatus.PUBLISHED)
            .limit(limit)
            .all()
        )
