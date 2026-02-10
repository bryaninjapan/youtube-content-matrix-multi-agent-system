"""
Audience Profiler - 受眾心理學家
Mines comments for desires, anger, confusion; identifies gaps competitors fail to fill.

角色定位：
- 從評論中提取受眾的欲望、恐懼、疑惑和挫折感
- 分析競爭對手沒有填補的內容空隙
- 識別受眾的潛在需求和隱形需求
- 進行情感分析和需求分類
- 提供受眾導向的內容改進建議

Role Definition:
- Extract audience desires, fears, confusion, and frustration from comments
- Identify content gaps competitors fail to fill
- Discover explicit and implicit audience needs
- Perform sentiment analysis and need categorization
- Provide audience-centric content improvement recommendations
"""

import asyncio
from datetime import datetime
from typing import Any, Dict, List, Optional, Counter
from dataclasses import dataclass, field
from enum import Enum
from collections import Counter as CollectionCounter

from .base_agent import BaseAgent, AnalysisResult, retry_on_exception


class EmotionType(Enum):
    """情感類型列舉"""
    POSITIVE = "正面"  # 滿足、興奮、感謝
    NEGATIVE = "負面"  # 憤怒、失望、挫折
    CONFUSED = "困惑"  # 不理解、需要澄清
    CURIOUS = "好奇"  # 想知道更多、探索


class NeedType(Enum):
    """受眾需求類型"""
    LEARNING = "學習"  # 想學習新技能
    SOLUTION = "解決方案"  # 尋找特定問題的解決
    VALIDATION = "驗證"  # 尋求認可或確認
    ENTERTAINMENT = "娛樂"  # 尋求娛樂和樂趣
    COMMUNITY = "社群"  # 尋求歸屬感
    INSPIRATION = "靈感"  # 尋求動力和鼓勵


@dataclass
class CommentAnalysis:
    """評論分析結果"""
    comment_id: str
    comment_text: str
    emotion: EmotionType
    emotion_score: float  # 0-1, 正面或負面的強度
    detected_needs: List[NeedType] = field(default_factory=list)
    sentiment_polarity: float = 0.0  # -1 到 +1
    topic_keywords: List[str] = field(default_factory=list)


@dataclass
class ContentGap:
    """內容空隙分析"""
    gap_name: str
    frequency: int  # 被提及的次數
    emotion_intensity: float  # 受眾的情感強度
    affected_audience_percent: float  # 受影響的受眾百分比
    competitor_coverage: str  # "None", "Partial", "Full"
    opportunity_score: float  # 0-1, 填補此空隙的商機


