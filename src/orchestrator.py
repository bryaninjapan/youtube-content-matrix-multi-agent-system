"""
Orchestrator - 管弦樂隊指揮
Coordinates all agents in a DAG-like pipeline workflow with async execution.

模型：
Scout (Sequential) →
  ├─ Critic (Parallel)
  ├─ Architect (Parallel)
  └─ Profiler (Parallel)
    →
  Synthesizer (Sequential)

Pipeline Model:
Scout (Sequential) →
  ├─ Critic (Parallel)
  ├─ Architect (Parallel)
  └─ Profiler (Parallel)
    →
  Synthesizer (Sequential)
"""

import asyncio
import argparse
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import asdict

from agents.base_agent import AnalysisResult, setup_logger
from agents.trend_scout import TrendScout
from agents.visual_critic import VisualCritic
from agents.script_architect import ScriptArchitect
from agents.audience_profiler import AudienceProfiler
from agents.style_synthesizer import StyleSynthesizer


# ============================================================================
# Logger Setup - 日誌配置
# ============================================================================

logger = setup_logger("Orchestrator", logging.INFO)


# ============================================================================
# Pipeline Configuration - 管道配置
# ============================================================================

class PipelineConfig:
    """
    管道配置類
    Configuration for the multi-agent pipeline.
    """

    def __init__(
        self,
        channel_url: str,
        output_dir: str = "./reports",
        parallel_timeout: int = 60,
    ):
        """
        初始化管道配置
        Initialize pipeline configuration.

        Args:
            channel_url: YouTube 頻道 URL
            output_dir: 輸出目錄路徑
            parallel_timeout: 並行執行超時時間（秒）
        """
        self.channel_url = channel_url
        self.output_dir = Path(output_dir)
        self.parallel_timeout = parallel_timeout
        self.output_dir.mkdir(parents=True, exist_ok=True)

        logger.info(f"Pipeline configured: {channel_url}")
        logger.info(f"Output directory: {self.output_dir}")


# ============================================================================
# Pipeline Orchestrator - 管道編排器
# ============================================================================

