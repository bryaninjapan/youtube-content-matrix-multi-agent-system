"""
Script Architect - 腳本解構師
Extracts transcripts via yt-dlp, analyzes Hook-Body-CTA structure and pacing.

角色定位：
- 使用 yt-dlp 從 YouTube 視頻提取字幕/轉錄文本
- 分析視頻開頭的 Hook（吸引）結構（前10秒）
- 分析視頻主體結構和論點流程
- 識別 CTA（行動呼籲）位置和有效性
- 評估視頻節奏和內容密度

Role Definition:
- Extract transcripts from YouTube videos using yt-dlp
- Analyze Hook structure in opening 10 seconds
- Analyze Body structure and argument flow
- Identify CTA (Call-to-Action) placement and effectiveness
- Evaluate video pacing and content density
"""

import asyncio
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from .base_agent import BaseAgent, AnalysisResult, retry_on_exception


class HookType(Enum):
    """Hook 類型列舉"""
    QUESTION = "提問式"  # 開頭提出問題
    CURIOSITY_GAP = "好奇心間隙"  # 製造懸念
    BOLD_STATEMENT = "大膽聲明"  # 爭議性陳述
    PATTERN_INTERRUPT = "打破模式"  # 吸引注意力
    STORYTELLING = "故事開場"  # 敘述故事


class BodyStructure(Enum):
    """視頻主體結構類型"""
    LINEAR = "線性敘述"  # 按順序展開
    PROBLEM_SOLUTION = "問題-解決"  # 提出問題，提供解決方案
    MULTI_POINT = "多點論述"  # 列舉多個要點
    NARRATIVE = "敘事結構"  # 基於故事線
    EDUCATIONAL = "教育式"  # 課程式教學


class CTAType(Enum):
    """行動呼籲（CTA）類型"""
    SUBSCRIBE = "訂閱頻道"
    LIKE = "點讚"
    COMMENT = "評論"
    CLICK_LINK = "點擊連結"
    WATCH_NEXT = "觀看下一個"
    SHARE = "分享"


@dataclass
class ScriptAnalysis:
    """腳本分析結果數據結構"""
    video_id: str
    total_duration_seconds: float
    hook_type: HookType
    hook_quality_score: float  # 0-1
    body_structure: BodyStructure
    body_pacing_score: float  # 0-1 (越高越節奏緊湊)
    cta_count: int
    cta_types: List[CTAType]
    cta_placement_score: float  # 0-1
    content_density: float  # 字數/時間
    engagement_momentum: float  # 從開頭到結尾的參與度變化


