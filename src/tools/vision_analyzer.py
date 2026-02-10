"""
Vision Analyzer Module
视觉分析器：使用 OpenAI GPT-4V 或 Google Gemini 进行图像分析
"""

import base64
import logging
from typing import Any, Dict, Optional
from pathlib import Path

import requests

logger = logging.getLogger(__name__)


class VisionAnalyzer:
    """
    Vision model analyzer for thumbnail and image analysis.
    用于缩略图和图像分析的视觉模型分析器
    """

    def __init__(
        self,
        api_provider: str = "openai",
        api_key: str = "",
        model: str = "gpt-4-vision-preview",
    ) -> None:
        """
        Initialize vision analyzer.
        初始化视觉分析器

        Args:
            api_provider: 'openai' or 'gemini' / API 提供商
            api_key: API key for the provider / API 密钥
            model: Model identifier / 模型标识符
        """
        self.api_provider = api_provider
        self.api_key = api_key
        self.model = model
        self.session = requests.Session()
        logger.info(f"VisionAnalyzer initialized with {api_provider}")

    def _encode_image(self, image_path: str) -> str:
        """
        Encode image to base64.
        将图像编码为 base64

        Args:
            image_path: Path to image file / 图像文件路径

        Returns:
            Base64 encoded image string / Base64 编码的图像字符串
        """
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode("utf-8")

    def analyze_thumbnail(
        self, image_path: str, language: str = "en"
    ) -> Dict[str, Any]:
        """
        Analyze thumbnail for design, composition, and appeal.
        分析缩略图的设计、构图和吸引力

        Args:
            image_path: Path to thumbnail image / 缩略图路径
            language: Analysis language ('en' or 'zh') / 分析语言

        Returns:
            Analysis results dictionary / 分析结果字典
        """
        try:
            prompt = (
                "Analyze this YouTube thumbnail for: 1) Visual hierarchy and composition, "
                "2) Color psychology and emotional appeal, 3) Text legibility, "
                "4) Predicted click-through rate potential (1-10). "
                "Provide detailed feedback in English."
                if language == "en"
                else "分析这个 YouTube 缩略图：1) 视觉层级和构图，2) 色彩心理学和情感吸引力，"
                "3) 文本易读性，4) 预测的点击率潜力（1-10）。用中文提供详细反馈。"
            )

            if self.api_provider == "openai":
                return self._analyze_with_openai(image_path, prompt)
            elif self.api_provider == "gemini":
                return self._analyze_with_gemini(image_path, prompt)
            else:
                logger.error(f"Unknown API provider: {self.api_provider}")
                return {}
        except Exception as e:
            logger.error(f"Error analyzing thumbnail: {e}")
            return {}

    def extract_text_from_image(self, image_path: str) -> Optional[str]:
        """
        Extract text from image using OCR.
        使用 OCR 从图像中提取文本

        Args:
            image_path: Path to image file / 图像文件路径

        Returns:
            Extracted text or None / 提取的文本或 None
        """
        try:
            prompt = (
                "Extract all text visible in this image. "
                "Return only the text, nothing else."
            )

            if self.api_provider == "openai":
                response = self._analyze_with_openai(image_path, prompt)
                return response.get("text", None)
            elif self.api_provider == "gemini":
                response = self._analyze_with_gemini(image_path, prompt)
                return response.get("text", None)
        except Exception as e:
            logger.error(f"Error extracting text: {e}")
            return None

    def score_clickbait(self, image_path: str) -> Dict[str, Any]:
        """
        Score thumbnail for clickbait elements.
        评分缩略图的点击诱饵元素

        Args:
            image_path: Path to thumbnail image / 缩略图路径

        Returns:
            Clickbait score and analysis / 点击诱饵评分和分析
        """
        try:
            prompt = (
                "Rate this thumbnail for clickbait potential on a scale of 1-10. "
                "Identify specific clickbait elements (exaggerated expressions, "
                "shocking colors, artificial highlighting, etc). "
                "Provide: score (int), elements (list), recommendation (str)"
            )

            if self.api_provider == "openai":
                return self._analyze_with_openai(image_path, prompt)
            elif self.api_provider == "gemini":
                return self._analyze_with_gemini(image_path, prompt)
        except Exception as e:
            logger.error(f"Error scoring clickbait: {e}")
            return {}

    def analyze_color_palette(self, image_path: str) -> Dict[str, Any]:
        """
        Analyze color palette and emotional impact.
        分析调色板和情感影响

        Args:
            image_path: Path to image file / 图像文件路径

        Returns:
            Color analysis results / 颜色分析结果
        """
        try:
            prompt = (
                "Analyze the color palette in this thumbnail. Provide: "
                "1) Primary colors (hex codes), 2) Color harmony type (complementary/analogous/etc), "
                "3) Emotional associations, 4) Contrast level (1-10), "
                "5) Recommendations for improvement"
            )

            if self.api_provider == "openai":
                return self._analyze_with_openai(image_path, prompt)
            elif self.api_provider == "gemini":
                return self._analyze_with_gemini(image_path, prompt)
        except Exception as e:
            logger.error(f"Error analyzing color palette: {e}")
            return {}

    def _analyze_with_openai(self, image_path: str, prompt: str) -> Dict[str, Any]:
        """
        Analyze using OpenAI API.
        使用 OpenAI API 进行分析

        Args:
            image_path: Path to image / 图像路径
            prompt: Analysis prompt / 分析提示

        Returns:
            Analysis results / 分析结果
        """
        try:
            image_data = self._encode_image(image_path)
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            }

            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:image/jpeg;base64,{image_data}"},
                            },
                            {"type": "text", "text": prompt},
                        ],
                    }
                ],
                "max_tokens": 1024,
            }

            response = self.session.post(
                "https://api.openai.com/v1/chat/completions",
                json=payload,
                headers=headers,
                timeout=30,
            )
            response.raise_for_status()
            result = response.json()
            return {
                "analysis": result["choices"][0]["message"]["content"],
                "model": self.model,
                "provider": "openai",
            }
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return {}

    def _analyze_with_gemini(self, image_path: str, prompt: str) -> Dict[str, Any]:
        """
        Analyze using Google Gemini API.
        使用 Google Gemini API 进行分析

        Args:
            image_path: Path to image / 图像路径
            prompt: Analysis prompt / 分析提示

        Returns:
            Analysis results / 分析结果
        """
        try:
            # Placeholder for Gemini implementation
            logger.info("Gemini API support coming soon / Gemini API 支持即将推出")
            return {}
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            return {}