class AudienceProfiler(BaseAgent):
    """
    受眾心理學家智能體
    Analyzes audience psychology and preferences from comments.

    核心職責：
    1. 從 YouTube 評論中提取文本
    2. 進行情感分析（正面/負面/困惑/好奇）
    3. 識別受眾的顯性和隱性需求
    4. 發現競爭對手未滿足的內容空隙
    5. 分類受眾的主要關切和欲望
    6. 提供受眾導向的內容創作建議

    Core Responsibilities:
    1. Extract text from YouTube comments
    2. Perform sentiment analysis (positive/negative/confused/curious)
    3. Identify explicit and implicit audience needs
    4. Discover unmet content gaps
    5. Categorize audience concerns and desires
    6. Provide audience-centric content creation recommendations
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """初始化受眾心理學家"""
        super().__init__("AudienceProfiler", config)
        self.analyzed_comments: List[CommentAnalysis] = []
        self.content_gaps: List[ContentGap] = []
        self.emotion_distribution: Dict[EmotionType, int] = {}
        self.need_distribution: Dict[NeedType, int] = {}
        self.top_keywords: List[str] = []
        self.log_info("AudienceProfiler agent initialized")

    @retry_on_exception(max_retries=3, delay=1.0)
    async def analyze(self, data: Dict[str, Any]) -> AnalysisResult:
        """
        分析受眾評論和心理學特徵
        Analyze audience comments and psychological characteristics.

        Input data structure:
        {
            "video_ids": ["VIDxxx", "VIDyyy"],  # 要分析的視頻
            "comments_data": [...],  # 評論列表
            "competitor_videos": ["VIDaaa"],  # 競爭對手視頻
            "analyze_depth": "deep"  # "shallow" 或 "deep"
        }
        """
        self.log_debug(f"Starting audience analysis for {len(data.get('video_ids', []))} videos")

        video_ids = data.get("video_ids", [])
        comments_data = data.get("comments_data", [])
        competitor_videos = data.get("competitor_videos", [])

        try:
            # ================================================================
            # Step 1: 獲取並解析評論
            # Step 1: Fetch and parse comments
            # ================================================================
            comments = await self._fetch_comments(video_ids, comments_data)

            # ================================================================
            # Step 2: 進行情感分析
            # Step 2: Perform sentiment analysis
            # ================================================================
            comment_analyses = await self._analyze_comments(comments)
            self.analyzed_comments.extend(comment_analyses)

            # ================================================================
            # Step 3: 識別受眾需求
            # Step 3: Identify audience needs
            # ================================================================
            need_insights = self._identify_needs(comment_analyses)

            # ================================================================
            # Step 4: 發現內容空隙
            # Step 4: Discover content gaps
            # ================================================================
            content_gaps = await self._discover_content_gaps(
                comment_analyses, competitor_videos
            )
            self.content_gaps.extend(content_gaps)

            # ================================================================
            # Step 5: 分析情感分佈
            # Step 5: Analyze emotion distribution
            # ================================================================
            emotion_insights = self._analyze_emotion_distribution(comment_analyses)

            # ================================================================
            # Step 6: 計算指標
            # Step 6: Calculate metrics
            # ================================================================
            sentiment_score = sum(
                c.sentiment_polarity for c in comment_analyses
            ) / len(comment_analyses) if comment_analyses else 0

            positive_count = sum(
                1 for c in comment_analyses if c.emotion == EmotionType.POSITIVE
            )
            positive_ratio = positive_count / len(comment_analyses) if comment_analyses else 0

            # ================================================================
            # 計算 VCI (視頻競爭力指數)
            # Calculate VCI
            # ================================================================
            vci_score = self.calculate_vci(
                views=len(comment_analyses),
                engagement_rate=positive_ratio,
                publish_time_days=7,
                sentiment_score=max(0, sentiment_score),  # 確保非負
            )

            insights = need_insights + emotion_insights + self._suggest_improvements(content_gaps)

            result = AnalysisResult(
                agent_name=self.agent_name,
                timestamp=datetime.now().isoformat(),
                video_id=video_ids[0] if video_ids else None,
                metrics={
                    "comments_analyzed": len(comment_analyses),
                    "positive_sentiment_ratio": round(positive_ratio, 3),
                    "average_sentiment_score": round(sentiment_score, 3),
                    "content_gaps_identified": len(content_gaps),
                    "top_emotion": max(
                        self.emotion_distribution.items(),
                        key=lambda x: x[1],
                        default=(None, 0)
                    )[0].value if self.emotion_distribution else "Unknown",
                    "top_need": max(
                        self.need_distribution.items(),
                        key=lambda x: x[1],
                        default=(None, 0)
                    )[0].value if self.need_distribution else "Unknown",
                },
                insights=insights,
                vci_score=vci_score,
                raw_data={
                    "emotion_distribution": {
                        k.value: v for k, v in self.emotion_distribution.items()
                    },
                    "need_distribution": {
                        k.value: v for k, v in self.need_distribution.items()
                    },
                    "content_gaps": [
                        {
                            "name": gap.gap_name,
                            "frequency": gap.frequency,
                            "opportunity_score": gap.opportunity_score,
                        }
                        for gap in content_gaps
                    ],
                    "top_keywords": self.top_keywords[:20],
                },
            )

            self.publish_result(result)
            self.cache_result(f"profiler_{datetime.now().date()}", result)

            self.log_info("Audience analysis completed successfully")
            return result

        except Exception as e:
            self.log_error("Error during audience analysis", e)
            raise

    async def _fetch_comments(
        self, video_ids: List[str], comments_data: List[Dict]
    ) -> List[Dict]:
        """
        從 YouTube 獲取評論（模擬）
        Fetch comments from YouTube (simulated).

        In production, this would use YouTube API or yt-dlp.
        """
        self.log_debug(f"Fetching comments for {len(video_ids)} videos")

        # 模擬評論數據
        sample_comments = [
            "這個教程太棒了！完全改變了我的工作流程。",
            "我一直在尋找這種解決方案，謝謝！",
            "可以更詳細地解釋這部分嗎？我有點困惑。",
            "這也適用於高級用戶嗎？想要更多深入內容。",
            "廢話太多，想要更直接的內容。",
            "很有幫助，但缺少關於X方面的資訊。",
            "這正是我需要學習的！繼續做這類視頻。",
            "我的競爭對手根本沒有提到這個技巧。",
            "實施後馬上看到了結果。非常感謝！",
            "能否做一個進階版本？現在的內容太基礎了。",
            "我試過但沒有成功，有什麼技巧嗎？",
            "感謝為社群服務，這類內容非常寶貴。",
            "視頻品質很好，但太短了。想要更深入。",
            "我一直在努力解決這個問題，終於有答案了！",
            "能推薦一些相關的工具或資源嗎？",
        ]

        comments = []
        for i, video_id in enumerate(video_ids):
            for j, comment_text in enumerate(sample_comments[:5]):
                comments.append({
                    "comment_id": f"CSMPL{i}_{j}",
                    "video_id": video_id,
                    "text": comment_text,
                    "likes": 10 + (i * j),
                })

        await asyncio.sleep(0.5)
        return comments

    async def _analyze_comments(
        self, comments: List[Dict]
    ) -> List[CommentAnalysis]:
        """
        分析每個評論的情感和需求
        Analyze sentiment and needs in each comment.
        """
        self.log_debug(f"Analyzing {len(comments)} comments")

        analyses = []

        # 關鍵詞分類和情感指示器
        positive_keywords = ["棒", "感謝", "幫助", "改變", "完美", "最好", "愛"]
        negative_keywords = ["廢話", "失望", "差", "不好", "浪費", "沒幫助"]
        confused_keywords = ["困惑", "不理解", "解釋", "如何", "為什麼", "怎樣"]
        learning_keywords = ["學習", "教導", "教程", "如何", "技巧", "方法"]
        solution_keywords = ["解決", "修復", "問題", "錯誤", "幫助", "需要"]

        for i, comment in enumerate(comments):
            text = comment["text"].lower()

            # 情感分析
            positive_count = sum(1 for kw in positive_keywords if kw in text)
            negative_count = sum(1 for kw in negative_keywords if kw in text)
            confused_count = sum(1 for kw in confused_keywords if kw in text)

            if confused_count > 0:
                emotion = EmotionType.CONFUSED
                emotion_score = 0.6
                sentiment = -0.2
            elif negative_count > positive_count:
                emotion = EmotionType.NEGATIVE
                emotion_score = 0.8
                sentiment = -0.7
            elif positive_count > 0:
                emotion = EmotionType.POSITIVE
                emotion_score = 0.8
                sentiment = 0.8
            else:
                emotion = EmotionType.CURIOUS
                emotion_score = 0.5
                sentiment = 0.1

            # 需求識別
            detected_needs = []
            if any(kw in text for kw in learning_keywords):
                detected_needs.append(NeedType.LEARNING)
            if any(kw in text for kw in solution_keywords):
                detected_needs.append(NeedType.SOLUTION)
            if positive_count > 0:
                detected_needs.append(NeedType.VALIDATION)
            if "更多" in text or "進階" in text:
                detected_needs.append(NeedType.LEARNING)
            if "謝謝" in text or "感謝" in text:
                detected_needs.append(NeedType.VALIDATION)

            if not detected_needs:
                detected_needs.append(NeedType.ENTERTAINMENT)

            # 提取關鍵詞
            keywords = [w for w in text.split() if len(w) > 3]

            analysis = CommentAnalysis(
                comment_id=comment["comment_id"],
                comment_text=comment["text"],
                emotion=emotion,
                emotion_score=emotion_score,
                detected_needs=detected_needs,
                sentiment_polarity=sentiment,
                topic_keywords=keywords[:5],
            )
            analyses.append(analysis)

            # 更新分佈統計
            self.emotion_distribution[emotion] = (
                self.emotion_distribution.get(emotion, 0) + 1
            )
            for need in detected_needs:
                self.need_distribution[need] = (
                    self.need_distribution.get(need, 0) + 1
                )

            # 收集關鍵詞
            self.top_keywords.extend(keywords)

            self.log_debug(f"Analyzed comment {comment['comment_id']}")

        # 計算最常見的關鍵詞
        if self.top_keywords:
            keyword_counts = CollectionCounter(self.top_keywords)
            self.top_keywords = [kw for kw, _ in keyword_counts.most_common(20)]

        await asyncio.sleep(0.3)
        return analyses

    def _identify_needs(self, analyses: List[CommentAnalysis]) -> List[str]:
        """
        識別並彙總受眾需求
        Identify and summarize audience needs.
        """
        self.log_debug("Identifying audience needs")

        insights = []

        if not analyses:
            return insights

        # 計算需求分佈
        need_counts = {}
        for analysis in analyses:
            for need in analysis.detected_needs:
                need_counts[need] = need_counts.get(need, 0) + 1

        insights.append("=== 識別的受眾需求 ===")
        for need, count in sorted(need_counts.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / len(analyses)) * 100
            insights.append(f"• {need.value}: {count} 次評論 ({percentage:.1f}%)")

        return insights

    async def _discover_content_gaps(
        self, analyses: List[CommentAnalysis], competitor_videos: List[str]
    ) -> List[ContentGap]:
        """
        發現競爭對手未覆蓋的內容空隙
        Discover content gaps that competitors don't cover.
        """
        self.log_debug("Discovering content gaps")

        gaps = []

        # 分析最常被要求但未充分覆蓋的主題
        topic_requests = {}
        for analysis in analyses:
            # 尋找表示缺少內容的評論
            if "更多" in analysis.comment_text or "能否" in analysis.comment_text:
                for keyword in analysis.topic_keywords:
                    topic_requests[keyword] = topic_requests.get(keyword, 0) + 1

        # 為頻繁要求的主題創建內容空隙
        for topic, frequency in sorted(
            topic_requests.items(), key=lambda x: x[1], reverse=True
        )[:5]:
            # 模擬競爭對手覆蓋情況
            competitor_coverage = ["None", "Partial", "Full"][
                frequency % 3
            ] if frequency > 0 else "None"

            gap = ContentGap(
                gap_name=f"深入 {topic} 教程",
                frequency=frequency,
                emotion_intensity=0.7,
                affected_audience_percent=(frequency / len(analyses)) if analyses else 0,
                competitor_coverage=competitor_coverage,
                opportunity_score=min(
                    (frequency / len(analyses)) * 2 if analyses else 0, 1.0
                ),
            )
            gaps.append(gap)
            self.log_debug(f"Discovered gap: {gap.gap_name}")

        await asyncio.sleep(0.3)
        return gaps

    def _analyze_emotion_distribution(
        self, analyses: List[CommentAnalysis]
    ) -> List[str]:
        """
        分析情感分佈和趨勢
        Analyze emotion distribution and trends.
        """
        self.log_debug("Analyzing emotion distribution")

        insights = []

        if not analyses:
            return insights

        total_positive = sum(
            1 for a in analyses if a.emotion == EmotionType.POSITIVE
        )
        total_negative = sum(
            1 for a in analyses if a.emotion == EmotionType.NEGATIVE
        )
        total_confused = sum(
            1 for a in analyses if a.emotion == EmotionType.CONFUSED
        )

        insights.append("=== 情感分佈 ===")
        insights.append(
            f"• 正面: {total_positive} ({(total_positive/len(analyses))*100:.1f}%)"
        )
        insights.append(
            f"• 負面: {total_negative} ({(total_negative/len(analyses))*100:.1f}%)"
        )
        insights.append(
            f"• 困惑: {total_confused} ({(total_confused/len(analyses))*100:.1f}%)"
        )

        if total_confused > len(analyses) * 0.2:
            insights.append("⚠️  高困惑率 - 建議製作澄清視頻或更詳細的教程")

        if total_negative > len(analyses) * 0.3:
            insights.append("⚠️  高負面率 - 建議檢查內容品質或尋求反饋")

        return insights

    def _suggest_improvements(self, gaps: List[ContentGap]) -> List[str]:
        """
        根據內容空隙提出改進建議
        Suggest improvements based on content gaps.
        """
        suggestions = []

        if not gaps:
            return suggestions

        suggestions.append("=== 內容改進建議 ===")

        # 按機會評分排序
        for gap in sorted(gaps, key=lambda g: g.opportunity_score, reverse=True)[:3]:
            suggestions.append(
                f"• 製作關於 '{gap.gap_name}' 的視頻 "
                f"(機會評分: {gap.opportunity_score:.2f}, "
                f"被要求 {gap.frequency} 次)"
            )

            if gap.competitor_coverage == "None":
                suggestions.append("  └─ 這是一個獨特的機會，競爭對手未涵蓋")
            elif gap.competitor_coverage == "Partial":
                suggestions.append("  └─ 可以通過提供更深入的內容來超越競爭對手")

        return suggestions

    def report(self) -> str:
        """
        生成受眾心理學家的詳細報告
        Generate detailed report from audience profiler analysis.
        """
        report = []
        report.append("=" * 70)
        report.append("受眾心理學家 (AUDIENCE PROFILER) 分析報告")
        report.append("=" * 70)
        report.append(f"報告時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        report.append("=== 評論分析統計 ===")
        report.append(f"分析的評論數: {len(self.analyzed_comments)}")

        if self.analyzed_comments:
            avg_sentiment = sum(
                c.sentiment_polarity for c in self.analyzed_comments
            ) / len(self.analyzed_comments)
            report.append(f"平均情感得分: {avg_sentiment:.2f} (範圍: -1 到 +1)")

        report.append("\n=== 情感分佈 ===")
        for emotion, count in sorted(
            self.emotion_distribution.items(),
            key=lambda x: x[1],
            reverse=True,
        ):
            percentage = (count / len(self.analyzed_comments) * 100) if self.analyzed_comments else 0
            report.append(f"• {emotion.value}: {count} ({percentage:.1f}%)")

        report.append("\n=== 受眾需求分佈 ===")
        for need, count in sorted(
            self.need_distribution.items(),
            key=lambda x: x[1],
            reverse=True,
        ):
            percentage = (count / len(self.analyzed_comments) * 100) if self.analyzed_comments else 0
            report.append(f"• {need.value}: {count} ({percentage:.1f}%)")

        report.append("\n=== 發現的內容空隙 ===")
        for gap in sorted(
            self.content_gaps, key=lambda g: g.opportunity_score, reverse=True
        )[:5]:
            report.append(
                f"• {gap.gap_name}: 評分 {gap.opportunity_score:.2f}, "
                f"頻率 {gap.frequency}"
            )

        report.append("\n=== 前 10 個熱門關鍵詞 ===")
        for i, keyword in enumerate(self.top_keywords[:10], 1):
            report.append(f"{i}. {keyword}")

        report.append("\n" + "=" * 70)

        return "\n".join(report)
