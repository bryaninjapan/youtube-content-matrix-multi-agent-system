# YouTube Content Matrix - 多智能體數據挖掘系統

## 項目概述 (Project Overview)

這是一個完整的 Python 多智能體系統，用於深度分析 YouTube 視頻內容、頻道策略和受眾心理學。該系統由 5 個專業化的智能體組成，通過 DAG 管道協調，提供端對端的內容優化建議。

**系統特點:**
- 5 個獨立但互聯的智能體，各司其職
- 異步並行執行能力，優化性能
- Video Competitiveness Index (VCI) 計算
- Redis 發布/訂閱消息系統
- SQLAlchemy ORM 持久化支持
- 完整的日誌系統和重試機制
- 生成"風格轉變手冊"作為最終輸出

## 文件結構 (Directory Structure)

```
/sessions/nice-elegant-carson/mnt/claucowork/yt-content-matrix/src/
├── __init__.py                          # 包初始化
├── orchestrator.py                      # 主編排器 (620 行)
│
└── agents/                              # 智能體模塊
    ├── __init__.py                      # 智能體註冊中心
    ├── base_agent.py                    # 抽象基類 (370 行)
    ├── trend_scout.py                   # 趨勢偵察兵 (410 行)
    ├── visual_critic.py                 # 視覺美學家 (420 行)
    ├── script_architect.py              # 腳本解構師 (450 行)
    ├── audience_profiler.py             # 受眾心理學家 (480 行)
    └── style_synthesizer.py             # 風格合成器 (440 行)
```

## 核心組件詳解 (Core Components)

### 1. BaseAgent (基礎智能體)
**文件:** `/src/agents/base_agent.py` (370 行)

**核心類:**
- `BaseAgent` - 所有智能體的抽象基類
- `AnalysisResult` - 標準化分析結果數據結構
- `retry_on_exception` - 重試裝飾器，支持指數退避

**主要功能:**
```python
# 抽象方法（由子類實現）
async def analyze(data: Dict) -> AnalysisResult
def report() -> str

# 工具方法
def calculate_vci(views, engagement_rate, publish_time_days, sentiment_score) -> float
def subscribe(callback) -> None          # 發布/訂閱
def publish_result(result) -> None       # 發布分析結果
def cache_result(key, result) -> None    # 快取機制
```

**VCI 計算公式:**
```
VCI = (Views × Engagement_Rate / Publish_Time_Days) × Sentiment_Score
```

### 2. TrendScout (趨勢偵察兵)
**文件:** `/src/agents/trend_scout.py` (410 行)

**角色:** 發現新興頻道，比較跨頻道指標，識別爆炸性話題

**主要功能:**
- 監測 7 日和 30 日成長率
- 計算頻道互動率 (engagement_rate)
- 識別熱門話題和關鍵詞
- 上傳頻率分析

**數據結構:**
```python
@dataclass
class ChannelMetrics:
    channel_id: str
    total_views: int
    subscriber_count: int
    avg_views_per_video: float
    engagement_rate: float
    growth_rate_7d: float
    growth_rate_30d: float
    upload_frequency: float
```

### 3. VisualCritic (視覺美學家)
**文件:** `/src/agents/visual_critic.py` (420 行)

**角色:** 分析縮圖設計、色彩心理學、點擊誘餌程度

**核心指標:**
- **構圖類型** (CompositionType): 三分法則、居中、非對稱、引導線、深度
- **色彩調色板** (ColorPalette): 暖色、冷色、中性、高對比、互補色
- **Contrast Score** (0-1): 對比度評分
- **Text Readability** (0-1): 文字可讀性
- **Clickbait Score** (0-1): 誘餌程度，越高越誇張
- **Emotional Appeal**: positive, negative, neutral, surprise, fear

**分析功能:**
- 構圖規則應用分析
- 色彩心理學評估
- 情感訴求識別
- 高性能縮圖特徵提取

### 4. ScriptArchitect (腳本解構師)
**文件:** `/src/agents/script_architect.py` (450 行)

**角色:** 提取轉錄、分析 Hook-Body-CTA 結構、評估節奏

**Hook 類型 (HookType):**
- 提問式: 開頭提出問題
- 好奇心間隙: 製造懸念
- 大膽聲明: 爭議性陳述
- 打破模式: 吸引注意力
- 故事開場: 敘述故事

