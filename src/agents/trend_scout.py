"""
Trend Scout - 趨勢偵察兵
Identifies rising channels, cross-channel metrics comparison, and explosive topics.

角色定位：
- 發現新興頻道和快速成長的內容創意者
- 比較不同頻道的關鍵指標（觀看數、互動率、成長速度）
- 識別當前和新興的爆炸性話題

Role Definition:
- Discover rising channels and fast-growing content creators
- Compare key metrics across channels (views, engagement rate, growth velocity)
- Identify current and emerging explosive topics
"""

import asyncio
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from dataclasses import dataclass

from .base_agent import BaseAgent, AnalysisResult, retry_on_exception


@dataclass
class ChannelMetrics:
    """單個頻道的指標數據結構"""
    channel_id: str
    channel_name: str
    total_views: int
    subscriber_count: int
    video_count: int
    avg_views_per_video: float
    engagement_rate: float  # likes + comments / views
    growth_rate_7d: float  # 7天成長率
    growth_rate_30d: float  # 30天成長率
    latest_video_views: int
    upload_frequency: float  # 每周上傳次數


class TrendScout(BaseAgent):
    """
    趨勢偵察兵智能體
    Analyzes emerging trends and rising channels across YouTube.

    核心職責：
    1. 監測新興頻道的成長動態
    2. 識別跨頻道的共同話題和內容模式
    3. 發現具有爆炸性增長潛力的內容類別
    4. 比較競爭對手的相對優勢

    Core Responsibilities:
    1. Monitor emerging channel growth dynamics
    2. Identify common topics and content patterns across channels
    3. Discover content categories with explosive growth potential
    4. Compare competitive advantages of rival channels
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """初始化趨勢偵察兵"""
        super().__init__("TrendScout", config)
        self.metrics_history: List[ChannelMetrics] = []
        self.trending_topics: Dict[str, int] = {}
        self.log_info("TrendScout agent initialized")

    @retry_on_exception(max_retries=3, delay=1.0)
    async def analyze(self, data: Dict[str, Any]) -> AnalysisResult:
        """
        分析並識別趨勢信息
        Analyze and identify trending information.

        Input data structure:
        {
            "channel_ids": ["UCxxx", "UCyyy"],  # 要分析的頻道
            "video_ids": ["VIDxxx", "VIDyyy"],  # 要檢查的視頻
            "time_range_days": 30  # 分析時間範圍
        }
        """
        self.log_debug(f"Starting trend analysis with data: {list(data.keys())}")

        channel_ids = data.get("channel_ids", [])
        video_ids = data.get("video_ids", [])
        time_range_days = data.get("time_range_days", 30)

        try:
            # ================================================================
            # Step 1: 收集頻道指標數據
            # Step 1: Collect channel metrics
            # ================================================================
            channel_metrics_list = await self._fetch_channel_metrics(channel_ids)
            self.metrics_history.extend(channel_metrics_list)

            # ================================================================
            # Step 2: 分析跨頻道比較
            # Step 2: Perform cross-channel comparison
            # ================================================================
            comparison_insights = self._compare_channels(channel_metrics_list)

            # ================================================================
            # Step 3: 識別爆炸性話題
            # Step 3: Identify explosive topics
            # ================================================================
            trending_topics = await self._identify_trending_topics(video_ids)
            self.trending_topics.update(trending_topics)

            # ================================================================
            # Step 4: 計算成長速度排名
            # Step 4: Calculate growth velocity rankings
            # ================================================================
            growth_rankings = self._rank_by_growth(channel_metrics_list)

            # ================================================================
            # 彙總所有洞察
            # Aggregate all insights
            # ================================================================
            insights = comparison_insights + growth_rankings + list(
                trending_topics.get("topic_insights", [])
            )

            result = AnalysisResult(
                agent_name=self.agent_name,
                timestamp=datetime.now().isoformat(),
                channel_id=channel_ids[0] if channel_ids else None,
                metrics={
                    "channels_analyzed": len(channel_metrics_list),
                    "videos_analyzed": len(video_ids),
                    "trending_topics_count": len(trending_topics),
                    "avg_engagement_rate": sum(
                        m.engagement_rate for m in channel_metrics_list
                    ) / len(channel_metrics_list) if channel_metrics_list else 0,
                    "highest_growth_rate": max(
                        (m.growth_rate_30d for m in channel_metrics_list),
                        default=0
                    ),
                },
                insights=insights,
                raw_data={
                    "channel_metrics": [
                        {
                            "channel_name": m.channel_name,
                            "views": m.total_views,
                            "growth_30d": m.growth_rate_30d,
                            "engagement_rate": m.engagement_rate,
                        }
                        for m in channel_metrics_list
                    ],
                    "trending_topics": trending_topics,
                },
            )

            # 發布結果到訂閱者
            self.publish_result(result)
            self.cache_result(f"scout_{datetime.now().date()}", result)

            self.log_info("Trend analysis completed successfully")
            return result

        except Exception as e:
            self.log_error("Error during trend analysis", e)
            raise

    async def _fetch_channel_metrics(
        self, channel_ids: List[str]
    ) -> List[ChannelMetrics]:
        """
        模擬從YouTube API獲取頻道指標
        Simulate fetching channel metrics from YouTube API.

        In production, this would call the actual YouTube API.
        """
        self.log_debug(f"Fetching metrics for {len(channel_ids)} channels")

        metrics_list = []
        # 模擬數據
        for i, channel_id in enumerate(channel_ids):
            metrics = ChannelMetrics(
                channel_id=channel_id,
                channel_name=f"Channel_{i+1}",
                total_views=1000000 + (i * 100000),
                subscriber_count=50000 + (i * 5000),
                video_count=150 + i,
                avg_views_per_video=6667 + (i * 100),
                engagement_rate=0.05 + (i * 0.01),  # 5-7%
                growth_rate_7d=0.15 + (i * 0.05),  # 15-25%
                growth_rate_30d=0.45 + (i * 0.10),  # 45-65%
                latest_video_views=50000 + (i * 10000),
                upload_frequency=2.5 + (i * 0.2),  # 每週上傳次數
            )
            metrics_list.append(metrics)
            self.log_debug(f"Fetched metrics for {metrics.channel_name}")

        await asyncio.sleep(0.5)  # 模擬API延遲
        return metrics_list

    def _compare_channels(self, metrics_list: List[ChannelMetrics]) -> List[str]:
        """
        比較不同頻道的相對優勢和劣勢
        Compare relative strengths and weaknesses across channels.
        """
        self.log_debug("Performing cross-channel comparison")

        insights = []

        if len(metrics_list) < 2:
            return insights

        # 按互動率排序
        by_engagement = sorted(
            metrics_list, key=lambda m: m.engagement_rate, reverse=True
        )
        top_channel = by_engagement[0]
        insights.append(
            f"最高互動率頻道: {top_channel.channel_name} ({top_channel.engagement_rate:.2%})"
        )

        # 按成長速度排序
        by_growth = sorted(
            metrics_list, key=lambda m: m.growth_rate_30d, reverse=True
        )
        fastest_growing = by_growth[0]
        insights.append(
            f"成長最快的頻道: {fastest_growing.channel_name} (30天成長 {fastest_growing.growth_rate_30d:.1%})"
        )

        # 上傳頻率分析
        avg_upload = sum(m.upload_frequency for m in metrics_list) / len(metrics_list)
        high_frequency = [m for m in metrics_list if m.upload_frequency > avg_upload * 1.2]
        if high_frequency:
            insights.append(
                f"高頻上傳頻道: {', '.join(m.channel_name for m in high_frequency)}"
            )

        return insights

    async def _identify_trending_topics(
        self, video_ids: List[str]
    ) -> Dict[str, Any]:
        """
        識別和提取爆炸性話題
        Identify and extract explosive topics from videos.

        In production, this would analyze video metadata and comments.
        """
        self.log_debug(f"Identifying trends from {len(video_ids)} videos")

        # 模擬話題數據
        trending = {
            "AI_Technology": {"mentions": 245, "growth_rate": 0.85},
            "Digital_Marketing": {"mentions": 178, "growth_rate": 0.62},
            "Content_Creation": {"mentions": 156, "growth_rate": 0.48},
        }

        topic_insights = []
        for topic, data in trending.items():
            if data["growth_rate"] > 0.5:
                topic_insights.append(
                    f"爆炸性話題: {topic} (成長率 {data['growth_rate']:.0%}, 提及 {data['mentions']} 次)"
                )

        await asyncio.sleep(0.3)  # 模擬處理延遲
        return {
            "trending": trending,
            "topic_insights": topic_insights,
        }

    def _rank_by_growth(self, metrics_list: List[ChannelMetrics]) -> List[str]:
        """
        按成長速度排名並生成洞察
        Rank channels by growth velocity and generate insights.
        """
        ranked = sorted(metrics_list, key=lambda m: m.growth_rate_30d, reverse=True)

        insights = []
        insights.append("=== 30天成長排名 ===")
        for i, metrics in enumerate(ranked[:3], 1):
            insights.append(
                f"#{i} {metrics.channel_name}: {metrics.growth_rate_30d:.1%} "
                f"(觀看: {metrics.total_views:,}, 訂閱: {metrics.subscriber_count:,})"
            )

        return insights

    def report(self) -> str:
        """
        生成趨勢偵察兵的詳細報告
        Generate detailed report from trend scout analysis.
        """
        report = []
        report.append("=" * 70)
        report.append("趨勢偵察兵 (TREND SCOUT) 分析報告")
        report.append("=" * 70)
        report.append(f"報告時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        report.append("=== 頻道指標歷史 ===")
        if self.metrics_history:
            for metrics in self.metrics_history[-5:]:
                report.append(
                    f"• {metrics.channel_name}: "
                    f"觀看 {metrics.total_views:,} | "
                    f"訂閱 {metrics.subscriber_count:,} | "
                    f"互動率 {metrics.engagement_rate:.2%} | "
                    f"30天成長 {metrics.growth_rate_30d:.1%}"
                )
        else:
            report.append("尚無數據")

        report.append("\n=== 識別的爆炸性話題 ===")
        if self.trending_topics:
            # 支援 Dict[str, int] 或 巢狀 trending 結構
            items = []
            inner = self.trending_topics.get("trending", self.trending_topics)
            if isinstance(inner, dict):
                for k, v in inner.items():
                    if isinstance(v, (int, float)):
                        items.append((k, int(v)))
                    elif isinstance(v, dict) and "mentions" in v:
                        items.append((k, v["mentions"]))
            if items:
                for topic, count in sorted(items, key=lambda x: x[1], reverse=True)[:5]:
                    report.append(f"• {topic}: {count} 次提及")
            elif isinstance(self.trending_topics.get("topic_insights"), list):
                for insight in self.trending_topics["topic_insights"][:5]:
                    report.append(f"• {insight}")
            else:
                report.append("尚未識別話題")
        else:
            report.append("尚未識別話題")

        report.append("\n" + "=" * 70)

        return "\n".join(report)
