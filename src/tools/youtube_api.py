"""
YouTube Data API v3 Wrapper
YouTube API 封装：搜索频道、视频详情、评论、频道统计和热门视频
"""

import logging
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta

import googleapiclient.discovery as discovery
from googleapiclient.errors import HttpError

logger = logging.getLogger(__name__)


class YouTubeAPIClient:
    """
    YouTube Data API v3 wrapper for content mining.
    用于内容挖掘的 YouTube Data API v3 封装器
    """

    def __init__(self, api_key: str, max_retries: int = 3) -> None:
        """
        Initialize YouTube API client.
        初始化 YouTube API 客户端

        Args:
            api_key: YouTube Data API key / YouTube 数据 API 密钥
            max_retries: Maximum retry attempts / 最大重试次数
        """
        self.api_key = api_key
        self.max_retries = max_retries
        self.service = discovery.build("youtube", "v3", developerKey=api_key)
        logger.info("YouTube API client initialized / YouTube API 客户端已初始化")

    def search_channels(
        self,
        query: str,
        max_results: int = 50,
        region_code: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Search for YouTube channels.
        搜索 YouTube 频道

        Args:
            query: Search query / 搜索查询
            max_results: Maximum results to return / 返回的最大结果数
            region_code: Region code (e.g., 'US', 'CN') / 地区代码

        Returns:
            List of channel data / 频道数据列表
        """
        try:
            request = self.service.search().list(
                q=query,
                part="snippet",
                type="channel",
                maxResults=min(max_results, 50),
                regionCode=region_code,
                fields="items(id,snippet(title,description,thumbnails))",
            )
            response = request.execute()
            return response.get("items", [])
        except HttpError as e:
            logger.error(f"API error searching channels: {e} / API 错误：{e}")
            return []

    def get_video_details(
        self, video_id: str, parts: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Get detailed video information.
        获取视频详细信息

        Args:
            video_id: YouTube video ID / 视频 ID
            parts: Parts to retrieve / 要检索的部分

        Returns:
            Video details dictionary / 视频详情字典
        """
        if parts is None:
            parts = ["snippet", "statistics", "contentDetails"]

        try:
            request = self.service.videos().list(
                id=video_id,
                part=",".join(parts),
                fields="items(snippet,statistics,contentDetails)",
            )
            response = request.execute()
            items = response.get("items", [])
            return items[0] if items else {}
        except HttpError as e:
            logger.error(f"API error fetching video details: {e}")
            return {}

    def get_comments(
        self, video_id: str, max_results: int = 100, order: str = "relevance"
    ) -> List[Dict[str, Any]]:
        """
        Get video comments with replies.
        获取视频评论及其回复

        Args:
            video_id: YouTube video ID / 视频 ID
            max_results: Maximum comments to retrieve / 检索的最大评论数
            order: 'relevance' or 'time' / 'relevance' 或 'time'

        Returns:
            List of comment threads / 评论线程列表
        """
        try:
            request = self.service.commentThreads().list(
                videoId=video_id,
                part="snippet",
                maxResults=min(max_results, 20),
                order=order,
                textFormat="plainText",
                fields="items(snippet(topLevelComment/snippet/textDisplay,"
                "topLevelComment/snippet/likeCount,replies/comments))",
            )
            response = request.execute()
            return response.get("items", [])
        except HttpError as e:
            logger.error(f"API error fetching comments: {e}")
            return []

    def get_channel_stats(self, channel_id: str) -> Dict[str, Any]:
        """
        Get channel statistics and metadata.
        获取频道统计数据和元数据

        Args:
            channel_id: YouTube channel ID / 频道 ID

        Returns:
            Channel statistics dictionary / 频道统计字典
        """
        try:
            request = self.service.channels().list(
                id=channel_id,
                part="snippet,statistics,brandingSettings",
                fields="items(snippet,statistics,brandingSettings)",
            )
            response = request.execute()
            items = response.get("items", [])
            return items[0] if items else {}
        except HttpError as e:
            logger.error(f"API error fetching channel stats: {e}")
            return {}

    def get_trending_videos(
        self,
        region_code: str = "US",
        category_id: Optional[str] = None,
        max_results: int = 50,
    ) -> List[Dict[str, Any]]:
        """
        Get trending videos for a region.
        获取区域内的热门视频

        Args:
            region_code: Region code (e.g., 'US', 'CN') / 地区代码
            category_id: Video category ID / 视频类别 ID
            max_results: Maximum results / 最大结果数

        Returns:
            List of trending video details / 热门视频详情列表
        """
        try:
            request = self.service.videos().list(
                chart="mostPopular",
                part="snippet,statistics",
                regionCode=region_code,
                categoryId=category_id,
                maxResults=min(max_results, 50),
                fields="items(id,snippet,statistics)",
            )
            response = request.execute()
            return response.get("items", [])
        except HttpError as e:
            logger.error(f"API error fetching trending videos: {e}")
            return []
