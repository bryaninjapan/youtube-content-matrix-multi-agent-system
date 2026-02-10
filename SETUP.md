# YouTube Content Matrix - Multi-Agent System Setup Guide
# YouTube 內容矩陣 - 多代理系統設置指南

## Overview / 概述

The YouTube Content Matrix is a sophisticated multi-agent system designed to analyze YouTube channels and content at scale. It employs 5 specialized AI agents that work in concert to provide deep insights into content trends, visual design, scriptwriting patterns, audience psychology, and synthesized style recommendations.

YouTube 內容矩陣是一個複雜的多代理系統，旨在大規模分析 YouTube 頻道和內容。它採用 5 個專門的 AI 代理協同工作，提供對內容趨勢、視覺設計、腳本寫作模式、受眾心理和綜合風格建議的深入洞察。

## System Architecture / 系統架構

### Core Components

```
┌─────────────────────────────────────────────────────────┐
│                    FRONTEND LAYER                        │
│             Streamlit Dashboard (Port 8888)              │
└─────────────────────────────────────────────────────────┘
                          │
┌─────────────────────────────────────────────────────────┐
│                 ORCHESTRATION LAYER                      │
│          Orchestrator Service (Port 8000)                │
│        Coordinates multi-agent workflows                 │
└─────────────────────────────────────────────────────────┘
                          │
┌─────────────────────────────────────────────────────────┐
│                  AI AGENT LAYER                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │Trend Scout   │  │Visual Critic │  │Script Arch.  │   │
│  │(趨勢偵察兵)   │  │(視覺美學家)   │  │(腳本解構師)   │   │
│  │Port 8001     │  │Port 8002     │  │Port 8003     │   │
│  └──────────────┘  └──────────────┘  └──────────────┘   │
│                                                          │
│  ┌──────────────┐  ┌──────────────┐                     │
│  │Audience Prof │  │Style Synth.  │                     │
│  │(受眾心理學家) │  │(風格合成器)   │                     │
│  │Port 8004     │  │Port 8005     │                     │
│  └──────────────┘  └──────────────┘                     │
└─────────────────────────────────────────────────────────┘
                          │
┌─────────────────────────────────────────────────────────┐
│              INFRASTRUCTURE LAYER                        │
│  ┌────────────┐ ┌────────────┐ ┌──────────────────┐    │
│  │PostgreSQL  │ │Redis       │ │MinIO Object Store│    │
│  │(Port 5432) │ │(Port 6379) │ │(Port 9000/9001) │    │
│  └────────────┘ └────────────┘ └──────────────────┘    │
└─────────────────────────────────────────────────────────┘
                          │
┌─────────────────────────────────────────────────────────┐
│              UTILITY SERVICES                            │
│         Media Downloader Service (Port 8010)             │
│    yt-dlp based YouTube media extraction                 │
└─────────────────────────────────────────────────────────┘
```

## Quick Start / 快速開始

### Prerequisites / 前提條件

- Docker Desktop 20.10+ or Docker Engine with Docker Compose 2.0+
- Minimum 8GB RAM available for containers
- 50GB free disk space for data volumes
- Linux/macOS/Windows with WSL2

### Step 1: Clone and Configure / 步驟1：複製和配置

```bash
# Navigate to project directory
cd /sessions/nice-elegant-carson/mnt/claucowork/yt-content-matrix/

# Create .env file from example
cp .env.example .env

# Edit .env with your settings
nano .env
```

### API Keys 取得方式 / How to Obtain API Keys

本專案需要以下 API 金鑰，請於編輯 `.env` 前先完成申請與配置。

#### YouTube Data API v3 金鑰 (YOUTUBE_API_KEY)

**注意**：YouTube API 與 Google Gemini API 使用不同的憑證，需在 Google Cloud Console 分別建立。