class ScriptArchitect(BaseAgent):
    """
    腳本解構師智能體
    Analyzes video scripts and narrative structure.

    核心職責：
    1. 從 YouTube 提取視頻轉錄文本
    2. 分析開頭 Hook 的有效性
    3. 評估視頻主體結構和流程
    4. 識別和評估 CTA 策略
    5. 計算視頻節奏和內容密度
    6. 提供腳本改進建議

    Core Responsibilities:
    1. Extract video transcripts from YouTube
    2. Analyze opening Hook effectiveness
    3. Evaluate Body structure and flow
    4. Identify and assess CTA strategy
    5. Calculate pacing and content density
    6. Provide script improvement recommendations
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """初始化腳本解構師"""
        super().__init__("ScriptArchitect", config)
        self.analyzed_scripts: List[ScriptAnalysis] = []
        self.hook_effectiveness: Dict[HookType, float] = {}
        self.body_structure_distribution: Dict[BodyStructure, int] = {}
        self.cta_strategy_patterns: Dict[CTAType, int] = {}
        self.log_info("ScriptArchitect agent initialized")

    @retry_on_exception(max_retries=3, delay=1.0)
    async def analyze(self, data: Dict[str, Any]) -> AnalysisResult:
        """
        分析視頻腳本和敘述結構
        Analyze video script and narrative structure.

        Input data structure:
        {
            "video_ids": ["VIDxxx", "VIDyyy"],  # 要分析的視頻
            "video_urls": ["https://...", "https://..."],  # YouTube URLs
            "extract_transcript": True,  # 是否提取完整轉錄
            "focus_areas": ["hook", "pacing", "cta"]  # 關注的方面
        }
        """
        self.log_debug(f"Starting script analysis for {len(data.get('video_ids', []))} videos")

        video_ids = data.get("video_ids", [])
        video_urls = data.get("video_urls", [])
        extract_transcript = data.get("extract_transcript", True)

        try:
            # ================================================================
            # Step 1: 從 YouTube 提取轉錄文本（模擬）
            # Step 1: Extract transcripts from YouTube (simulated)
            # ================================================================
            transcripts = await self._extract_transcripts(
                video_ids, video_urls, extract_transcript
            )

            # ================================================================
            # Step 2: 分析每個腳本的結構
            # Step 2: Analyze structure of each script
            # ================================================================
            script_analyses = await self._analyze_scripts(video_ids, transcripts)
            self.analyzed_scripts.extend(script_analyses)

            # ================================================================
            # Step 3: 分析 Hook 策略
            # Step 3: Analyze Hook strategies
            # ================================================================
            hook_insights = self._analyze_hooks(script_analyses)

            # ================================================================
            # Step 4: 分析 Body 結構
            # Step 4: Analyze Body structure
            # ================================================================
            body_insights = self._analyze_body_structures(script_analyses)

            # ================================================================
            # Step 5: 分析 CTA 策略
            # Step 5: Analyze CTA strategies
            # ================================================================
            cta_insights = self._analyze_cta_strategies(script_analyses)

            # ================================================================
            # Step 6: 計算平均指標
            # Step 6: Calculate average metrics
            # ================================================================
            avg_hook_quality = sum(
                s.hook_quality_score for s in script_analyses
            ) / len(script_analyses) if script_analyses else 0
            avg_pacing = sum(
                s.body_pacing_score for s in script_analyses
            ) / len(script_analyses) if script_analyses else 0
            avg_cta_placement = sum(
                s.cta_placement_score for s in script_analyses
            ) / len(script_analyses) if script_analyses else 0

            # ================================================================
            # 計算 VCI (視頻競爭力指數)
            # Calculate VCI
            # ================================================================
            vci_score = self.calculate_vci(
                views=avg_hook_quality * 100000,
                engagement_rate=avg_cta_placement,
                publish_time_days=7,
                sentiment_score=avg_pacing,
            )

            insights = hook_insights + body_insights + cta_insights

            result = AnalysisResult(
                agent_name=self.agent_name,
                timestamp=datetime.now().isoformat(),
                video_id=video_ids[0] if video_ids else None,
                metrics={
                    "scripts_analyzed": len(script_analyses),
                    "avg_hook_quality": round(avg_hook_quality, 3),
                    "avg_body_pacing": round(avg_pacing, 3),
                    "avg_cta_placement": round(avg_cta_placement, 3),
                    "total_cta_count": sum(s.cta_count for s in script_analyses),
                    "avg_content_density": round(
                        sum(s.content_density for s in script_analyses) / len(script_analyses)
                        if script_analyses else 0,
                        2
                    ),
                },
                insights=insights,
                vci_score=vci_score,
                raw_data={
                    "script_scores": [
                        {
                            "video_id": s.video_id,
                            "hook_type": s.hook_type.value,
                            "hook_quality": s.hook_quality_score,
                            "body_structure": s.body_structure.value,
                            "pacing": s.body_pacing_score,
                            "cta_count": s.cta_count,
                            "cta_types": [cta.value for cta in s.cta_types],
                        }
                        for s in script_analyses
                    ],
                    "hook_distribution": {
                        k.value: v for k, v in self.hook_effectiveness.items()
                    },
                    "body_structure_distribution": {
                        k.value: v for k, v in self.body_structure_distribution.items()
                    },
                },
            )

            self.publish_result(result)
            self.cache_result(f"architect_{datetime.now().date()}", result)

            self.log_info("Script analysis completed successfully")
            return result

        except Exception as e:
            self.log_error("Error during script analysis", e)
            raise

    async def _extract_transcripts(
        self,
        video_ids: List[str],
        video_urls: List[str],
        extract: bool,
    ) -> Dict[str, str]:
        """
        模擬使用 yt-dlp 從 YouTube 提取轉錄文本
        Simulate extracting transcripts from YouTube using yt-dlp.

        In production, this would use:
        - yt-dlp library to download subtitle files
        - Google Speech-to-Text API if subtitles unavailable
        """
        self.log_debug(
            f"Extracting transcripts for {len(video_ids)} videos (extract={extract})"
        )

        transcripts = {}

        # 模擬轉錄文本
        sample_transcript = """
        嗨各位觀眾，我是你們的主持人。
        今天我想和你們分享一個改變遊戲規則的想法。

        你是否曾經想知道為什麼有些創作者成功，而有些則失敗？
        答案可能比你想像的要簡單。

        首先，我要強調的是內容品質。
        一個好的內容必須...

        接下來讓我們看看具體例子。

        現在回到我們的主題。

        總結一下，我們學到了三個關鍵點。

        如果你喜歡這個視頻，請點讚並訂閱頻道。
        在下面留言告訴我你的想法。
        """

        for i, video_id in enumerate(video_ids):
            # 模擬不同長度的轉錄
            transcripts[video_id] = sample_transcript * (i + 1)
            self.log_debug(f"Extracted transcript for {video_id}")

        await asyncio.sleep(0.5)  # 模擬 API 調用延遲
        return transcripts

    async def _analyze_scripts(
        self,
        video_ids: List[str],
        transcripts: Dict[str, str],
    ) -> List[ScriptAnalysis]:
        """
        分析每個腳本的結構和特徵
        Analyze structure and characteristics of each script.
        """
        self.log_debug(f"Analyzing {len(video_ids)} scripts")

        analyses = []

        for i, video_id in enumerate(video_ids):
            transcript = transcripts.get(video_id, "")

            # 模擬腳本分析結果
            hook_type = [
                HookType.QUESTION,
                HookType.CURIOSITY_GAP,
                HookType.PATTERN_INTERRUPT,
            ][i % 3]

            body_structure = [
                BodyStructure.LINEAR,
                BodyStructure.PROBLEM_SOLUTION,
                BodyStructure.MULTI_POINT,
            ][i % 3]

            cta_types = [
                [CTAType.SUBSCRIBE, CTAType.LIKE],
                [CTAType.COMMENT, CTAType.CLICK_LINK],
                [CTAType.SHARE, CTAType.WATCH_NEXT],
            ][i % 3]

            # 更新分佈統計
            self.hook_effectiveness[hook_type] = (
                self.hook_effectiveness.get(hook_type, 0.7) + 0.05
            )
            self.body_structure_distribution[body_structure] = (
                self.body_structure_distribution.get(body_structure, 0) + 1
            )
            for cta in cta_types:
                self.cta_strategy_patterns[cta] = (
                    self.cta_strategy_patterns.get(cta, 0) + 1
                )

            total_duration = 300 + (i * 60)  # 5-15 分鐘
            analysis = ScriptAnalysis(
                video_id=video_id,
                total_duration_seconds=total_duration,
                hook_type=hook_type,
                hook_quality_score=0.75 + (i * 0.05),
                body_structure=body_structure,
                body_pacing_score=0.70 + (i * 0.03),
                cta_count=2 + i,
                cta_types=cta_types,
                cta_placement_score=0.65 + (i * 0.08),
                content_density=len(transcript.split()) / (total_duration / 60) if total_duration else 0,
                engagement_momentum=0.60 + (i * 0.05),
            )
            analyses.append(analysis)

            self.log_debug(f"Analyzed script for {video_id}")

        await asyncio.sleep(0.3)
        return analyses

    def _analyze_hooks(self, analyses: List[ScriptAnalysis]) -> List[str]:
        """
        分析 Hook 策略和有效性
        Analyze Hook strategies and effectiveness.
        """
        self.log_debug("Analyzing Hook strategies")

        insights = []

        if not analyses:
            return insights

        # 統計最常見的 Hook 類型
        hook_counts = {}
        for analysis in analyses:
            hook = analysis.hook_type
            hook_counts[hook] = hook_counts.get(hook, 0) + 1

        most_common_hook = max(hook_counts.items(), key=lambda x: x[1])
        insights.append(
            f"最常見的 Hook 類型: {most_common_hook[0].value} "
            f"({most_common_hook[1]}/{len(analyses)})"
        )

        # 找到最有效的 Hook 類型
        best_hook = max(
            self.hook_effectiveness.items(), key=lambda x: x[1], default=(None, 0)
        )
        if best_hook[0]:
            insights.append(
                f"最有效的 Hook: {best_hook[0].value} (有效性評分: {best_hook[1]:.2f})"
            )

        avg_hook_quality = sum(a.hook_quality_score for a in analyses) / len(analyses)
        insights.append(f"平均 Hook 品質: {avg_hook_quality:.2%}")

        return insights

    def _analyze_body_structures(self, analyses: List[ScriptAnalysis]) -> List[str]:
        """
        分析視頻主體結構和節奏
        Analyze Body structure and pacing.
        """
        self.log_debug("Analyzing Body structures")

        insights = []

        if not analyses:
            return insights

        # 統計各種主體結構
        for body_type, count in sorted(
            self.body_structure_distribution.items(),
            key=lambda x: x[1],
            reverse=True,
        ):
            insights.append(f"常見結構: {body_type.value} ({count} 個視頻)")

        avg_pacing = sum(a.body_pacing_score for a in analyses) / len(analyses)
        insights.append(f"平均節奏評分: {avg_pacing:.2%}")

        # 找到節奏最好的視頻類型
        best_pacing_analyses = sorted(
            analyses, key=lambda a: a.body_pacing_score, reverse=True
        )[:3]

        if best_pacing_analyses:
            insights.append("最佳節奏視頻的特徵:")
            for analysis in best_pacing_analyses:
                insights.append(
                    f"  - {analysis.video_id}: {analysis.body_structure.value}, "
                    f"節奏 {analysis.body_pacing_score:.2%}"
                )

        return insights

    def _analyze_cta_strategies(self, analyses: List[ScriptAnalysis]) -> List[str]:
        """
        分析行動呼籲（CTA）策略
        Analyze Call-to-Action (CTA) strategies.
        """
        self.log_debug("Analyzing CTA strategies")

        insights = []

        if not analyses:
            return insights

        # 統計 CTA 類型分佈
        insights.append("=== CTA 類型分佈 ===")
        for cta_type, count in sorted(
            self.cta_strategy_patterns.items(),
            key=lambda x: x[1],
            reverse=True,
        ):
            insights.append(f"• {cta_type.value}: {count} 次")

        # CTA 數量統計
        avg_cta_count = sum(a.cta_count for a in analyses) / len(analyses)
        insights.append(f"平均 CTA 數量: {avg_cta_count:.1f} 個/視頻")

        avg_cta_placement = sum(a.cta_placement_score for a in analyses) / len(analyses)
        insights.append(f"平均 CTA 放置效果: {avg_cta_placement:.2%}")

        # CTA 時機分析
        insights.append("\nCTA 時機建議:")
        insights.append("• 開頭: 設置期望 (20-30 秒)")
        insights.append("• 中間: 自然過渡 (1/3 處)")
        insights.append("• 結尾: 強烈呼籲 (最後 30 秒)")

        return insights

    def report(self) -> str:
        """
        生成腳本解構師的詳細報告
        Generate detailed report from script architect analysis.
        """
        report = []
        report.append("=" * 70)
        report.append("腳本解構師 (SCRIPT ARCHITECT) 分析報告")
        report.append("=" * 70)
        report.append(f"報告時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        report.append("=== 分析的腳本統計 ===")
        report.append(f"總分析視頻數: {len(self.analyzed_scripts)}")

        if self.analyzed_scripts:
            avg_hook = sum(
                a.hook_quality_score for a in self.analyzed_scripts
            ) / len(self.analyzed_scripts)
            avg_pacing = sum(
                a.body_pacing_score for a in self.analyzed_scripts
            ) / len(self.analyzed_scripts)
            avg_duration = sum(
                a.total_duration_seconds for a in self.analyzed_scripts
            ) / len(self.analyzed_scripts)

            report.append(f"平均視頻長度: {avg_duration / 60:.1f} 分鐘")
            report.append(f"平均 Hook 品質: {avg_hook:.2%}")
            report.append(f"平均節奏評分: {avg_pacing:.2%}")
            report.append(f"總 CTA 數量: {sum(a.cta_count for a in self.analyzed_scripts)}")

        report.append("\n=== Hook 類型分佈 ===")
        for hook_type, effectiveness in sorted(
            self.hook_effectiveness.items(),
            key=lambda x: x[1],
            reverse=True,
        ):
            report.append(f"• {hook_type.value}: 有效性 {effectiveness:.2f}")

        report.append("\n=== Body 結構分佈 ===")
        for body_type, count in sorted(
            self.body_structure_distribution.items(),
            key=lambda x: x[1],
            reverse=True,
        ):
            report.append(f"• {body_type.value}: {count} 個")

        report.append("\n=== CTA 策略分佈 ===")
        for cta_type, count in sorted(
            self.cta_strategy_patterns.items(),
            key=lambda x: x[1],
            reverse=True,
        )[:5]:
            report.append(f"• {cta_type.value}: {count} 次")

        report.append("\n" + "=" * 70)

        return "\n".join(report)
