-- =============================================================================
-- YouTube 全棧內容研發矩陣 - 資料庫初始化
-- Database initialization for YT Content Matrix
-- =============================================================================

-- 啟用擴展
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- 頻道資料表 (Channel)
CREATE TABLE IF NOT EXISTS channels (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    channel_id VARCHAR(64) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    subscriber_count BIGINT DEFAULT 0,
    video_count INTEGER DEFAULT 0,
    view_count BIGINT DEFAULT 0,
    country VARCHAR(10),
    custom_url VARCHAR(255),
    thumbnail_url TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 影片資料表 (Video)
CREATE TABLE IF NOT EXISTS videos (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    video_id VARCHAR(64) UNIQUE NOT NULL,
    channel_id UUID REFERENCES channels(id),
    title VARCHAR(500) NOT NULL,
    description TEXT,
    published_at TIMESTAMP,
    duration_seconds INTEGER,
    view_count BIGINT DEFAULT 0,
    like_count BIGINT DEFAULT 0,
    comment_count BIGINT DEFAULT 0,
    thumbnail_url TEXT,
    tags JSONB DEFAULT '[]',
    category_id INTEGER,
    vci_score FLOAT,  -- Video Competitiveness Index
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 分析結果表 (Analysis)
CREATE TABLE IF NOT EXISTS analyses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    video_id UUID REFERENCES videos(id),
    agent_role VARCHAR(50) NOT NULL,
    analysis_type VARCHAR(100) NOT NULL,
    result JSONB NOT NULL DEFAULT '{}',
    confidence_score FLOAT,
    processing_time_ms INTEGER,
    model_used VARCHAR(100),
    created_at TIMESTAMP DEFAULT NOW()
);

-- 評論表 (Comment)
CREATE TABLE IF NOT EXISTS comments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    video_id UUID REFERENCES videos(id),
    comment_id VARCHAR(64),
    author VARCHAR(255),
    text TEXT NOT NULL,
    like_count INTEGER DEFAULT 0,
    sentiment_score FLOAT,
    emotion_tags JSONB DEFAULT '[]',
    published_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 風格報告表 (Style Report)
CREATE TABLE IF NOT EXISTS style_reports (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    target_channel_id UUID REFERENCES channels(id),
    report_type VARCHAR(50) DEFAULT 'full',
    executive_summary TEXT,
    strengths JSONB DEFAULT '[]',
    weaknesses JSONB DEFAULT '[]',
    content_gaps JSONB DEFAULT '[]',
    style_handbook JSONB DEFAULT '{}',
    action_plan JSONB DEFAULT '[]',
    report_file_path TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Agent 任務表 (Agent Task)
CREATE TABLE IF NOT EXISTS agent_tasks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    task_id VARCHAR(64) UNIQUE NOT NULL,
    agent_role VARCHAR(50) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    input_data JSONB DEFAULT '{}',
    output_data JSONB DEFAULT '{}',
    error_message TEXT,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 建立索引
CREATE INDEX IF NOT EXISTS idx_videos_channel ON videos(channel_id);
CREATE INDEX IF NOT EXISTS idx_videos_vci ON videos(vci_score DESC);
CREATE INDEX IF NOT EXISTS idx_analyses_video ON analyses(video_id);
CREATE INDEX IF NOT EXISTS idx_analyses_agent ON analyses(agent_role);
CREATE INDEX IF NOT EXISTS idx_comments_video ON comments(video_id);
CREATE INDEX IF NOT EXISTS idx_comments_sentiment ON comments(sentiment_score);
CREATE INDEX IF NOT EXISTS idx_agent_tasks_status ON agent_tasks(status);
CREATE INDEX IF NOT EXISTS idx_agent_tasks_role ON agent_tasks(agent_role);
