"""
Visual Critic - 視覺美學家
Analyzes thumbnails using vision models for composition, color psychology,
and clickbait scoring.

角色定位：
- 評估縮圖的視覺設計質量和有效性
- 分析色彩心理學應用和構圖規則
- 計算點擊誘餌程度評分（Clickbait Score）
- 識別成功縮圖的視覺特徵模式

Role Definition:
- Assess visual design quality and effectiveness of thumbnails
- Analyze color psychology and composition principles
- Calculate clickbait scoring for thumbnail appeal
- Identify visual feature patterns in successful thumbnails
"""

import asyncio
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from .base_agent import BaseAgent, AnalysisResult, retry_on_exception


class CompositionType(Enum):
    """構圖類型列舉"""
    RULE_OF_THIRDS = "三分法則"
    CENTERED = "居中構圖"
    ASYMMETRIC = "非對稱構圖"
    LEADING_LINES = "引導線"
    DEPTH = "深度景觀"


class ColorPalette(Enum):
    """色彩調色板類型"""
    WARM = "暖色"  # 紅、橙、黃
    COOL = "冷色"  # 藍、綠、紫
    NEUTRAL = "中性"  # 灰、黑、白
    HIGH_CONTRAST = "高對比"
    COMPLEMENTARY = "互補色"


@dataclass
class ThumbnailAnalysis:
    """縮圖分析結果數據結構"""
    video_id: str
    composition_type: CompositionType
    color_palette: ColorPalette
    contrast_score: float  # 0-1
    text_readability: float  # 0-1
    facial_expression_intensity: float  # 0-1
    clickbait_score: float  # 0-1 (越高越誇張)
    emotional_appeal: str  # positive, negative, neutral, surprise, fear
    color_harmony_score: float  # 0-1