| 步驟 | 操作 |
|------|------|
| 1 | 開啟 [Google Cloud Console](https://console.cloud.google.com/) 並登入 |
| 2 | 點擊頂部「選擇專案」→「新增專案」→ 輸入專案名稱（如 `YouTube Content Matrix`）→「建立」 |
| 3 | 左側選單 →「API 和服務」→「已啟用的 API 和服務」→ 點「啟用 API 和服務」 |
| 4 | 搜尋 **YouTube Data API v3** → 點選後按「啟用」 |
| 5 | 左側選單 →「API 和服務」→「憑證」→「建立憑證」→「API 金鑰」 |
| 6 | 建立完成後複製 API key，填入 `.env` 的 `YOUTUBE_API_KEY=` |

**建議（可選）**：在憑證頁面點選該 API key →「API restriction」→ 選擇「限制金鑰」→ 僅勾選「YouTube Data API v3」→ 儲存，以提升安全性。

**快速連結**：
- [建立 API 金鑰](https://console.cloud.google.com/apis/credentials)
- [啟用 YouTube Data API v3](https://console.cloud.google.com/apis/library/youtube.googleapis.com)
- [配額與用量](https://console.cloud.google.com/apis/api/youtube.googleapis.com/quotas)（免費每日約 10,000 units）

#### Google Gemini API 金鑰 (GOOGLE_API_KEY)

從 [Google AI Studio](https://aistudio.google.com/app/apikey) 建立，用於視覺分析與內容生成。**此 key 與 YouTube API key 不同**，無法通用。

### Step 2: Create Required Directories / 步驟2：創建所需目錄

```bash
# Create service directories
mkdir -p services/{orchestrator,agents/{trend_scout,visual_critic,script_architect,audience_profiler,style_synthesizer},media-downloader,dashboard}

# Create initialization scripts directory
mkdir -p scripts
```

### Step 3: Initialize Database Schema / 步驟3：初始化數據庫架構

Create `init_db.sql` file in the project root:

```sql
-- ============================================================================
-- YouTube Content Matrix - Database Schema
-- ============================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ============================================================================
-- TABLES - 數據表
-- ============================================================================

-- Channels table / 頻道表
CREATE TABLE IF NOT EXISTS channels (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    channel_id VARCHAR(255) UNIQUE NOT NULL,
    channel_name VARCHAR(255) NOT NULL,
    channel_url TEXT,
    description TEXT,
    subscriber_count BIGINT,
    view_count BIGINT,
    video_count INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_channel_id (channel_id),
    INDEX idx_created_at (created_at)
);

-- Videos table / 視頻表
CREATE TABLE IF NOT EXISTS videos (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    channel_id UUID NOT NULL REFERENCES channels(id) ON DELETE CASCADE,
    video_id VARCHAR(255) UNIQUE NOT NULL,
    title VARCHAR(255),
    description TEXT,
    duration_seconds INT,
    view_count BIGINT,
    like_count BIGINT,
    comment_count BIGINT,
    published_at TIMESTAMP,
    thumbnail_url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (channel_id) REFERENCES channels(id),
    INDEX idx_video_id (video_id),
    INDEX idx_channel_id (channel_id),
    INDEX idx_published_at (published_at)
);

-- Analysis Results table / 分析結果表
CREATE TABLE IF NOT EXISTS analysis_results (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    video_id UUID NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
    agent_type VARCHAR(50),
    analysis_type VARCHAR(100),
    result_data JSONB,
    confidence_score FLOAT,
    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (video_id) REFERENCES videos(id),
    INDEX idx_video_id (video_id),
    INDEX idx_agent_type (agent_type),
    INDEX idx_processed_at (processed_at)
);

-- Tasks queue table / 任務隊列表
CREATE TABLE IF NOT EXISTS tasks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    video_id UUID REFERENCES videos(id) ON DELETE CASCADE,
    task_type VARCHAR(100),
    status VARCHAR(50) DEFAULT 'pending',
    agent_type VARCHAR(50),
    payload JSONB,
    result JSONB,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    INDEX idx_status (status),
    INDEX idx_agent_type (agent_type),
    INDEX idx_video_id (video_id),
    INDEX idx_created_at (created_at)
);

-- Agent Health Logs table / 代理健康日誌表
CREATE TABLE IF NOT EXISTS agent_health_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_name VARCHAR(100),
    agent_type VARCHAR(50),
    status VARCHAR(50),
    cpu_usage FLOAT,
    memory_usage FLOAT,
    processed_tasks INT,
    failed_tasks INT,
    logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_agent_type (agent_type),
    INDEX idx_logged_at (logged_at)
);

-- ============================================================================
-- INDEXES - 索引
-- ============================================================================

CREATE INDEX IF NOT EXISTS idx_videos_channel_published ON videos(channel_id, published_at DESC);
CREATE INDEX IF NOT EXISTS idx_analysis_video_agent ON analysis_results(video_id, agent_type);
CREATE INDEX IF NOT EXISTS idx_tasks_status_agent ON tasks(status, agent_type);
```

### Step 4: Build and Start Services / 步驟4：構建和啟動服務

```bash
# Build all services
docker-compose build

# Start all services in the background
docker-compose up -d

# Check service status
docker-compose ps

# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f agent-trend-scout
```

### Step 5: Access Dashboards / 步驟5：訪問儀表板

- **Streamlit Dashboard**: http://localhost:8888
- **MinIO Console**: http://localhost:9001
  - Username: minioadmin
  - Password: minioadmin123

## Agent Specifications / 代理規格

### 1. Trend Scout (趨勢偵察兵) - Port 8001

**Purpose**: Analyzes cross-channel trends and identifies rising channels

**Capabilities**:
- Trend velocity calculation across multiple channels
- Emerging topic detection using NLP
- Channel growth rate analysis
- Seasonal pattern recognition
- Competitive landscape mapping

**Input**: Channel list, video metadata, engagement metrics
**Output**: Trend report, rising channels list, explosive topics

**Resource Limits**:
- CPU: 1-2 cores
- Memory: 1024-2048MB

### 2. Visual Critic (視覺美學家) - Port 8002

**Purpose**: Multimodal visual analysis of video thumbnails and composition

**Capabilities**:
- Thumbnail composition analysis using CV
- Color psychology assessment
- Clickbait scoring using ML
- Face/text detection and positioning
- Visual hierarchy evaluation
- Emotion/reaction prediction

**Input**: Thumbnail images, video title, metadata
**Output**: Visual analysis report, design recommendations

**Resource Limits**:
- CPU: 1.5-2.5 cores
- Memory: 1536-2560MB

### 3. Script Architect (腳本解構師) - Port 8003

**Purpose**: Transcript extraction and content structure analysis

**Capabilities**:
- YouTube transcript extraction
- Hook timing identification
- Body content segmentation
- CTA detection and positioning
- Pacing analysis
- Keyword density analysis
- Narrative structure breakdown

**Input**: Video ID, transcript/captions
**Output**: Script analysis, structure recommendations, timing breakdown

**Resource Limits**:
- CPU: 1-2 cores
- Memory: 1024-2048MB

### 4. Audience Profiler (受眾心理學家) - Port 8004

**Purpose**: Comment sentiment analysis and audience psychology insights

**Capabilities**:
- Comment sentiment analysis
- Pain point extraction
- Audience demographic inference
- Engagement pattern analysis
- Controversy detection
- Audience feedback clustering
- User satisfaction prediction

**Input**: Video ID, comments data
**Output**: Audience profile, pain points, sentiment report

**Resource Limits**:
- CPU: 1-2 cores
- Memory: 1024-2048MB

### 5. Style Synthesizer (風格合成器) - Port 8005

**Purpose**: Aggregates all agent data to generate style transformation handbook

**Capabilities**:
- Multi-agent data aggregation
- Style pattern extraction
- Best practice compilation
- Transformation recommendations
- Style template generation
- Comparative analysis across categories
- Handbook generation (PDF/Markdown)

**Input**: Analysis results from all agents
**Output**: Style transformation handbook, recommendations

**Resource Limits**:
- CPU: 1-2 cores
- Memory: 1024-2048MB

## Network Architecture / 網絡架構

### Network Isolation

Three isolated networks for security and performance:

1. **frontend** (172.20.0.0/16)
   - Contains: Dashboard
   - Access: User-facing interface

2. **backend** (172.21.0.0/16)
   - Contains: PostgreSQL, Redis, MinIO, Orchestrator, Dashboard
   - Access: Internal communication

3. **agent-net** (172.22.0.0/16)
   - Contains: All AI agents, Media Downloader, Redis, Orchestrator
   - Access: Agent inter-communication

### Communication Flow

```
User → [frontend network] → Dashboard (8888)
         ↓
      [backend network] → Orchestrator (8000)
         ↓
[agent-net network] → 5 Agents + Media Downloader
         ↓
Shared Services: PostgreSQL, Redis, MinIO
```

## Data Persistence / 數據持久化

All volumes are persisted to the host system:

- **postgres_data**: `/var/lib/docker/volumes/yt-matrix-postgres_data`
- **redis_data**: `/var/lib/docker/volumes/yt-matrix-redis_data`
- **minio_data**: `/var/lib/docker/volumes/yt-matrix-minio_data`
- **shared_models**: `/var/lib/docker/volumes/yt-matrix-shared_models`
- **logs**: `/var/lib/docker/volumes/yt-matrix-logs`

To backup data:

```bash
# Backup PostgreSQL
docker-compose exec postgres pg_dump -U postgres yt_content_matrix > backup.sql

# Backup MinIO data
docker cp yt-matrix-minio:/data ./minio_backup
```

## Monitoring & Health Checks / 監控和健康檢查

Each service includes health checks:

```bash
# Check all service health status
docker-compose ps

# Manual health check
docker-compose exec orchestrator curl -f http://localhost:8000/health

# Check agent status
docker-compose exec agent-trend-scout curl -f http://localhost:8001/health
```

## Scaling Considerations / 擴展注意事項

### Horizontal Scaling

To run multiple instances of agent services:

```bash
# Scale Trend Scout to 3 instances
docker-compose up -d --scale agent-trend-scout=3
```

Note: Requires load balancing configuration in orchestrator.

### Vertical Scaling

Adjust resource limits in docker-compose.yml:

```yaml
deploy:
  resources:
    limits:
      cpus: '4'
      memory: 4096M
```

## Common Operations / 常用操作

### Start All Services
```bash
docker-compose up -d
```

### Stop All Services
```bash
docker-compose down
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f agent-visual-critic

# Last 100 lines with timestamps
docker-compose logs -f --timestamps --tail=100
```

### Execute Commands in Container
```bash
docker-compose exec orchestrator python manage.py shell
docker-compose exec postgres psql -U postgres -d yt_content_matrix
```

### Remove All Data (Warning: Destructive)
```bash
docker-compose down -v
```

### Restart a Service
```bash
docker-compose restart agent-trend-scout
```

### Rebuild a Service
```bash
docker-compose build --no-cache orchestrator
docker-compose up -d orchestrator
```

## Troubleshooting / 故障排除

### Service Won't Start

1. Check logs: `docker-compose logs [service-name]`
2. Verify dependencies are healthy: `docker-compose ps`
3. Check port availability: `netstat -an | grep 8000`
4. Rebuild service: `docker-compose build --no-cache [service-name]`

### High Memory Usage

1. Check memory limits in compose file
2. Monitor individual containers: `docker stats`
3. Reduce resource limits if needed
4. Check for memory leaks in agent code

### Database Connection Issues

1. Verify PostgreSQL is running: `docker-compose logs postgres`
2. Check database credentials in .env
3. Verify network connectivity: `docker-compose exec orchestrator psql -h postgres -U postgres -d yt_content_matrix -c "SELECT 1;"`

### Redis Connection Issues

1. Check Redis is running: `docker-compose ps redis`
2. Test connection: `docker-compose exec redis redis-cli ping`
3. Verify password in .env matches compose file

## Performance Tuning / 性能調優

### PostgreSQL Optimization

```bash
# Connect to database
docker-compose exec postgres psql -U postgres -d yt_content_matrix

# Run VACUUM ANALYZE
VACUUM ANALYZE;

# Check query performance
EXPLAIN ANALYZE SELECT * FROM videos WHERE created_at > NOW() - INTERVAL '30 days';
```

### Redis Optimization

```bash
# Monitor Redis memory
docker-compose exec redis redis-cli INFO memory

# Clear cache if needed
docker-compose exec redis redis-cli FLUSHDB
```

## Production Deployment / 生產部署

For production environments:

1. Use external database (AWS RDS, Azure Database for PostgreSQL)
2. Use managed Redis (AWS ElastiCache, Azure Redis Cache)
3. Use S3-compatible storage (AWS S3, DigitalOcean Spaces)
4. Implement reverse proxy (nginx, HAProxy)
5. Use Docker Swarm or Kubernetes orchestration
6. Implement centralized logging (ELK Stack, Datadog)
7. Set up monitoring and alerting (Prometheus, Grafana)
8. Enable container registry (ECR, Docker Hub)

## Environment Variables Reference / 環境變數參考

See `.env.example` for complete list of configurable parameters.

**API 金鑰取得**：若需建立 `YOUTUBE_API_KEY`、`GOOGLE_API_KEY`，請參考上方 [API Keys 取得方式](#api-keys-取得方式--how-to-obtain-api-keys) 章節。

## Support & Documentation / 支持和文檔

For detailed information on individual agents and their APIs, refer to their respective README files in:

- `./services/orchestrator/README.md`
- `./services/agents/trend_scout/README.md`
- `./services/agents/visual_critic/README.md`
- `./services/agents/script_architect/README.md`
- `./services/agents/audience_profiler/README.md`
- `./services/agents/style_synthesizer/README.md`
- `./services/dashboard/README.md`

## License

[Your License Here]

---

Last Updated: 2026-02-10
System Version: 1.0.0