class ContentMatrixOrchestrator:
    """
    YouTube 內容矩陣編排器
    Orchestrates the multi-agent analysis pipeline.

    此類負責：
    1. 初始化所有智能體
    2. 協調異步執行
    3. 管理數據流
    4. 生成最終報告

    This class is responsible for:
    1. Initializing all agents
    2. Coordinating asynchronous execution
    3. Managing data flow
    4. Generating final reports
    """

    def __init__(self, config: PipelineConfig):
        """
        初始化編排器
        Initialize the orchestrator.

        Args:
            config: PipelineConfig 實例
        """
        self.config = config
        self.logger = logger

        # 初始化所有智能體
        self.scout = TrendScout({"channel_url": config.channel_url})
        self.critic = VisualCritic({"channel_url": config.channel_url})
        self.architect = ScriptArchitect({"channel_url": config.channel_url})
        self.profiler = AudienceProfiler({"channel_url": config.channel_url})
        self.synthesizer = StyleSynthesizer({"channel_url": config.channel_url})

        # 儲存各個階段的結果
        self.scout_result: Optional[AnalysisResult] = None
        self.critic_result: Optional[AnalysisResult] = None
        self.architect_result: Optional[AnalysisResult] = None
        self.profiler_result: Optional[AnalysisResult] = None
        self.synthesizer_result: Optional[AnalysisResult] = None

        self.logger.info("Orchestrator initialized with all agents")

    async def execute(self) -> Dict[str, Any]:
        """
        執行完整的分析管道
        Execute the complete analysis pipeline.

        Returns:
            包含所有結果的字典
        """
        self.logger.info("=" * 80)
        self.logger.info("開始 YouTube 內容矩陣分析")
        self.logger.info("Starting YouTube Content Matrix Analysis")
        self.logger.info("=" * 80)

        start_time = datetime.now()

        try:
            # ================================================================
            # 第一階段: TrendScout 分析（順序執行）
            # Stage 1: TrendScout Analysis (Sequential Execution)
            # ================================================================
            self.logger.info("\n[階段 1/4] 趨勢偵察兵 (TrendScout) - 進行中...")
            self.logger.info("[Stage 1/4] TrendScout in progress...")

            scout_data = await self._prepare_scout_data()
            self.scout_result = await self.scout.analyze(scout_data)

            self.logger.info("✓ 趨勢偵察兵分析完成")
            self.logger.info(f"  發現 {self.scout_result.metrics['channels_analyzed']} 個頻道")
            self.logger.info(
                f"  識別 {self.scout_result.metrics['trending_topics_count']} 個爆炸性話題"
            )

            # ================================================================
            # 第二階段: 三個智能體並行執行
            # Stage 2: Three Agents Execute in Parallel
            # ================================================================
            self.logger.info("\n[階段 2/4] 並行分析 (視覺 + 腳本 + 受眾) - 進行中...")
            self.logger.info("[Stage 2/4] Parallel Analysis (Visual + Script + Audience) in progress...")

            parallel_data = await self._prepare_parallel_data(self.scout_result)

            # 並行執行三個智能體
            tasks = [
                self._execute_critic(parallel_data),
                self._execute_architect(parallel_data),
                self._execute_profiler(parallel_data),
            ]
            results = await asyncio.wait_for(
                asyncio.gather(*tasks, return_exceptions=True),
                timeout=self.config.parallel_timeout,
            )

            # 檢查並處理結果
            self.critic_result = results[0] if not isinstance(results[0], Exception) else None
            self.architect_result = results[1] if not isinstance(results[1], Exception) else None
            self.profiler_result = results[2] if not isinstance(results[2], Exception) else None

            if isinstance(results[0], Exception):
                self.logger.error(f"VisualCritic 執行失敗: {results[0]}")
            else:
                self.logger.info("✓ 視覺美學家分析完成")
                self.logger.info(
                    f"  分析 {self.critic_result.metrics['thumbnails_analyzed']} 個縮圖"
                )

            if isinstance(results[1], Exception):
                self.logger.error(f"ScriptArchitect 執行失敗: {results[1]}")
            else:
                self.logger.info("✓ 腳本解構師分析完成")
                self.logger.info(
                    f"  分析 {self.architect_result.metrics['scripts_analyzed']} 個腳本"
                )

            if isinstance(results[2], Exception):
                self.logger.error(f"AudienceProfiler 執行失敗: {results[2]}")
            else:
                self.logger.info("✓ 受眾心理學家分析完成")
                self.logger.info(
                    f"  分析 {self.profiler_result.metrics['comments_analyzed']} 條評論"
                )

            # ================================================================
            # 第三階段: 風格合成器（順序執行）
            # Stage 3: StyleSynthesizer (Sequential Execution)
            # ================================================================
            self.logger.info("\n[階段 3/4] 風格合成器 (StyleSynthesizer) - 進行中...")
            self.logger.info("[Stage 3/4] StyleSynthesizer in progress...")

            synthesizer_data = await self._prepare_synthesizer_data()
            self.synthesizer_result = await self.synthesizer.analyze(synthesizer_data)

            self.logger.info("✓ 風格合成器分析完成")
            self.logger.info(
                f"  生成 {self.synthesizer_result.metrics['strategic_recommendations']} "
                f"項戰略建議"
            )
            self.logger.info(
                f"  整體 VCI 評分: {self.synthesizer_result.vci_score:.3f}"
            )

            # ================================================================
            # 第四階段: 生成報告
            # Stage 4: Generate Reports
            # ================================================================
            self.logger.info("\n[階段 4/4] 生成報告 - 進行中...")
            self.logger.info("[Stage 4/4] Generating Reports in progress...")

            report_paths = await self._generate_reports()

            # ================================================================
            # 完成
            # Completion
            # ================================================================
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()

            self.logger.info("\n" + "=" * 80)
            self.logger.info("✓ YouTube 內容矩陣分析完成")
            self.logger.info("✓ YouTube Content Matrix Analysis Complete")
            self.logger.info("=" * 80)
            self.logger.info(f"執行時間: {duration:.1f} 秒 | Execution Time: {duration:.1f}s")
            self.logger.info(f"輸出目錄: {self.config.output_dir}")
            self.logger.info(f"Output Directory: {self.config.output_dir}")

            return {
                "status": "success",
                "duration_seconds": duration,
                "start_time": start_time.isoformat(),
                "end_time": end_time.isoformat(),
                "results": {
                    "scout": asdict(self.scout_result) if self.scout_result else None,
                    "critic": asdict(self.critic_result) if self.critic_result else None,
                    "architect": asdict(self.architect_result) if self.architect_result else None,
                    "profiler": asdict(self.profiler_result) if self.profiler_result else None,
                    "synthesizer": asdict(self.synthesizer_result) if self.synthesizer_result else None,
                },
                "report_paths": report_paths,
            }

        except Exception as e:
            self.logger.error(f"管道執行失敗: {e}", exc_info=True)
            raise

    async def _prepare_scout_data(self) -> Dict[str, Any]:
        """
        準備趨勢偵察兵的輸入數據
        Prepare input data for TrendScout.
        """
        self.logger.debug("Preparing scout data")

        # 在實際應用中，這些數據會來自 YouTube API
        return {
            "channel_ids": ["UCexample1", "UCexample2", "UCexample3"],
            "video_ids": ["VIDexample1", "VIDexample2", "VIDexample3"],
            "time_range_days": 30,
        }

    async def _prepare_parallel_data(
        self, scout_result: AnalysisResult
    ) -> Dict[str, Any]:
        """
        為並行執行的三個智能體準備數據
        Prepare data for parallel agent execution.
        """
        self.logger.debug("Preparing parallel data")

        return {
            "video_ids": ["VIDexample1", "VIDexample2", "VIDexample3"],
            "thumbnail_urls": [
                "https://example.com/thumb1.jpg",
                "https://example.com/thumb2.jpg",
                "https://example.com/thumb3.jpg",
            ],
            "video_urls": [
                "https://youtube.com/watch?v=example1",
                "https://youtube.com/watch?v=example2",
                "https://youtube.com/watch?v=example3",
            ],
            "comments_data": [],  # 會在各智能體中獲取
            "scout_insights": scout_result.insights if scout_result else [],
        }

    async def _prepare_synthesizer_data(self) -> Dict[str, Any]:
        """
        準備風格合成器的輸入數據
        Prepare input data for StyleSynthesizer.
        """
        self.logger.debug("Preparing synthesizer data")

        agent_results = []

        if self.scout_result:
            agent_results.append({
                "agent_name": "TrendScout",
                "result": self.scout_result,
            })

        if self.critic_result:
            agent_results.append({
                "agent_name": "VisualCritic",
                "result": self.critic_result,
            })

        if self.architect_result:
            agent_results.append({
                "agent_name": "ScriptArchitect",
                "result": self.architect_result,
            })

        if self.profiler_result:
            agent_results.append({
                "agent_name": "AudienceProfiler",
                "result": self.profiler_result,
            })

        return {
            "agent_results": agent_results,
            "channel_name": "Target YouTube Channel",
            "content_category": "Educational/Tutorial",
        }

    async def _execute_critic(self, data: Dict[str, Any]) -> AnalysisResult:
        """執行視覺美學家分析"""
        return await self.critic.analyze(data)

    async def _execute_architect(self, data: Dict[str, Any]) -> AnalysisResult:
        """執行腳本解構師分析"""
        return await self.architect.analyze(data)

    async def _execute_profiler(self, data: Dict[str, Any]) -> AnalysisResult:
        """執行受眾心理學家分析"""
        return await self.profiler.analyze(data)

    async def _generate_reports(self) -> Dict[str, str]:
        """
        生成所有分析報告
        Generate all analysis reports.

        Returns:
            包含報告文件路徑的字典
        """
        self.logger.info("Generating detailed reports...")

        report_paths = {}

        # 生成每個智能體的報告
        if self.scout_result:
            scout_report = self.scout.report()
            scout_path = self.config.output_dir / "01_趨勢偵察兵_TrendScout.txt"
            scout_path.write_text(scout_report, encoding="utf-8")
            report_paths["trend_scout"] = str(scout_path)
            self.logger.info(f"  ✓ 趨勢報告: {scout_path}")

        if self.critic_result:
            critic_report = self.critic.report()
            critic_path = self.config.output_dir / "02_視覺美學家_VisualCritic.txt"
            critic_path.write_text(critic_report, encoding="utf-8")
            report_paths["visual_critic"] = str(critic_path)
            self.logger.info(f"  ✓ 視覺報告: {critic_path}")

        if self.architect_result:
            architect_report = self.architect.report()
            architect_path = self.config.output_dir / "03_腳本解構師_ScriptArchitect.txt"
            architect_path.write_text(architect_report, encoding="utf-8")
            report_paths["script_architect"] = str(architect_path)
            self.logger.info(f"  ✓ 腳本報告: {architect_path}")

        if self.profiler_result:
            profiler_report = self.profiler.report()
            profiler_path = self.config.output_dir / "04_受眾心理學家_AudienceProfiler.txt"
            profiler_path.write_text(profiler_report, encoding="utf-8")
            report_paths["audience_profiler"] = str(profiler_path)
            self.logger.info(f"  ✓ 受眾報告: {profiler_path}")

        if self.synthesizer_result:
            synthesizer_report = self.synthesizer.report()
            synthesizer_path = self.config.output_dir / "05_風格轉變手冊_StyleHandbook.txt"
            synthesizer_path.write_text(synthesizer_report, encoding="utf-8")
            report_paths["style_handbook"] = str(synthesizer_path)
            self.logger.info(f"  ✓ 風格手冊: {synthesizer_path}")

        # 生成執行摘要
        summary_path = self._generate_executive_summary(report_paths)
        report_paths["executive_summary"] = str(summary_path)

        return report_paths

    def _generate_executive_summary(self, report_paths: Dict[str, str]) -> Path:
        """
        生成執行摘要
        Generate executive summary.
        """
        summary = []
        summary.append("=" * 80)
        summary.append("YouTube 內容矩陣 - 執行摘要")
        summary.append("YOUTUBE CONTENT MATRIX - EXECUTIVE SUMMARY")
        summary.append("=" * 80)
        summary.append(f"生成時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        summary.append("")

        summary.append("分析完成的智能體:")
        summary.append("=" * 80)

        agents = [
            ("趨勢偵察兵", self.scout_result, "Scout"),
            ("視覺美學家", self.critic_result, "Critic"),
            ("腳本解構師", self.architect_result, "Architect"),
            ("受眾心理學家", self.profiler_result, "Profiler"),
            ("風格合成器", self.synthesizer_result, "Synthesizer"),
        ]

        for agent_name, result, key in agents:
            if result:
                summary.append(f"\n✓ {agent_name}")
                summary.append(f"  VCI 評分: {result.vci_score:.3f}" if result.vci_score else "")
                summary.append(f"  主要指標: {result.metrics}")
                if report_paths.get(key.lower()):
                    summary.append(f"  報告位置: {report_paths[key.lower()]}")
            else:
                summary.append(f"\n✗ {agent_name} (未完成)")

        summary.append("\n" + "=" * 80)
        summary.append("報告文件位置:")
        summary.append("=" * 80)

        for report_type, path in report_paths.items():
            summary.append(f"• {report_type}: {path}")

        if self.synthesizer_result:
            summary.append("\n" + "=" * 80)
            summary.append("整體評分:")
            summary.append("=" * 80)
            summary.append(f"整體 VCI 評分: {self.synthesizer_result.vci_score:.3f}/1.000")

            if self.synthesizer_result.metrics:
                summary.append(f"戰略建議數: {self.synthesizer_result.metrics.get('strategic_recommendations', 0)}")

        summary.append("\n" + "=" * 80)
        summary.append("下一步:")
        summary.append("=" * 80)
        summary.append("1. 檢查風格轉變手冊 (05_風格轉變手冊_StyleHandbook.txt)")
        summary.append("2. 按優先級實施建議")
        summary.append("3. 監控 VCI 評分的改進")

        summary_path = self.config.output_dir / "00_執行摘要_ExecutiveSummary.txt"
        summary_path.write_text("\n".join(summary), encoding="utf-8")

        return summary_path


# ============================================================================
# CLI Entry Point - 命令行入口
# ============================================================================

async def main():
    """
    主函數 - 解析 CLI 參數並執行管道
    Main function - parse CLI arguments and execute pipeline.
    """
    parser = argparse.ArgumentParser(
        description="YouTube 內容矩陣 - 多智能體數據挖掘系統",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
範例使用:
  python orchestrator.py https://youtube.com/c/TargetChannel
  python orchestrator.py https://youtube.com/c/TargetChannel --output ./my_reports
  python orchestrator.py https://youtube.com/c/TargetChannel --timeout 120

Examples:
  python orchestrator.py https://youtube.com/c/TargetChannel
  python orchestrator.py https://youtube.com/c/TargetChannel --output ./my_reports
  python orchestrator.py https://youtube.com/c/TargetChannel --timeout 120
        """,
    )

    parser.add_argument(
        "channel_url",
        help="YouTube 頻道 URL (e.g., https://youtube.com/c/ChannelName)",
    )

    parser.add_argument(
        "-o",
        "--output",
        default="./reports",
        help="輸出目錄路徑 (默認: ./reports)",
    )

    parser.add_argument(
        "-t",
        "--timeout",
        type=int,
        default=60,
        help="並行執行超時時間，單位秒 (默認: 60)",
    )

    args = parser.parse_args()

    # 驗證 URL 格式
    if not args.channel_url.startswith(("https://youtube.com", "https://www.youtube.com")):
        logger.error("錯誤: 請提供有效的 YouTube 頻道 URL")
        return

    # 建立配置
    config = PipelineConfig(
        channel_url=args.channel_url,
        output_dir=args.output,
        parallel_timeout=args.timeout,
    )

    # 建立編排器
    orchestrator = ContentMatrixOrchestrator(config)

    # 執行管道
    try:
        result = await orchestrator.execute()
        logger.info(f"\n最終報告位置: {config.output_dir}")

        # 也可選地輸出 JSON 格式的結果
        json_path = config.output_dir / "results.json"
        with open(json_path, "w", encoding="utf-8") as f:
            # 簡化結果字典（移除不可序列化的對象）
            simplified_result = {
                "status": result["status"],
                "duration_seconds": result["duration_seconds"],
                "start_time": result["start_time"],
                "end_time": result["end_time"],
                "report_paths": result["report_paths"],
            }
            json.dump(simplified_result, f, ensure_ascii=False, indent=2)
        logger.info(f"結果 JSON: {json_path}")

    except Exception as e:
        logger.error(f"執行失敗: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