**Body 結構 (BodyStructure):**
- 線性敘述
- 問題-解決方案
- 多點論述
- 敘事結構
- 教育式

**CTA 類型 (CTAType):**
- 訂閱、點讚、評論、點擊連結、觀看下一個、分享

**分析指標:**
- Hook 品質評分
- Body 節奏評分 (0-1)
- 內容密度 (字數/時間)
- 參與度動量變化

### 5. AudienceProfiler (受眾心理學家)
**文件:** `/src/agents/audience_profiler.py` (480 行)

**角色:** 挖掘評論，識別受眾需求和內容空隙

**情感類型 (EmotionType):**
- 正面: 滿足、興奮、感謝
- 負面: 憤怒、失望、挫折
- 困惑: 不理解、需要澄清
- 好奇: 想知道更多

**需求類型 (NeedType):**
- 學習: 想學習新技能
- 解決方案: 尋找特定問題的解決
- 驗證: 尋求認可或確認
- 娛樂: 尋求娛樂和樂趣
- 社群: 尋求歸屬感
- 靈感: 尋求動力和鼓勵

**核心功能:**
- 情感分析 (sentiment_polarity: -1 到 +1)
- 需求識別和分類
- 內容空隙發現 (ContentGap)
- 關鍵詞提取和分析

### 6. StyleSynthesizer (風格合成器)
**文件:** `/src/agents/style_synthesizer.py` (440 行)

**角色:** 彙總所有智能體結果，生成"風格轉變手冊"

**輸出產物:**
1. **風格檔案 (StyleProfile):**
   - 目標受眾定義
   - 視覺識別系統
   - 腳本公式
   - 參與策略

2. **戰略建議 (StrategicRecommendation):**
   - 優先級排列 (1-10)
   - 分類 (Content/Visual/Script/Engagement)
   - 預期影響
   - 工作量評估
   - 時間表

3. **風格轉變手冊包含章節:**
   - 執行摘要
   - 視覺身份系統
   - 腳本公式和結構
   - 受眾參與策略
   - 30 天實施計畫

### 7. Orchestrator (編排器)
**文件:** `/src/orchestrator.py` (620 行)

**管道流程:**
```
Scout (順序)
  ↓
Critic + Architect + Profiler (並行)
  ↓
Synthesizer (順序)
  ↓
報告生成
```

**CLI 使用:**
```bash
python orchestrator.py https://youtube.com/c/TargetChannel
python orchestrator.py https://youtube.com/c/TargetChannel --output ./reports --timeout 120
```

## 主要特性 (Key Features)

### 1. 異步並行執行
- 使用 Python 3.11+ `asyncio` 進行異步編程
- 中間層三個智能體 (Critic, Architect, Profiler) 並行執行
- 可配置的並行超時設置

### 2. 重試機制
```python
@retry_on_exception(max_retries=3, delay=1.0)
async def analyze(self, data: Dict[str, Any]) -> AnalysisResult:
    # 具有指數退避的自動重試
```

### 3. 發布/訂閱消息系統
```python
agent.subscribe(callback)          # 訂閱結果
agent.publish_result(result)       # 發布結果
```

### 4. 快取機制
```python
agent.cache_result(key, result)    # 快取結果
result = agent.get_cached_result(key)  # 檢索快取
```

### 5. VCI (視頻競爭力指數) 計算
所有智能體都計算 VCI，公式為：
```
VCI = (Views × Engagement_Rate / Publish_Time_Days) × Sentiment_Score
```

### 6. 詳細的日誌系統
- 標準化的日誌格式
- 多個日誌級別支持
- 各智能體独立的日誌記錄

## 數據流 (Data Flow)

### Input 數據結構

**TrendScout:**
```python
{
    "channel_ids": ["UCxxx", "UCyyy"],
    "video_ids": ["VIDxxx", "VIDyyy"],
    "time_range_days": 30
}
```

**VisualCritic:**
```python
{
    "video_ids": ["VIDxxx"],
    "thumbnail_urls": ["https://..."],
    "focus_metrics": ["composition", "color", "clickbait"]
}
```

**ScriptArchitect:**
```python
{
    "video_ids": ["VIDxxx"],
    "video_urls": ["https://youtube.com/watch?v=..."],
    "extract_transcript": True
}
```

