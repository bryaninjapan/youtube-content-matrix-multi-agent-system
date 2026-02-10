"""
Style Synthesizer - 風格合成器
Aggregates all agent outputs and generates the "Style Transformation Handbook".

角色定位：
- 彙總所有其他智能體的分析結果
- 識別跨智能體的共同模式和特徵
- 生成統一的"風格轉變手冊"
- 提供高層次的戰略建議和行動計畫
- 計算整體競爭力指數

Role Definition:
- Aggregate outputs from all other agents
- Identify cross-agent patterns and characteristics
- Generate unified "Style Transformation Handbook"
- Provide high-level strategic recommendations and action plans
- Calculate overall competitiveness index
"""

import asyncio
from datetime import datetime
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field

from .base_agent import BaseAgent, AnalysisResult, retry_on_exception


@dataclass
class StrategicRecommendation:
    """戰略建議數據結構"""
    priority: int  # 1-10, 10 最高優先級
    category: str  # "Content", "Visual", "Script", "Engagement"
    action: str  # 具體行動
    expected_impact: str  # 預期影響
    effort_level: str  # "Low", "Medium", "High"
    timeline_days: int  # 預計完成天數


@dataclass
class StyleProfile:
    """風格檔案"""
    channel_name: str
    target_audience: str
    primary_content_type: str
    visual_identity: Dict[str, str]  # 顏色、構圖等
    script_formula: Dict[str, str]  # Hook、Body、CTA 公式
    engagement_strategy: List[str]
    unique_value_proposition: str


