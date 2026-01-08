"""Unit tests for repository pattern."""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, MagicMock

from src.database.repositories import (
    BaseRepository,
    ContentRepository,
    DraftRepository,
    PublishedRepository,
)
from src.models.content import ContentSource, ContentStatus, DiscoveredContent
from src.models.draft import DraftPost, DraftStatus, ApprovalFeedback
from src.models.published import PublishedPost, PublishedStatus


class TestBaseRepository:
    """Tests for BaseRepository."""
    
    def test_create(self):
        """Test create method."""
        session = Mock()
        model = Mock()
        instance = Mock()
        model.return_value = instance
        
        repo = BaseRepository(session, model)
        result = repo.create(name="test", value=123)
        
        model.assert_called_once_with(name="test", value=123)
        session.add.assert_called_once_with(instance)
        session.flush.assert_called_once()
        assert result == instance
    
    def test_get_by_id(self):
        """Test get_by_id method."""
        session = Mock()
        query = Mock()
        filter_mock = Mock()
        first_mock = Mock()
        
        session.query.return_value = query
        query.filter.return_value = filter_mock
        filter_mock.first.return_value = first_mock
        
        model = Mock()
        model.id = Mock()
        
        repo = BaseRepository(session, model)
        result = repo.get_by_id(1)
        
        assert result == first_mock
        session.query.assert_called_once_with(model)
    
    def test_update(self):
        """Test update method."""
        session = Mock()
        instance = Mock()
        query = Mock()
        filter_mock = Mock()
        
        session.query.return_value = query
        query.filter.return_value = filter_mock
        filter_mock.first.return_value = instance
        
        model = Mock()
        model.id = Mock()
        
        repo = BaseRepository(session, model)
        result = repo.update(1, name="updated")
        
        assert setattr(instance, "name", "updated") is None
        session.flush.assert_called_once()
        assert result == instance
    
    def test_delete(self):
        """Test delete method."""
        session = Mock()
        instance = Mock()
        query = Mock()
        filter_mock = Mock()
        
        session.query.return_value = query
        query.filter.return_value = filter_mock
        filter_mock.first.return_value = instance
        
        model = Mock()
        model.id = Mock()
        
        repo = BaseRepository(session, model)
        result = repo.delete(1)
        
        session.delete.assert_called_once_with(instance)
        session.flush.assert_called_once()
        assert result is True
    
    def test_count(self):
        """Test count method."""
        session = Mock()
        query = Mock()
        func_mock = Mock()
        scalar_mock = Mock()
        
        session.query.return_value = query
        query.scalar.return_value = 10
        
        model = Mock()
        model.id = Mock()
        
        repo = BaseRepository(session, model)
        result = repo.count()
        
        assert result == 10


class TestContentRepository:
    """Tests for ContentRepository."""
    
    def test_create_source(self):
        """Test create_source method."""
        session = Mock()
        repo = ContentRepository(session)
        
        result = repo.create_source(
            name="Test Source",
            source_type="test",
            url="https://test.com",
            active=True,
        )
        
        assert isinstance(result, ContentSource)
        assert result.name == "Test Source"
        assert result.type == "test"
        assert result.url == "https://test.com"
        assert result.active is True
    
    def test_get_source_by_name(self):
        """Test get_source_by_name method."""
        session = Mock()
        query = Mock()
        filter_mock = Mock()
        source = ContentSource(name="Test", type="test", url="https://test.com")
        
        session.query.return_value = query
        query.filter.return_value = filter_mock
        filter_mock.first.return_value = source
        
        repo = ContentRepository(session)
        result = repo.get_source_by_name("Test")
        
        assert result == source
    
    def test_get_active_sources(self):
        """Test get_active_sources method."""
        session = Mock()
        query = Mock()
        filter_mock = Mock()
        sources = [ContentSource(name="Test", type="test", url="https://test.com")]
        
        session.query.return_value = query
        query.filter.return_value = filter_mock
        filter_mock.all.return_value = sources
        
        repo = ContentRepository(session)
        result = repo.get_active_sources()
        
        assert result == sources
    
    def test_create_content(self):
        """Test create_content method."""
        session = Mock()
        repo = ContentRepository(session)
        
        result = repo.create_content(
            source_id=1,
            title="Test Content",
            url="https://test.com/article",
            relevance_score=8.5,
        )
        
        assert isinstance(result, DiscoveredContent)
        assert result.title == "Test Content"
        assert result.url == "https://test.com/article"
        assert result.relevance_score == 8.5
        assert result.status == ContentStatus.DISCOVERED
    
    def test_get_content_by_url(self):
        """Test get_content_by_url method."""
        session = Mock()
        query = Mock()
        filter_mock = Mock()
        content = DiscoveredContent(
            source_id=1,
            title="Test",
            url="https://test.com",
        )
        
        session.query.return_value = query
        query.filter.return_value = filter_mock
        filter_mock.first.return_value = content
        
        repo = ContentRepository(session)
        result = repo.get_content_by_url("https://test.com")
        
        assert result == content


