"""Initial migration: Create all tables

Revision ID: 0001_initial
Revises: 
Create Date: 2026-01-08 13:50:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '0001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create content_sources table
    op.create_table(
        'content_sources',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('type', sa.String(length=50), nullable=False),
        sa.Column('url', sa.String(length=500), nullable=False),
        sa.Column('last_checked', sa.DateTime(), nullable=True),
        sa.Column('active', sa.Boolean(), nullable=False),
        sa.Column('config', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_content_sources_id'), 'content_sources', ['id'], unique=False)
    op.create_index(op.f('ix_content_sources_name'), 'content_sources', ['name'], unique=True)
    op.create_index(op.f('ix_content_sources_type'), 'content_sources', ['type'], unique=False)
    op.create_index(op.f('ix_content_sources_active'), 'content_sources', ['active'], unique=False)

    # Create discovered_content table
    op.create_table(
        'discovered_content',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('source_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=500), nullable=False),
        sa.Column('url', sa.String(length=1000), nullable=False),
        sa.Column('content', sa.Text(), nullable=True),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('published_date', sa.DateTime(), nullable=True),
        sa.Column('discovered_date', sa.DateTime(), nullable=False),
        sa.Column('relevance_score', sa.Float(), nullable=True),
        sa.Column('status', sa.Enum('DISCOVERED', 'ANALYZING', 'ANALYZED', 'GENERATING', 'GENERATED', 'FAILED', 'SKIPPED', name='contentstatus'), nullable=False),
        sa.Column('analysis_data', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['source_id'], ['content_sources.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('url')
    )
    op.create_index(op.f('ix_discovered_content_id'), 'discovered_content', ['id'], unique=False)
    op.create_index(op.f('ix_discovered_content_source_id'), 'discovered_content', ['source_id'], unique=False)
    op.create_index(op.f('ix_discovered_content_title'), 'discovered_content', ['title'], unique=False)
    op.create_index(op.f('ix_discovered_content_url'), 'discovered_content', ['url'], unique=False)
    op.create_index(op.f('ix_discovered_content_published_date'), 'discovered_content', ['published_date'], unique=False)
    op.create_index(op.f('ix_discovered_content_discovered_date'), 'discovered_content', ['discovered_date'], unique=False)
    op.create_index(op.f('ix_discovered_content_relevance_score'), 'discovered_content', ['relevance_score'], unique=False)
    op.create_index(op.f('ix_discovered_content_status'), 'discovered_content', ['status'], unique=False)
    op.create_index('idx_content_status_score', 'discovered_content', ['status', 'relevance_score'], unique=False)
    op.create_index('idx_content_discovered_date', 'discovered_content', ['discovered_date'], unique=False)
    op.create_index('idx_content_source_status', 'discovered_content', ['source_id', 'status'], unique=False)

    # Create draft_posts table
    op.create_table(
        'draft_posts',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('content_id', sa.Integer(), nullable=False),
        sa.Column('text', sa.Text(), nullable=False),
        sa.Column('hashtags', sa.String(length=500), nullable=True),
        sa.Column('scheduled_time', sa.DateTime(), nullable=True),
        sa.Column('status', sa.Enum('PENDING', 'APPROVED', 'REJECTED', 'SCHEDULED', 'PUBLISHING', 'PUBLISHED', 'FAILED', name='draftstatus'), nullable=False),
        sa.Column('relevance_score', sa.Float(), nullable=True),
        sa.Column('generation_metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.Column('approved_at', sa.DateTime(), nullable=True),
        sa.Column('rejected_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['content_id'], ['discovered_content.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_draft_posts_id'), 'draft_posts', ['id'], unique=False)
    op.create_index(op.f('ix_draft_posts_content_id'), 'draft_posts', ['content_id'], unique=False)
    op.create_index(op.f('ix_draft_posts_status'), 'draft_posts', ['status'], unique=False)
    op.create_index(op.f('ix_draft_posts_created_at'), 'draft_posts', ['created_at'], unique=False)
    op.create_index(op.f('ix_draft_posts_scheduled_time'), 'draft_posts', ['scheduled_time'], unique=False)
    op.create_index('idx_draft_status_created', 'draft_posts', ['status', 'created_at'], unique=False)
    op.create_index('idx_draft_scheduled_time', 'draft_posts', ['scheduled_time'], unique=False)
    op.create_index('idx_draft_content_status', 'draft_posts', ['content_id', 'status'], unique=False)

    # Create approval_feedback table
    op.create_table(
        'approval_feedback',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('draft_id', sa.Integer(), nullable=False),
        sa.Column('action', sa.String(length=20), nullable=False),
        sa.Column('feedback_text', sa.Text(), nullable=True),
        sa.Column('rating', sa.Integer(), nullable=True),
        sa.Column('feedback_categories', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['draft_id'], ['draft_posts.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_approval_feedback_id'), 'approval_feedback', ['id'], unique=False)
    op.create_index(op.f('ix_approval_feedback_draft_id'), 'approval_feedback', ['draft_id'], unique=False)

    # Create published_posts table
    op.create_table(
        'published_posts',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('draft_id', sa.Integer(), nullable=False),
        sa.Column('linkedin_post_id', sa.String(length=255), nullable=True),
        sa.Column('linkedin_post_url', sa.String(length=500), nullable=True),
        sa.Column('text', sa.Text(), nullable=False),
        sa.Column('hashtags', sa.String(length=500), nullable=True),
        sa.Column('published_at', sa.DateTime(), nullable=False),
        sa.Column('status', sa.Enum('PUBLISHED', 'FAILED', 'DELETED', name='publishedstatus'), nullable=False),
        sa.Column('engagement_data', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('last_engagement_check', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['draft_id'], ['draft_posts.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('draft_id'),
        sa.UniqueConstraint('linkedin_post_id')
    )
    op.create_index(op.f('ix_published_posts_id'), 'published_posts', ['id'], unique=False)
    op.create_index(op.f('ix_published_posts_draft_id'), 'published_posts', ['draft_id'], unique=False)
    op.create_index(op.f('ix_published_posts_linkedin_post_id'), 'published_posts', ['linkedin_post_id'], unique=False)
    op.create_index(op.f('ix_published_posts_status'), 'published_posts', ['status'], unique=False)
    op.create_index(op.f('ix_published_posts_published_at'), 'published_posts', ['published_at'], unique=False)
    op.create_index('idx_published_status_date', 'published_posts', ['status', 'published_at'], unique=False)
    op.create_index('idx_published_linkedin_id', 'published_posts', ['linkedin_post_id'], unique=False)


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_index('idx_published_linkedin_id', table_name='published_posts')
    op.drop_index('idx_published_status_date', table_name='published_posts')
    op.drop_index(op.f('ix_published_posts_published_at'), table_name='published_posts')
    op.drop_index(op.f('ix_published_posts_status'), table_name='published_posts')
    op.drop_index(op.f('ix_published_posts_linkedin_post_id'), table_name='published_posts')
    op.drop_index(op.f('ix_published_posts_draft_id'), table_name='published_posts')
    op.drop_index(op.f('ix_published_posts_id'), table_name='published_posts')
    op.drop_table('published_posts')
    
    op.drop_index(op.f('ix_approval_feedback_draft_id'), table_name='approval_feedback')
    op.drop_index(op.f('ix_approval_feedback_id'), table_name='approval_feedback')
    op.drop_table('approval_feedback')
    
    op.drop_index('idx_draft_content_status', table_name='draft_posts')
    op.drop_index('idx_draft_scheduled_time', table_name='draft_posts')
    op.drop_index('idx_draft_status_created', table_name='draft_posts')
    op.drop_index(op.f('ix_draft_posts_scheduled_time'), table_name='draft_posts')
    op.drop_index(op.f('ix_draft_posts_created_at'), table_name='draft_posts')
    op.drop_index(op.f('ix_draft_posts_status'), table_name='draft_posts')
    op.drop_index(op.f('ix_draft_posts_content_id'), table_name='draft_posts')
    op.drop_index(op.f('ix_draft_posts_id'), table_name='draft_posts')
    op.drop_table('draft_posts')
    
    op.drop_index('idx_content_source_status', table_name='discovered_content')
    op.drop_index('idx_content_discovered_date', table_name='discovered_content')
    op.drop_index('idx_content_status_score', table_name='discovered_content')
    op.drop_index(op.f('ix_discovered_content_status'), table_name='discovered_content')
    op.drop_index(op.f('ix_discovered_content_relevance_score'), table_name='discovered_content')
    op.drop_index(op.f('ix_discovered_content_discovered_date'), table_name='discovered_content')
    op.drop_index(op.f('ix_discovered_content_published_date'), table_name='discovered_content')
    op.drop_index(op.f('ix_discovered_content_url'), table_name='discovered_content')
    op.drop_index(op.f('ix_discovered_content_title'), table_name='discovered_content')
    op.drop_index(op.f('ix_discovered_content_source_id'), table_name='discovered_content')
    op.drop_index(op.f('ix_discovered_content_id'), table_name='discovered_content')
    op.drop_table('discovered_content')
    
    op.drop_index(op.f('ix_content_sources_active'), table_name='content_sources')
    op.drop_index(op.f('ix_content_sources_type'), table_name='content_sources')
    op.drop_index(op.f('ix_content_sources_name'), table_name='content_sources')
    op.drop_index(op.f('ix_content_sources_id'), table_name='content_sources')
    op.drop_table('content_sources')
    
    # Drop enums
    sa.Enum(name='publishedstatus').drop(op.get_bind(), checkfirst=True)
    sa.Enum(name='draftstatus').drop(op.get_bind(), checkfirst=True)
    sa.Enum(name='contentstatus').drop(op.get_bind(), checkfirst=True)
