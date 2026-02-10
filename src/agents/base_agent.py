"""
Base Agent - 基礎智能體
Abstract base class for all analysis agents in the system.
"""

import logging
import json
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, Optional, List
from dataclasses import dataclass, asdict, field
import asyncio
from functools import wraps


# ============================================================================
# Logging Configuration - 日誌配置
# ============================================================================

def setup_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """
    設置標準化的日誌記錄器
    Configure a standardized logger for the agent.
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "[%(asctime)s] [%(name)s] [%(levelname)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


# ============================================================================
# Retry Decorator - 重試裝飾器
# ============================================================================

def retry_on_exception(max_retries: int = 3, delay: float = 1.0):
    """
    為API調用提供重試邏輯的裝飾器
    Decorator providing retry logic for API calls with exponential backoff.

    Args:
        max_retries: 最大重試次數
        delay: 初始延遲時間（秒）
    """
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            last_exception = None
            current_delay = delay

            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        await asyncio.sleep(current_delay)
                        current_delay *= 2  # 指數退避
                    continue

            raise last_exception

        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            last_exception = None
            current_delay = delay

            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        asyncio.sleep(current_delay)
                        current_delay *= 2
                    continue

            raise last_exception

        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper

    return decorator


# ============================================================================
# Report Data Structure - 報告數據結構
# ============================================================================

@dataclass
class AnalysisResult:
    """
    標準化的分析結果數據結構
    Standardized structure for analysis results from each agent.
    """
    agent_name: str
    timestamp: str
    video_id: Optional[str] = None
    channel_id: Optional[str] = None
    metrics: Dict[str, Any] = field(default_factory=dict)
    insights: List[str] = field(default_factory=list)
    vci_score: Optional[float] = None  # Video Competitiveness Index
    raw_data: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """轉換為字典格式用於序列化"""
        return asdict(self)

    def to_json(self) -> str:
        """轉換為JSON字符串"""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)


# ============================================================================
# Base Agent Class - 基礎智能體類
# ============================================================================

class BaseAgent(ABC):
    """
    所有智能體的抽象基類
    Abstract base class for all analysis agents.

    此類定義了所有智能體必須實現的標準接口，包括：
    - 分析核心邏輯 (analyze)
    - 報告生成 (report)
    - 配置管理 (get_config)

    This class defines the standard interface that all agents must implement,
    including analysis logic, report generation, and configuration management.
    """

    def __init__(self, agent_name: str, config: Optional[Dict[str, Any]] = None):
        """
        初始化基礎智能體
        Initialize the base agent.

        Args:
            agent_name: 智能體的唯一標識符
            config: 可選的配置字典
        """
        self.agent_name = agent_name
        self.config = config or {}
        self.logger = setup_logger(agent_name)
        self._analysis_cache: Dict[str, AnalysisResult] = {}
        self._pubsub_subscribers: List[callable] = []

    @abstractmethod
    async def analyze(self, data: Dict[str, Any]) -> AnalysisResult:
        """
        執行智能體的核心分析邏輯
        Execute the agent's core analysis logic.

        Args:
            data: 輸入數據（通常包含視頻/頻道信息）

        Returns:
            AnalysisResult: 標準化的分析結果
        """
        pass

    @abstractmethod
    def report(self) -> str:
        """
        生成人類可讀的分析報告
        Generate a human-readable analysis report.

        Returns:
            str: 格式化的報告文本
        """
        pass

    def get_config(self) -> Dict[str, Any]:
        """
        取得智能體的配置信息
        Get the agent's configuration.

        Returns:
            Dict: 配置字典
        """
        return {
            "agent_name": self.agent_name,
            "config": self.config,
            "timestamp": datetime.now().isoformat()
        }

    # ========================================================================
    # Redis Pub/Sub Messaging - Redis 發布/訂閱消息
    # ========================================================================

    def subscribe(self, callback: callable) -> None:
        """
        訂閱此智能體的消息
        Subscribe to messages from this agent.

        Args:
            callback: 當結果準備好時調用的回調函數
        """
        self._pubsub_subscribers.append(callback)
        self.logger.debug(f"New subscriber registered (total: {len(self._pubsub_subscribers)})")

    def publish_result(self, result: AnalysisResult) -> None:
        """
        向所有訂閱者發布分析結果
        Publish analysis result to all subscribers.

        Args:
            result: 要發布的分析結果
        """
        self.logger.info(f"Publishing result from {self.agent_name}")
        for callback in self._pubsub_subscribers:
            try:
                callback(result)
            except Exception as e:
                self.logger.error(f"Error in subscriber callback: {e}")

    # ========================================================================
    # Caching - 快取機制
    # ========================================================================

    def cache_result(self, key: str, result: AnalysisResult) -> None:
        """
        快取分析結果以避免重複處理
        Cache analysis result to avoid reprocessing.
        """
        self._analysis_cache[key] = result
        self.logger.debug(f"Result cached for key: {key}")

    def get_cached_result(self, key: str) -> Optional[AnalysisResult]:
        """
        檢索快取的分析結果
        Retrieve cached analysis result.
        """
        return self._analysis_cache.get(key)

    def clear_cache(self) -> None:
        """清除所有快取"""
        self._analysis_cache.clear()
        self.logger.debug("Cache cleared")

    # ========================================================================
    # Utility Methods - 實用方法
    # ========================================================================

    def calculate_vci(
        self,
        views: float,
        engagement_rate: float,
        publish_time_days: float,
        sentiment_score: float
    ) -> float:
        """
        計算視頻競爭力指數 (Video Competitiveness Index)
        Calculate VCI = (Views × Engagement_Rate / Publish_Time_Days) × Sentiment_Score

        Args:
            views: 視頻觀看數
            engagement_rate: 互動率（0-1）
            publish_time_days: 發佈以來的天數
            sentiment_score: 情感評分（0-1）

        Returns:
            float: VCI 分數
        """
        if publish_time_days <= 0:
            publish_time_days = 1

        vci = (views * engagement_rate / publish_time_days) * sentiment_score
        return round(vci, 4)

    def log_info(self, message: str) -> None:
        """紀錄信息級別的日誌"""
        self.logger.info(message)

    def log_error(self, message: str, exception: Optional[Exception] = None) -> None:
        """紀錄錯誤級別的日誌"""
        if exception:
            self.logger.error(f"{message}: {str(exception)}", exc_info=True)
        else:
            self.logger.error(message)

    def log_debug(self, message: str) -> None:
        """紀錄偵錯級別的日誌"""
        self.logger.debug(message)