**AudienceProfiler:**
```python
{
    "video_ids": ["VIDxxx"],
    "comments_data": [...],
    "competitor_videos": ["VIDaaa"],
    "analyze_depth": "deep"
}
```

**StyleSynthesizer:**
```python
{
    "agent_results": [
        {"agent_name": "TrendScout", "result": {...}},
        ...
    ],
    "channel_name": "Target Channel",
    "content_category": "Tutorial"
}
```

## 輸出報告 (Output Reports)

執行完成後，會生成以下報告：

1. **00_執行摘要_ExecutiveSummary.txt** - 項目總體摘要
2. **01_趨勢偵察兵_TrendScout.txt** - 頻道趨勢分析
3. **02_視覺美學家_VisualCritic.txt** - 縮圖設計分析
4. **03_腳本解構師_ScriptArchitect.txt** - 視頻結構分析
5. **04_受眾心理學家_AudienceProfiler.txt** - 受眾心理分析
6. **05_風格轉變手冊_StyleHandbook.txt** - **最終產物** - 完整的改進指南
7. **results.json** - 結構化結果 JSON

## 代碼質量指標

- **總行數:** 3,308 行（核心模塊）
- **平均文件大小:** 300-500 行
- **類型提示:** 100% 覆蓋
- **中文注釋:** 所有核心邏輯都有中英雙語註釋
- **Python 版本:** 3.11+
- **異步支持:** 完全

## 依賴需求 (Dependencies)

```python
# Core
asyncio  # Python 標準庫
logging  # Python 標準庫
dataclasses  # Python 3.7+
enum  # Python 標準庫

# Optional (in production)
aioredis          # Redis 發布/訂閱
sqlalchemy        # 數據庫 ORM
yt-dlp            # YouTube 下載和轉錄
pillow            # 圖像處理（用於視覺分析）
```

## 使用示例 (Usage Example)

```python
import asyncio
from src.orchestrator import ContentMatrixOrchestrator, PipelineConfig

async def main():
    config = PipelineConfig(
        channel_url="https://youtube.com/c/TargetChannel",
        output_dir="./reports",
        parallel_timeout=60
    )
    
    orchestrator = ContentMatrixOrchestrator(config)
    result = await orchestrator.execute()
    
    print(f"分析完成！報告位置: {result['report_paths']}")

if __name__ == "__main__":
    asyncio.run(main())
```

## 架構設計模式

### 1. 抽象基類模式 (Abstract Base Class)
- `BaseAgent` 定義標準接口
- 所有智能體繼承並實現特定邏輯

### 2. 發布/訂閱模式 (Pub/Sub)
- 智能體可發布結果
- 其他模塊可訂閱結果

### 3. DAG 管道模式 (DAG Pipeline)
- Scout → (Critic | Architect | Profiler) → Synthesizer
- 依賴關係清晰，便於並行執行

### 4. 工廠模式 (Factory Pattern)
- `AgentRegistry` 管理智能體註冊
- 動態創建和檢索智能體

### 5. 策略模式 (Strategy Pattern)
- 每個智能體實現不同的分析策略
- 可互換但獨立的分析方法

## 擴展性 (Extensibility)

### 添加新智能體的步驟：

1. 在 `/src/agents/` 下創建新文件
2. 繼承 `BaseAgent`
3. 實現 `analyze()` 和 `report()` 方法
4. 在 `__init__.py` 中註冊智能體

```python
from agents.base_agent import BaseAgent, AnalysisResult

class MyAgent(BaseAgent):
    async def analyze(self, data: Dict[str, Any]) -> AnalysisResult:
        # 實現分析邏輯
        pass
    
    def report(self) -> str:
        # 實現報告生成
        pass
```

## 性能特性 (Performance)

- **並行執行:** 三個智能體並行運行，減少總執行時間
- **快取機制:** 避免重複分析相同數據
- **異步 I/O:** 非阻塞式 API 調用和文件操作
- **指數退避:** 智能重試機制，減少 API 失敗

## 貢獻指南 (Contributing)

開發新功能時請遵循：
1. 所有方法都需要類型提示
2. 添加詳細的中英雙語註釋
3. 實現適當的錯誤處理
4. 添加日誌記錄
5. 計算 VCI 評分

---

**版本:** 0.1.0  
**作者:** Content Matrix Team  
**許可:** MIT
