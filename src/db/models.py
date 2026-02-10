"""
SQLAlchemy ORM Models
SQLAlchemy ORM 模型：频道、视频、分析、评论、风格报告和代理任务
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class Channel(Base):
    """YouTube Channel model / YouTube 频道模型"""

    __tablename__ = "channels"

    id = Column(String(50), primary_key=True)  # YouTube Channel ID
    name = Column(String(255), nullable=False)
    description = Column(Text)
    subscriber_count = Column(Integer, default=0)
    video_count = Column(Integer, default=0)
    view_count = Column(Integer, default=0)
    thumbnail_url = Column(String(500))
    content_category = Column(String(100))  # e.g., 'Gaming', 'Education'
    language = Column(String(10), default="en")

    # Relationships
    videos = relationship("Video", back_populates="channel", cascade="all, delete-orphan")
    analysis_reports = relationship("StyleReport", back_populates="channel")

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<Channel(id={self.id}, name={self.name})>"


class Video(Base):
    """YouTube Video model / YouTube 视频模型"""

    __tablename__ = "videos"

    id = Column(String(50), primary_key=True)  # YouTube Video ID
    channel_id = Column(String(50), ForeignKey("channels.id"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    thumbnail_url = Column(String(500))
    view_count = Column(Integer, default=0)
    like_count = Column(Integer, default=0)
    comment_count = Column(Integer, default=0)
    duration_seconds = Column(Integer)
    published_at = Column(DateTime)

    # Analysis fields
    is_analyzed = Column(Boolean, default=False)
    analysis_metadata = Column(JSON)  # Store raw analysis metadata

    # Relationships
    channel = relationship("Channel", back_populates="videos")
    analysis = relationship("Analysis", back_populates="video", cascade="all, delete-orphan")
    comments = relationship("Comment", back_populates="video", cascade="all, delete-orphan")

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<Video(id={self.id}, title={self.title[:50]})>"


class Analysis(Base):
    """Video Analysis Results model / 视频分析结果模型"""

    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True)
    video_id = Column(String(50), ForeignKey("videos.id"), nullable=False)

    # Content analysis
    sentiment = Column(String(20))  # positive, negative, neutral
    sentiment_score = Column(Float)
    engagement_score = Column(Float)

    # Thumbnail analysis
    thumbnail_appeal = Column(Float)  # 1-10
    clickbait_score = Column(Float)  # 1-10
    color_palette = Column(JSON)

    # Hook analysis
    hook_type = Column(String(50))  # question, power_words, curiosity_gap, etc.
    has_cta = Column(Boolean)

    # Text analysis
    keywords = Column(JSON)
    key_concepts = Column(JSON)

    analysis_details = Column(JSON)  # Store extended analysis data

    # Relationships
    video = relationship("Video", back_populates="analysis")

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<Analysis(video_id={self.video_id}, engagement={self.engagement_score})>"


class Comment(Base):
    """Video Comment model / 视频评论模型"""

    __tablename__ = "comments"

    id = Column(String(100), primary_key=True)  # YouTube Comment ID
    video_id = Column(String(50), ForeignKey("videos.id"), nullable=False)
    author = Column(String(255))
    text = Column(Text, nullable=False)
    like_count = Column(Integer, default=0)
    reply_count = Column(Integer, default=0)
    sentiment = Column(String(20))  # positive, negative, neutral

    is_pinned = Column(Boolean, default=False)

    # Relationships
    video = relationship("Video", back_populates="comments")

    published_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<Comment(id={self.id}, text={self.text[:30]})>"


class StyleReport(Base):
    """Content Style Analysis Report / 内容风格分析报告"""

    __tablename__ = "style_reports"

    id = Column(Integer, primary_key=True)
    channel_id = Column(String(50), ForeignKey("channels.id"), nullable=False)

    # Style metrics
    avg_engagement_score = Column(Float)
    avg_clickbait_score = Column(Float)
    avg_thumbnail_appeal = Column(Float)

    # Common patterns
    dominant_hook_types = Column(JSON)  # List of most used hook types
    common_keywords = Column(JSON)
    color_palette_trends = Column(JSON)

    # Performance insights
    top_performing_patterns = Column(JSON)
    underperforming_patterns = Column(JSON)
    recommendations = Column(JSON)

    # Relationships
    channel = relationship("Channel", back_populates="analysis_reports")

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<StyleReport(channel_id={self.channel_id})>"


class AgentTask(Base):
    """Agent Task Tracking model / 代理任务跟踪模型"""

    __tablename__ = "agent_tasks"

    id = Column(Integer, primary_key=True)
    task_id = Column(String(100), unique=True, nullable=False)
    agent_name = Column(String(50), nullable=False)
    task_type = Column(String(50))  # analyze, download, process, etc.

    # Task details
    target_id = Column(String(100))  # video_id, channel_id, etc.
    status = Column(String(20), default="pending")  # pending, processing, completed, failed
    progress = Column(Float, default=0)  # 0-100%

    # Results
    result_data = Column(JSON)
    error_message = Column(Text)

    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<AgentTask(id={self.task_id}, agent={self.agent_name}, status={self.status})>"