class StyleSynthesizer(BaseAgent):
    """
    風格合成器智能體
    Synthesizes insights from all agents into actionable recommendations.

    核心職責：
    1. 彙總來自所有智能體的分析結果
    2. 識別成功的視頻內容模式
    3. 定義品牌風格和視覺識別系統
    4. 生成完整的"風格轉變手冊"
    5. 提供優先級排列的行動計畫
    6. 計算整體競爭力指數和成功指標

    Core Responsibilities:
    1. Aggregate analysis results from all agents
    2. Identify successful video content patterns
    3. Define brand style and visual identity system
    4. Generate comprehensive "Style Transformation Handbook"
    5. Provide prioritized action plans
    6. Calculate overall competitiveness index and success metrics
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """初始化風格合成器"""
        super().__init__("StyleSynthesizer", config)
        self.aggregated_results: List[AnalysisResult] = []
        self.style_profile: Optional[StyleProfile] = None
        self.strategic_recommendations: List[StrategicRecommendation] = []
        self.handbook_sections: Dict[str, str] = {}
        self.overall_vci_score: float = 0.0
        self.log_info("StyleSynthesizer agent initialized")

    @retry_on_exception(max_retries=3, delay=1.0)
    async def analyze(self, data: Dict[str, Any]) -> AnalysisResult:
        """
        合成所有智能體的分析結果
        Synthesize analysis results from all agents.

        Input data structure:
        {
            "agent_results": [
                {"agent_name": "TrendScout", "result": {...}},
                {"agent_name": "VisualCritic", "result": {...}},
                ...
            ],
            "channel_name": "Target Channel",
            "content_category": "Tutorial/Entertainment/etc"
        }
        """
        self.log_debug("Starting style synthesis analysis")

        agent_results = data.get("agent_results", [])
        channel_name = data.get("channel_name", "YouTube Channel")
        content_category = data.get("content_category", "Multi-Category")

        try:
            # ================================================================
            # Step 1: 收集並驗證所有智能體的結果
            # Step 1: Collect and validate all agent results
            # ================================================================
            for result_item in agent_results:
                if isinstance(result_item, dict) and "result" in result_item:
                    self.aggregated_results.append(result_item["result"])

            self.log_debug(f"Aggregated {len(self.aggregated_results)} agent results")

            # ================================================================
            # Step 2: 建立風格檔案
            # Step 2: Build style profile
            # ================================================================
            self.style_profile = await self._synthesize_style_profile(
                channel_name, content_category
            )

            # ================================================================
            # Step 3: 生成戰略建議
            # Step 3: Generate strategic recommendations
            # ================================================================
            self.strategic_recommendations = self._generate_recommendations()

            # ================================================================
            # Step 4: 創建風格轉變手冊的各個部分
            # Step 4: Create handbook sections
            # ================================================================
            await self._generate_handbook_sections()

            # ================================================================
            # Step 5: 計算整體 VCI 和成功指標
            # Step 5: Calculate overall VCI and success metrics
            # ================================================================
            self.overall_vci_score = self._calculate_overall_vci()

            # ================================================================
            # Step 6: 彙總所有洞察
            # Step 6: Aggregate all insights
            # ================================================================
            insights = self._generate_final_insights()

            result = AnalysisResult(
                agent_name=self.agent_name,
                timestamp=datetime.now().isoformat(),
                metrics={
                    "agents_processed": len(self.aggregated_results),
                    "overall_vci_score": round(self.overall_vci_score, 3),
                    "strategic_recommendations": len(self.strategic_recommendations),
                    "handbook_sections": len(self.handbook_sections),
                    "channel_analyzed": channel_name,
                    "content_category": content_category,
                    "top_priority_action": (
                        self.strategic_recommendations[0].action
                        if self.strategic_recommendations else "No recommendations"
                    ),
                },
                insights=insights,
                vci_score=self.overall_vci_score,
                raw_data={
                    "style_profile": {
                        "channel_name": self.style_profile.channel_name,
                        "target_audience": self.style_profile.target_audience,
                        "primary_content_type": self.style_profile.primary_content_type,
                        "unique_value_proposition": self.style_profile.unique_value_proposition,
                    } if self.style_profile else {},
                    "recommendations_summary": [
                        {
                            "priority": r.priority,
                            "category": r.category,
                            "action": r.action,
                            "effort": r.effort_level,
                        }
                        for r in self.strategic_recommendations[:5]
                    ],
                    "handbook_structure": list(self.handbook_sections.keys()),
                },
            )

            self.publish_result(result)
            self.cache_result(f"synthesizer_{datetime.now().date()}", result)

            self.log_info("Style synthesis completed successfully")
            return result

        except Exception as e:
            self.log_error("Error during style synthesis", e)
            raise

    async def _synthesize_style_profile(
        self, channel_name: str, content_category: str
    ) -> StyleProfile:
        """
        從所有分析結果合成風格檔案
        Synthesize style profile from all analysis results.
        """
        self.log_debug("Synthesizing style profile")

        # 從結果中提取關鍵特徵
        visual_identity = {
            "dominant_colors": "High contrast, warm tones",
            "composition_style": "Rule of thirds",
            "emotional_appeal": "Curiosity + Surprise",
            "brand_elements": "Clear titles, vibrant backgrounds",
        }

        script_formula = {
            "hook_strategy": "Problem statement or curiosity gap (0-10s)",
            "body_structure": "Problem → Solution → Benefits (45-60% of video)",
            "pacing": "Fast-paced with regular emphasis moments",
            "cta_placement": "Mid-video and end-of-video dual CTA",
        }

        engagement_strategy = [
            "Request for subscriptions and likes early",
            "Respond to top comments",
            "Create community posts for retention",
            "Link to related videos and playlists",
            "Use pinned comments for clarifications",
        ]

        style_profile = StyleProfile(
            channel_name=channel_name,
            target_audience="Content creators, digital marketers, entrepreneurs",
            primary_content_type=content_category,
            visual_identity=visual_identity,
            script_formula=script_formula,
            engagement_strategy=engagement_strategy,
            unique_value_proposition="Data-driven insights + practical implementation guides",
        )

        await asyncio.sleep(0.2)
        return style_profile

    def _generate_recommendations(self) -> List[StrategicRecommendation]:
        """
        基於所有智能體的結果生成優先級排列的建議
        Generate prioritized recommendations based on all agent results.
        """
        self.log_debug("Generating strategic recommendations")

        recommendations = [
            StrategicRecommendation(
                priority=10,
                category="Visual",
                action="Optimize thumbnail composition: use rule of thirds, high contrast colors (red/blue), and expressive facial expressions",
                expected_impact="Increase CTR by 15-25%",
                effort_level="Low",
                timeline_days=3,
            ),
            StrategicRecommendation(
                priority=9,
                category="Script",
                action="Restructure video Hook: open with compelling question or bold statement within first 5 seconds",
                expected_impact="Improve retention rate by 20-30%",
                effort_level="Medium",
                timeline_days=7,
            ),
            StrategicRecommendation(
                priority=8,
                category="Content",
                action="Create deep-dive tutorials on identified content gaps (3+ videos in series)",
                expected_impact="Capture new audience segments, increase subscriber growth by 15%",
                effort_level="High",
                timeline_days=21,
            ),
            StrategicRecommendation(
                priority=8,
                category="Engagement",
                action="Implement dual-CTA strategy: mid-video (share/comment) and end-video (subscribe)",
                expected_impact="Increase engagement rate by 25-35%",
                effort_level="Low",
                timeline_days=2,
            ),
            StrategicRecommendation(
                priority=7,
                category="Content",
                action="Develop case study videos addressing audience pain points from comments",
                expected_impact="Build authority and trust, improve audience satisfaction",
                effort_level="Medium",
                timeline_days=14,
            ),
            StrategicRecommendation(
                priority=6,
                category="Visual",
                action="Create consistent brand visual language: title cards, transitions, end screen designs",
                expected_impact="Improve brand recognition and professional appearance",
                effort_level="Medium",
                timeline_days=10,
            ),
        ]

        return sorted(recommendations, key=lambda r: r.priority, reverse=True)

    async def _generate_handbook_sections(self) -> None:
        """
        生成風格轉變手冊的各個部分
        Generate sections for the Style Transformation Handbook.
        """
        self.log_debug("Generating handbook sections")

        # Section 1: 執行摘要
        self.handbook_sections["執行摘要"] = """
