"""Seed initial data for development and testing."""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from datetime import datetime

from sqlalchemy.orm import Session

from src.database.base import get_sync_session
from src.models.content import ContentSource, ContentStatus, DiscoveredContent
from src.utils.logging import get_logger, setup_logging

logger = get_logger(__name__)


def seed_content_sources(session: Session) -> None:
    """Seed initial content sources."""
    logger.info("Seeding content sources...")
    
    sources = [
        ContentSource(
            name="ArXiv",
            type="arxiv",
            url="https://arxiv.org",
            active=True,
            config={"categories": ["cs.AI", "cs.LG", "cs.CV"]},
        ),
        ContentSource(
            name="Hacker News",
            type="hackernews",
            url="https://news.ycombinator.com",
            active=True,
            config={"min_score": 100},
        ),
    ]
    
    for source in sources:
        existing = session.query(ContentSource).filter_by(name=source.name).first()
        if not existing:
            session.add(source)
            logger.info(f"Added content source: {source.name}")
        else:
            logger.info(f"Content source already exists: {source.name}")
    
    session.commit()
    logger.info("Content sources seeded successfully")


def seed_sample_content(session: Session) -> None:
    """Seed sample discovered content for testing."""
    logger.info("Seeding sample content...")
    
    # Get ArXiv source
    arxiv_source = session.query(ContentSource).filter_by(name="ArXiv").first()
    if not arxiv_source:
        logger.warning("ArXiv source not found, skipping sample content")
        return
    
    sample_content = [
        DiscoveredContent(
            source_id=arxiv_source.id,
            title="Sample AI Research Paper",
            url="https://arxiv.org/abs/2024.12345",
            content="This is a sample research paper about AI and machine learning...",
            summary="A groundbreaking paper on AI advancements",
            published_date=datetime.utcnow(),
            discovered_date=datetime.utcnow(),
            relevance_score=8.5,
            status=ContentStatus.DISCOVERED,
        ),
    ]
    
    for content in sample_content:
        existing = session.query(DiscoveredContent).filter_by(url=content.url).first()
        if not existing:
            session.add(content)
            logger.info(f"Added sample content: {content.title}")
        else:
            logger.info(f"Sample content already exists: {content.title}")
    
    session.commit()
    logger.info("Sample content seeded successfully")


def main() -> None:
    """Main seed function."""
    setup_logging(log_level="INFO", log_dir=None)
    logger.info("Starting database seeding...")
    
    session = get_sync_session()
    try:
        seed_content_sources(session)
        seed_sample_content(session)
        logger.info("Database seeding completed successfully")
    except Exception as e:
        logger.error(f"Error seeding database: {e}", exc_info=True)
        session.rollback()
        raise
    finally:
        session.close()


if __name__ == "__main__":
    main()