class VisualCritic(BaseAgent):
    """
    視覺美學家智能體
    Analyzes visual design aspects of YouTube thumbnails.

    核心職責：
    1. 分析縮圖的構圖規則應用
    2. 評估色彩心理學效果
    3. 計算點擊誘餌程度
    4. 識別高性能縮圖的視覺特徵
    5. 提供具體的設計改進建議

    Core Responsibilities:
    1. Analyze composition rule application
    2. Evaluate color psychology effectiveness
    3. Calculate clickbait scoring
    4. Identify visual patterns in high-performing thumbnails
    5. Provide specific design improvement recommendations
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """初始化視覺美學家"""
        super().__init__("VisualCritic", config)
        self.analyzed_thumbnails: List[ThumbnailAnalysis] = []
        self.composition_patterns: Dict[CompositionType, int] = {}
        self.color_palette_distribution: Dict[ColorPalette, int] = {}
        self.log_info("VisualCritic agent initialized")

    @retry_on_exception(max_retries=3, delay=1.0)
    async def analyze(self, data: Dict[str, Any]) -> AnalysisResult:
        """
        分析視頻縮圖的視覺特徵
        Analyze visual characteristics of video thumbnails.

        Input data structure:
        {
            "video_ids": ["VIDxxx", "VIDyyy"],  # 要分析的視頻
            "thumbnail_urls": ["https://...", "https://..."],  # 縮圖URL列表
            "focus_metrics": ["composition", "color", "clickbait"]  # 關注的指標
        }
        """
        self.log_debug(f"Starting visual analysis with {len(data.get('video_ids', []))} videos")

        video_ids = data.get("video_ids", [])
        thumbnail_urls = data.get("thumbnail_urls", [])
        focus_metrics = data.get("focus_metrics", ["composition", "color", "clickbait"])

        try:
            # ================================================================
            # Step 1: 分析每個縮圖的視覺特徵
            # Step 1: Analyze visual features of each thumbnail
            # ================================================================
            thumbnail_analyses = await self._analyze_thumbnails(
                video_ids, thumbnail_urls
            )
            self.analyzed_thumbnails.extend(thumbnail_analyses)

            # ================================================================
            # Step 2: 識別構圖模式
            # Step 2: Identify composition patterns
            # ================================================================
            composition_insights = self._analyze_composition_patterns(thumbnail_analyses)

            # ================================================================
            # Step 3: 分析色彩心理學
            # Step 3: Analyze color psychology
            # ================================================================
            color_insights = self._analyze_color_psychology(thumbnail_analyses)

            # ================================================================
            # Step 4: 評估點擊誘餌程度
            # Step 4: Evaluate clickbait appeal
            # ================================================================
            clickbait_insights = self._analyze_clickbait_trends(thumbnail_analyses)

            # ================================================================
            # Step 5: 計算平均指標
            # Step 5: Calculate average metrics
            # ================================================================
            avg_contrast = sum(a.contrast_score for a in thumbnail_analyses) / len(
                thumbnail_analyses
            ) if thumbnail_analyses else 0
            avg_readability = sum(a.text_readability for a in thumbnail_analyses) / len(
                thumbnail_analyses
            ) if thumbnail_analyses else 0
            avg_clickbait = sum(a.clickbait_score for a in thumbnail_analyses) / len(
                thumbnail_analyses
            ) if thumbnail_analyses else 0

            # ================================================================
            # 計算 VCI (視頻競爭力指數)
            # Calculate VCI
            # ================================================================
            vci_score = self.calculate_vci(
                views=avg_contrast * 100000,  # 對比度作為基礎
                engagement_rate=avg_readability,
                publish_time_days=7,
                sentiment_score=avg_clickbait,
            )

            insights = composition_insights + color_insights + clickbait_insights

            result = AnalysisResult(
                agent_name=self.agent_name,
                timestamp=datetime.now().isoformat(),
                video_id=video_ids[0] if video_ids else None,
                metrics={
                    "thumbnails_analyzed": len(thumbnail_analyses),
                    "avg_contrast_score": round(avg_contrast, 3),
                    "avg_text_readability": round(avg_readability, 3),
                    "avg_clickbait_score": round(avg_clickbait, 3),
                    "dominant_composition": max(
                        self.composition_patterns.items(),
                        key=lambda x: x[1],
                        default=("Unknown", 0)
                    )[0].value if self.composition_patterns else "Unknown",
                    "dominant_color_palette": max(
                        self.color_palette_distribution.items(),
                        key=lambda x: x[1],
                        default=("Unknown", 0)
                    )[0].value if self.color_palette_distribution else "Unknown",
                },
                insights=insights,
                vci_score=vci_score,
                raw_data={
                    "thumbnail_scores": [
                        {
                            "video_id": a.video_id,
                            "composition": a.composition_type.value,
                            "contrast": a.contrast_score,
                            "clickbait_score": a.clickbait_score,
                            "emotional_appeal": a.emotional_appeal,
                        }
                        for a in thumbnail_analyses
                    ],
                    "composition_distribution": {
                        k.value: v for k, v in self.composition_patterns.items()
                    },
                    "color_distribution": {
                        k.value: v for k, v in self.color_palette_distribution.items()
                    },
                },
            )

            self.publish_result(result)
            self.cache_result(f"critic_{datetime.now().date()}", result)

            self.log_info("Visual analysis completed successfully")
            return result

        except Exception as e:
            self.log_error("Error during visual analysis", e)
            raise

    async def _analyze_thumbnails(
        self,
        video_ids: List[str],
        thumbnail_urls: List[str],
    ) -> List[ThumbnailAnalysis]:
        """
        分析每個縮圖的視覺特徵
        Analyze visual features of each thumbnail.

        In production, this would use a vision model API (OpenAI Vision, Claude Vision, etc.)
        """
        self.log_debug(f"Analyzing {len(video_ids)} thumbnails")

        analyses = []

        for i, video_id in enumerate(video_ids):
            # 模擬縮圖分析結果
            composition = [
                CompositionType.RULE_OF_THIRDS,
                CompositionType.CENTERED,
                CompositionType.ASYMMETRIC,
            ][i % 3]

            color_palette = [
                ColorPalette.WARM,
                ColorPalette.HIGH_CONTRAST,
                ColorPalette.COMPLEMENTARY,
            ][i % 3]

            analysis = ThumbnailAnalysis(
                video_id=video_id,
                composition_type=composition,
                color_palette=color_palette,
                contrast_score=0.75 + (i * 0.02),
                text_readability=0.82 + (i * 0.01),
                facial_expression_intensity=0.65 + (i * 0.03),
                clickbait_score=0.55 + (i * 0.04),
                emotional_appeal=["surprise", "positive", "fear"][i % 3],
                color_harmony_score=0.70 + (i * 0.02),
            )
            analyses.append(analysis)

            # 更新分佈統計
            self.composition_patterns[composition] = (
                self.composition_patterns.get(composition, 0) + 1
            )
            self.color_palette_distribution[color_palette] = (
                self.color_palette_distribution.get(color_palette, 0) + 1
            )

            self.log_debug(f"Analyzed thumbnail for {video_id}")

        await asyncio.sleep(0.5)  # 模擬API處理延遲
        return analyses

    def _analyze_composition_patterns(
        self, analyses: List[ThumbnailAnalysis]
    ) -> List[str]:
        """
        分析構圖模式並提供洞察
        Analyze composition patterns and provide insights.
        """
        self.log_debug("Analyzing composition patterns")

        insights = []

        if not analyses:
            return insights

        # 計算最常見的構圖類型
        composition_counts = {}
        for analysis in analyses:
            comp = analysis.composition_type
            composition_counts[comp] = composition_counts.get(comp, 0) + 1

        most_common = max(composition_counts.items(), key=lambda x: x[1])
        insights.append(
            f"最常見的構圖: {most_common[0].value} "
            f"({most_common[1]}/{len(analyses)} 縮圖)"
        )

        # 找到對比度最高的縮圖類型
        high_contrast_compositions = {}
        for analysis in analyses:
            if analysis.contrast_score > 0.8:
                comp = analysis.composition_type
                high_contrast_compositions[comp] = (
                    high_contrast_compositions.get(comp, 0) + 1
                )

        if high_contrast_compositions:
            best_for_contrast = max(
                high_contrast_compositions.items(), key=lambda x: x[1]
            )
            insights.append(
                f"高對比度最佳選擇: {best_for_contrast[0].value} "
                f"({best_for_contrast[1]} 個高分縮圖)"
            )

        return insights

    def _analyze_color_psychology(
        self, analyses: List[ThumbnailAnalysis]
    ) -> List[str]:
        """
        分析色彩心理學應用效果
        Analyze color psychology application effectiveness.
        """
        self.log_debug("Analyzing color psychology")

        insights = []

        if not analyses:
            return insights

        # 按色彩調色板分組分析
        color_groups = {}
        for analysis in analyses:
            palette = analysis.color_palette
            if palette not in color_groups:
                color_groups[palette] = []
            color_groups[palette].append(analysis)

        for palette, group in color_groups.items():
            avg_readability = sum(a.text_readability for a in group) / len(group)
            avg_harmony = sum(a.color_harmony_score for a in group) / len(group)
            insights.append(
                f"{palette.value}: 平均可讀性 {avg_readability:.2%}, "
                f"色彩和諧 {avg_harmony:.2%}"
            )

        # 找到最受歡迎的色彩組合
        best_palette = max(
            ((p, sum(a.clickbait_score for a in g) / len(g))
             for p, g in color_groups.items()),
            key=lambda x: x[1],
            default=(None, 0)
        )

        if best_palette[0]:
            insights.append(f"最佳點擊吸引力色彩: {best_palette[0].value}")

        return insights

    def _analyze_clickbait_trends(
        self, analyses: List[ThumbnailAnalysis]
    ) -> List[str]:
        """
        分析點擊誘餌程度趨勢
        Analyze clickbait score trends and patterns.
        """
        self.log_debug("Analyzing clickbait trends")

        insights = []

        if not analyses:
            return insights

        clickbait_scores = [a.clickbait_score for a in analyses]
        avg_clickbait = sum(clickbait_scores) / len(clickbait_scores)
        max_clickbait = max(clickbait_scores)
        min_clickbait = min(clickbait_scores)

        insights.append(f"平均誘餌程度: {avg_clickbait:.2%}")
        insights.append(
            f"誘餌程度範圍: {min_clickbait:.2%} - {max_clickbait:.2%}"
        )

        # 分析情感訴求
        emotional_distribution = {}
        for analysis in analyses:
            emotion = analysis.emotional_appeal
            emotional_distribution[emotion] = (
                emotional_distribution.get(emotion, 0) + 1
            )

        top_emotion = max(
            emotional_distribution.items(), key=lambda x: x[1]
        )
        insights.append(
            f"最常見的情感訴求: {top_emotion[0]} "
            f"({top_emotion[1]}/{len(analyses)})"
        )

        return insights

    def report(self) -> str:
        """
        生成視覺美學家的詳細報告
        Generate detailed report from visual critic analysis.
        """
        report = []
        report.append("=" * 70)
        report.append("視覺美學家 (VISUAL CRITIC) 分析報告")
        report.append("=" * 70)
        report.append(f"報告時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        report.append("=== 分析的縮圖統計 ===")
        report.append(f"總分析縮圖數: {len(self.analyzed_thumbnails)}")

        if self.analyzed_thumbnails:
            avg_contrast = sum(
                a.contrast_score for a in self.analyzed_thumbnails
            ) / len(self.analyzed_thumbnails)
            avg_clickbait = sum(
                a.clickbait_score for a in self.analyzed_thumbnails
            ) / len(self.analyzed_thumbnails)
            report.append(f"平均對比度: {avg_contrast:.2%}")
            report.append(f"平均點擊誘餌程度: {avg_clickbait:.2%}")

        report.append("\n=== 構圖分佈 ===")
        for comp_type, count in sorted(
            self.composition_patterns.items(),
            key=lambda x: x[1],
            reverse=True,
        ):
            report.append(f"• {comp_type.value}: {count} 個")

        report.append("\n=== 色彩調色板分佈 ===")
        for palette, count in sorted(
            self.color_palette_distribution.items(),
            key=lambda x: x[1],
            reverse=True,
        ):
            report.append(f"• {palette.value}: {count} 個")

        report.append("\n" + "=" * 70)

        return "\n".join(report)