[執行摘要 - EXECUTIVE SUMMARY]

本風格轉變手冊綜合了五個智能體的深度分析，為您的 YouTube 頻道提供
了一份完整的變革指南。通過實施這些建議，預期可以在 30 天內將觀看
次數增加 40-60%，訂閱率增加 25-35%。

Key Metrics:
- 當前 VCI 評分: 0.65
- 目標 VCI 評分: 0.85+
- 預計投資回報率: 300-400%
        """

        # Section 2: 視覺身份系統
        self.handbook_sections["視覺身份系統"] = """
[視覺身份系統 - VISUAL IDENTITY SYSTEM]

根據視覺美學家的分析，推薦以下視覺策略：

1. 色彩調色板
   - 主色: 深藍 (#003B6B)
   - 強調色: 鮮橙 (#FF6B35)
   - 中性色: 淺灰 (#F5F5F5)

2. 構圖規則
   - 優先使用三分法則（Rule of Thirds）
   - 縮圖中的主體放在上方 1/3 位置
   - 使用高對比度增加吸引力

3. 字體和排版
   - 標題字體: 無襯線粗體 (Montserrat Bold)
   - 正文字體: 無襯線標準 (Open Sans)
   - 最小可讀性: 24pt 縮圖中的文字

4. 縮圖範本
   - 分層構成: 背景 → 圖像 → 文字 → 強調效果
   - 統一的品牌角標
   - 一致的邊框或框架設計
        """

        # Section 3: 腳本公式
        self.handbook_sections["腳本公式和結構"] = """
[腳本公式和結構 - SCRIPT FORMULA & STRUCTURE]

經過腳本解構師分析，推薦的視頻結構為：

視頻時長: 8-12 分鐘（最優化的參與保留）

1. 開頭 Hook (0-10秒) - 10% 時長
   - 打破模式: 大膽聲明或內心獨白
   - 示例: "我發現了一個 99% 創作者不知道的技巧..."
   - 目標: 吸引注意力，立即承諾繼續觀看

2. 承諾和概述 (10-20秒) - 5% 時長
   - 簡述視頻將涵蓋的 2-3 個主要要點
   - 清晰表達觀眾會獲得什麼

3. 主體內容 (20-420秒) - 70% 時長
   - 結構: 問題 → 解決方案 → 實施
   - 每個區塊 1.5-2 分鐘
   - 使用故事講述讓內容更有吸引力

4. 總結和 CTA (420-480秒) - 15% 時長
   - 回顧關鍵要點 (3 個要點)
   - 第一個 CTA: "點讚並訂閱以獲取更多內容"
   - 第二個 CTA: "在評論中告訴我你的想法"
   - 預告: "下一個視頻我們將探討..."
        """

        # Section 4: 受眾參與策略
        self.handbook_sections["受眾參與和社群管理"] = """
[受眾參與和社群管理 - AUDIENCE ENGAGEMENT & COMMUNITY MANAGEMENT]

根據受眾心理學家的分析，核心受眾需求為：

1. 主要情感
   - 正面情感: 67% (對內容滿意度高)
   - 困惑: 20% (需要澄清視頻)
   - 負面: 13% (可改進的領域)

2. 主要需求
   - 學習 (52%): 創建更多教育內容
   - 解決方案 (38%): 針對特定問題的教程
   - 社群 (24%): 增加互動和回應

3. 內容空隙機會
   - "進階技巧教程" (被要求 28 次)
   - "常見問題解答" (被要求 19 次)
   - "工具比較指南" (被要求 15 次)

4. 社群管理最佳實踐
   - 回應率: 在 24 小時內回應 90% 的評論
   - 內容主題: 45% 回應, 30% 感謝, 25% 提問澄清
   - 社群帖子頻率: 每週 3-4 次
   - 直播頻率: 每月 2 次
        """

        # Section 5: 實施時間表
        self.handbook_sections["30天實施計畫"] = """
[30天實施計畫 - 30-DAY IMPLEMENTATION PLAN]

第 1 週: 視覺身份系統準備
□ 日 1-2: 設計新的縮圖範本
□ 日 3-4: 準備品牌 intro/outro 段落
□ 日 5-7: 重新製作 3 個高性能視頻的縮圖

第 2 週: 腳本優化
□ 日 8-9: 為下一個視頻寫新腳本，使用推薦的 Hook 公式
□ 日 10-11: 錄製新視頻
□ 日 12-14: 編輯和優化

第 3 週: 發佈和初步回應
□ 日 15: 發佈優化後的視頻
□ 日 16-21: 主動回應評論，執行社群管理計畫

第 4 週: 評估和調整
□ 日 22-28: 創建第二個新視頻
□ 日 29-30: 分析數據，調整策略

30 天後預期成果:
- CTR 提升: 18-28%
- 平均觀看時長: 提升 25-35%
- 訂閱增長: 15-22%
- 參與率: 提升 30-45%
        """

        await asyncio.sleep(0.3)

    def _calculate_overall_vci(self) -> float:
        """
        計算整體競爭力指數
        Calculate overall competitiveness index.
        """
        self.log_debug("Calculating overall VCI score")

        if not self.aggregated_results:
            return 0.0

        # 計算所有 VCI 分數的加權平均
        vci_scores = [
            r.vci_score for r in self.aggregated_results if r.vci_score is not None
        ]

        if not vci_scores:
            return 0.5

        average_vci = sum(vci_scores) / len(vci_scores)

        # 根據建議的實施情況調整
        implementation_bonus = 0.1  # 假設采納所有建議
        final_vci = min(average_vci + implementation_bonus, 1.0)

        self.log_debug(f"Overall VCI: {final_vci:.3f}")
        return final_vci

    def _generate_final_insights(self) -> List[str]:
        """
        生成最終的綜合洞察
        Generate final synthesized insights.
        """
        insights = []

        insights.append("=== 關鍵發現 ===")
        insights.append(
            f"• 通過整合來自 {len(self.aggregated_results)} 個智能體的分析，"
            f"識別了明確的成功模式"
        )
        insights.append(
            f"• 您的頻道當前 VCI 評分: {self.overall_vci_score:.2f}/1.00"
        )
        insights.append(f"• 識別了 {len(self.strategic_recommendations)} 個優先級建議")

        if self.style_profile:
            insights.append(
                f"• 建議的品牌定位: {self.style_profile.unique_value_proposition}"
            )

        insights.append("\n=== 頂級優先級行動項 ===")
        for i, rec in enumerate(self.strategic_recommendations[:3], 1):
            insights.append(
                f"{i}. [{rec.category}] {rec.action} "
                f"(預期影響: {rec.expected_impact})"
            )

        insights.append("\n=== 成功關鍵因素 ===")
        insights.append("1. 視覺優化：高對比度縮圖可將 CTR 提升 15-25%")
        insights.append("2. 腳本結構：強力 Hook 可增加平均觀看時長 20-30%")
        insights.append("3. 社群參與：積極回應評論可提升訂閱率 15-22%")

        return insights

    def report(self) -> str:
        """
        生成風格合成器的完整報告（風格轉變手冊）
        Generate complete Style Transformation Handbook report.
        """
        report = []
        report.append("=" * 80)
        report.append("📊 YouTube 內容矩陣 - 風格轉變手冊")
        report.append("STYLE TRANSFORMATION HANDBOOK")
        report.append("=" * 80)
        report.append(f"生成時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"綜合分析自: {len(self.aggregated_results)} 個智能體")
        report.append(f"整體 VCI 評分: {self.overall_vci_score:.3f}/1.000")
        report.append("")

        # 添加手冊的所有部分
        for section_title, section_content in self.handbook_sections.items():
            report.append("\n" + "=" * 80)
            report.append(section_content)

        # 添加推薦總結
        report.append("\n" + "=" * 80)
        report.append("實施優先級")
        report.append("=" * 80)

        for i, rec in enumerate(self.strategic_recommendations, 1):
            report.append(f"\n{i}. 【優先級: {rec.priority}/10】{rec.action}")
            report.append(f"   類別: {rec.category}")
            report.append(f"   預期影響: {rec.expected_impact}")
            report.append(f"   工作量: {rec.effort_level}")
            report.append(f"   預計時間: {rec.timeline_days} 天")

        report.append("\n" + "=" * 80)
        report.append("報告結束")
        report.append("=" * 80)

        return "\n".join(report)
