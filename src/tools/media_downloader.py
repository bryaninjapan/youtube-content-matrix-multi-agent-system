"""
Media Downloader Module
媒体下载器：使用 yt-dlp 下载视频、缩略图、字幕和音频
"""

import logging
import subprocess
from pathlib import Path
from typing import Optional, Tuple
import json

logger = logging.getLogger(__name__)


class MediaDownloader:
    """
    Media downloader using yt-dlp for YouTube content.
    使用 yt-dlp 的媒体下载器，用于 YouTube 内容
    """

    def __init__(self, output_dir: str = "/tmp/yt-downloads") -> None:
        """
        Initialize media downloader.
        初始化媒体下载器

        Args:
            output_dir: Output directory for downloads / 下载输出目录
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"MediaDownloader initialized with output dir: {output_dir}")

    def download_thumbnail(
        self, video_id: str, url: str, quality: str = "maxresdefault"
    ) -> Optional[str]:
        """
        Download video thumbnail.
        下载视频缩略图

        Args:
            video_id: YouTube video ID / 视频 ID
            url: Thumbnail URL / 缩略图 URL
            quality: Thumbnail quality level / 缩略图质量级别

        Returns:
            Path to saved thumbnail or None / 保存的缩略图路径或 None
        """
        try:
            thumb_dir = self.output_dir / "thumbnails"
            thumb_dir.mkdir(exist_ok=True)
            thumb_path = thumb_dir / f"{video_id}.jpg"

            if thumb_path.exists():
                logger.info(f"Thumbnail already exists: {thumb_path}")
                return str(thumb_path)

            # Using yt-dlp to download thumbnail
            cmd = [
                "yt-dlp",
                "--write-thumbnail",
                "-o",
                str(thumb_dir / video_id),
                f"https://www.youtube.com/watch?v={video_id}",
            ]
            subprocess.run(cmd, check=True, capture_output=True, timeout=30)
            logger.info(f"Thumbnail downloaded: {thumb_path}")
            return str(thumb_path)
        except Exception as e:
            logger.error(f"Error downloading thumbnail: {e}")
            return None

    def download_low_res(
        self,
        video_id: str,
        max_width: int = 854,
        audio_only: bool = False,
    ) -> Optional[str]:
        """
        Download low-resolution video for analysis.
        下载低分辨率视频用于分析

        Args:
            video_id: YouTube video ID / 视频 ID
            max_width: Maximum video width / 最大视频宽度
            audio_only: Extract audio only / 仅提取音频

        Returns:
            Path to downloaded video or None / 下载视频的路径或 None
        """
        try:
            video_dir = self.output_dir / "videos"
            video_dir.mkdir(exist_ok=True)

            output_template = str(video_dir / video_id)
            format_str = (
                "bestaudio[ext=m4a]" if audio_only else f"best[width<={max_width}]"
            )

            cmd = [
                "yt-dlp",
                "-f",
                format_str,
                "-o",
                output_template + ".%(ext)s",
                f"https://www.youtube.com/watch?v={video_id}",
            ]

            result = subprocess.run(cmd, check=True, capture_output=True, timeout=300)
            logger.info(f"Video downloaded: {video_id}")
            return output_template
        except Exception as e:
            logger.error(f"Error downloading video: {e}")
            return None

    def extract_transcript(
        self, video_id: str, languages: Optional[list] = None
    ) -> Optional[str]:
        """
        Extract video transcript using yt-dlp.
        使用 yt-dlp 提取视频字幕

        Args:
            video_id: YouTube video ID / 视频 ID
            languages: Preferred languages (e.g., ['en', 'zh']) / 首选语言

        Returns:
            Transcript text or None / 字幕文本或 None
        """
        try:
            langs = ",".join(languages) if languages else "en,zh-Hans,zh-Hant"
            cmd = [
                "yt-dlp",
                "--write-auto-subs",
                "--sub-langs",
                langs,
                "--skip-download",
                "-o",
                str(self.output_dir / "transcripts" / video_id),
                f"https://www.youtube.com/watch?v={video_id}",
            ]

            subprocess.run(cmd, check=True, capture_output=True, timeout=60)
            logger.info(f"Transcript extracted: {video_id}")

            # Look for subtitle file
            transcript_dir = self.output_dir / "transcripts"
            for subs_file in transcript_dir.glob(f"{video_id}*.vtt"):
                return str(subs_file)
            return None
        except Exception as e:
            logger.error(f"Error extracting transcript: {e}")
            return None

    def extract_audio(self, video_id: str, audio_format: str = "mp3") -> Optional[str]:
        """
        Extract audio from video.
        从视频中提取音频

        Args:
            video_id: YouTube video ID / 视频 ID
            audio_format: Audio format (mp3, m4a, wav) / 音频格式

        Returns:
            Path to audio file or None / 音频文件路径或 None
        """
        try:
            audio_dir = self.output_dir / "audio"
            audio_dir.mkdir(exist_ok=True)

            output_path = audio_dir / f"{video_id}.{audio_format}"
            if output_path.exists():
                logger.info(f"Audio already exists: {output_path}")
                return str(output_path)

            cmd = [
                "yt-dlp",
                "-x",
                "--audio-format",
                audio_format,
                "-o",
                str(audio_dir / video_id + ".%(ext)s"),
                f"https://www.youtube.com/watch?v={video_id}",
            ]

            subprocess.run(cmd, check=True, capture_output=True, timeout=300)
            logger.info(f"Audio extracted: {output_path}")
            return str(output_path)
        except Exception as e:
            logger.error(f"Error extracting audio: {e}")
            return None