class TestDraftRepository:
    """Tests for DraftRepository."""
    
    def test_create_draft(self):
        """Test create_draft method."""
        session = Mock()
        repo = DraftRepository(session)
        
        result = repo.create_draft(
            content_id=1,
            text="Test draft text",
            hashtags="#test #ai",
        )
        
        assert isinstance(result, DraftPost)
        assert result.content_id == 1
        assert result.text == "Test draft text"
        assert result.hashtags == "#test #ai"
        assert result.status == DraftStatus.PENDING
    
    def test_get_pending_drafts(self):
        """Test get_pending_drafts method."""
        session = Mock()
        query = Mock()
        filter_mock = Mock()
        order_mock = Mock()
        drafts = [DraftPost(content_id=1, text="Test")]
        
        session.query.return_value = query
        query.filter.return_value = filter_mock
        filter_mock.order_by.return_value = order_mock
        order_mock.limit.return_value = order_mock
        order_mock.all.return_value = drafts
        
        repo = DraftRepository(session)
        result = repo.get_pending_drafts(limit=10)
        
        assert result == drafts
    
    def test_approve_draft(self):
        """Test approve_draft method."""
        session = Mock()
        query = Mock()
        filter_mock = Mock()
        draft = DraftPost(id=1, content_id=1, text="Test")
        
        session.query.return_value = query
        query.filter.return_value = filter_mock
        filter_mock.first.return_value = draft
        
        repo = DraftRepository(session)
        result = repo.approve_draft(1)
        
        assert result.status == DraftStatus.APPROVED
        assert result.approved_at is not None
        session.flush.assert_called_once()
    
    def test_reject_draft(self):
        """Test reject_draft method."""
        session = Mock()
        query = Mock()
        filter_mock = Mock()
        draft = DraftPost(id=1, content_id=1, text="Test")
        
        session.query.return_value = query
        query.filter.return_value = filter_mock
        filter_mock.first.return_value = draft
        
        repo = DraftRepository(session)
        result = repo.reject_draft(1)
        
        assert result.status == DraftStatus.REJECTED
        assert result.rejected_at is not None
        session.flush.assert_called_once()


class TestPublishedRepository:
    """Tests for PublishedRepository."""
    
    def test_create_published(self):
        """Test create_published method."""
        session = Mock()
        repo = PublishedRepository(session)
        
        result = repo.create_published(
            draft_id=1,
            text="Published text",
            linkedin_post_id="urn:li:ugcPost:123",
        )
        
        assert isinstance(result, PublishedPost)
        assert result.draft_id == 1
        assert result.text == "Published text"
        assert result.linkedin_post_id == "urn:li:ugcPost:123"
        assert result.status == PublishedStatus.PUBLISHED
    
    def test_get_published_by_draft_id(self):
        """Test get_published_by_draft_id method."""
        session = Mock()
        query = Mock()
        filter_mock = Mock()
        published = PublishedPost(draft_id=1, text="Test")
        
        session.query.return_value = query
        query.filter.return_value = filter_mock
        filter_mock.first.return_value = published
        
        repo = PublishedRepository(session)
        result = repo.get_published_by_draft_id(1)
        
        assert result == published
