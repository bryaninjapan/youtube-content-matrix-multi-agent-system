# YouTube 內容矩陣 - 多代理數據挖掘系統

一個強大的 YouTube 視頻內容分析和優化系統，使用多代理 AI 架構進行深度內容洞察。

[English](./README.en.md) | [中文](./README.md)

## 功能特性

- **多代理分析系統**
  - 🎬 內容分析專家 - 標題、描述和標籤優化
  - 🎨 視覺設計師 - 縮略圖分析和改進建議
  - 👥 參與度策略家 - 觀眾互動和增長分析
  - 📊 數據分析師 - 趨勢識別和模式發現

- **核心功能**
  - YouTube API v3 集成：頻道搜索、視頻詳情、評論分析
  - 媒體處理：低分辨率視頻下載、縮略圖提取、字幕提取
  - 視覺分析：GPT-4 Vision 縮略圖評分、點擊誘餌檢測
  - 文本分析：情感分析、關鍵詞提取、鉤子結構檢測
  - 參與度計算：點贊率、評論率、綜合參與度評分

- **數據存儲**
  - SQLAlchemy ORM 與多數據庫支持（SQLite、PostgreSQL、MySQL）
  - MinIO 對象存儲用於媒體和分析結果
  - 結構化分析報告和風格分析

- **Web 儀表板**
  - Streamlit 實時分析儀表板
  - 頻道性能對比
  - 視頻趨勢分析
  - 內容建議生成

## 快速開始

### 環境要求

- Python 3.11+
- Docker & Docker Compose (可選)
- YouTube Data API 密鑰
- OpenAI API 密鑰（用於視覺分析）

### 安裝步驟

#### 1. 克隆並設置環境

```bash
cd yt-content-matrix

# 設置環境變量
make env

# 編輯 .env 文件並添加 API 密鑰
nano .env
```

#### 2. 完整開發環境設置

```bash
make setup
```

此命令將：
- 安裝所有 Python 依賴
- 創建 .env 文件（從 .env.example）
- 初始化數據庫

#### 3. 啟動容器

```bash
# 構建 Docker 鏡像
make build

# 啟動所有服務
make up

# 查看日誌
make logs
```

#### 4. 訪問應用

- **Streamlit 儀表板**: http://localhost:8501
- **API 服務**: http://localhost:8000
- **MinIO 控制台**: http://localhost:9001

## 配置

### .env 環境變量

必需的 API 密鑰：

```env
# YouTube API
YOUTUBE_API_KEY=your_api_key_here

# Google Gemini (用於視覺分析)
GOOGLE_API_KEY=your_api_key_here

# 數據庫 (默認: SQLite)
DATABASE_URL=sqlite:///./yt_content.db

# MinIO 存儲
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
```

完整配置參見 `.env.example`

## 項目結構

```
yt-content-matrix/
├── src/
│   ├── tools/                    # 工具模塊
│   │   ├── youtube_api.py       # YouTube API 封裝
│   │   ├── media_downloader.py  # yt-dlp 下載器
│   │   ├── vision_analyzer.py   # 視覺模型分析
│   │   ├── text_analyzer.py     # NLP 文本分析
│   │   └── storage.py           # MinIO 客戶端
│   └── db/                       # 數據庫模塊
│       ├── models.py            # SQLAlchemy ORM 模型
│       └── connection.py        # 數據庫連接管理
├── config/
│   ├── settings.py              # Pydantic 配置
│   └── prompts/                 # 代理角色提示詞
├── Dockerfile                    # 主應用容器
├── Dockerfile.dashboard         # 儀表板容器
├── docker-compose.yml           # 容器編排
├── requirements.txt             # Python 依賴
├── Makefile                     # 便捷命令
└── README.md                    # 本文件
```

## 常用命令

```bash
# 容器管理
make build              # 構建 Docker 鏡像
make up                 # 啟動容器
make down               # 停止容器
make logs               # 查看日誌

# 數據庫
make db-init            # 初始化數據庫
make migrate            # 運行遷移
make db-reset           # 重置數據庫

# 開發
make install            # 安裝依賴
make format             # 格式化代碼
make lint               # 運行 linters
make test               # 運行測試

# 應用
make run                # 本地運行應用
make dashboard          # 啟動 Streamlit 儀表板

# 幫助
make help               # 顯示所有命令
```

## API 使用示例

### 搜索 YouTube 頻道

```python
from src.tools import YouTubeAPIClient

client = YouTubeAPIClient(api_key="your_key")
channels = client.search_channels("python programming")
```

### 分析視頻

```python
from src.tools import TextAnalyzer, VisionAnalyzer

text_analyzer = TextAnalyzer()
sentiment = text_analyzer.analyze_sentiment("Great video!")

vision_analyzer = VisionAnalyzer(api_key="openai_key")
thumbnail_analysis = vision_analyzer.analyze_thumbnail("path/to/thumbnail.jpg")
```

### 上傳分析結果

```python
from src.tools import MinIOClient

storage = MinIOClient(endpoint="localhost:9000")
storage.upload_file("yt-content", "local_file.json", "analysis/video_123.json")
```

## 數據庫模型

- **Channel** - YouTube 頻道信息
- **Video** - 視頻元數據和分析狀態
- **Analysis** - 視頻分析結果
- **Comment** - 評論及其情感分析
- **StyleReport** - 頻道內容風格分析報告
- **AgentTask** - 代理任務跟踪

## 代理角色

### 內容分析師 (Content Analyzer)
專注於分析視頻標題、描述、標籤和鉤子結構。識別 SEO 機會和參與度模式。

### 視覺設計師 (Visual Designer)
評估縮略圖設計、色彩心理學、點擊誘餌元素。提供改進建議。

### 參與度策略家 (Engagement Strategist)
分析觀眾互動、評論情感、討論主題。制定增長策略。

### 數據分析師 (Data Analyst)
識別趨勢、模式和相關性。生成統計報告和預測。

## 貢獻指南

歡迎提交 Issue 和 Pull Request！

1. Fork 本倉庫
2. 創建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 開啟 Pull Request

## 許可證

本項目採用 MIT 許可證。詳見 [LICENSE](./LICENSE) 文件。

## 支持和聯繫

- 📧 Email: support@yt-matrix.com
- 💬 Discord: [加入社區](https://discord.gg/yt-matrix)
- 🐛 Bug 報告: [GitHub Issues](https://github.com/yt-matrix/issues)

## 致謝

感謝以下開源項目的貢獻：
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) - 視頻下載
- [FastAPI](https://fastapi.tiangolo.com/) - Web 框架
- [Streamlit](https://streamlit.io/) - 儀表板框架
- [SQLAlchemy](https://www.sqlalchemy.org/) - ORM

---

**最後更新**: 2024 年 2 月
**版本**: 1.0.0
