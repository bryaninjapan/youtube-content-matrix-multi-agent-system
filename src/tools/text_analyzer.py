"""
Text Analyzer Module
文本分析器：用于字幕、评论和转录文本的 NLP 分析
"""

import logging
import re
from typing import Any, Dict, List, Optional, Tuple

import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from nltk.sentiment import SentimentIntensityAnalyzer

# Download required NLTK data
try:
    nltk.data.find("tokenizers/punkt")
except LookupError:
    nltk.download("punkt")

logger = logging.getLogger(__name__)


class TextAnalyzer:
    """
    NLP text analyzer for transcripts, comments, and titles.
    用于转录、评论和标题的 NLP 文本分析器
    """

    def __init__(self, language: str = "english") -> None:
        """
        Initialize text analyzer.
        初始化文本分析器

        Args:
            language: Language for stopwords ('english', 'chinese') / 语言
        """
        self.language = language
        self.sia = SentimentIntensityAnalyzer()
        try:
            self.stop_words = set(stopwords.words(language))
        except:
            self.stop_words = set()
        logger.info(f"TextAnalyzer initialized for {language}")

    def analyze_sentiment(
        self, text: str, detailed: bool = False
    ) -> Dict[str, Any]:
        """
        Analyze sentiment of text.
        分析文本情感

        Args:
            text: Input text / 输入文本
            detailed: Return detailed scores / 返回详细评分

        Returns:
            Sentiment analysis results / 情感分析结果
        """
        try:
            scores = self.sia.polarity_scores(text)
            compound = scores["compound"]

            sentiment = "positive" if compound > 0.05 else "negative" if compound < -0.05 else "neutral"

            if detailed:
                return {
                    "sentiment": sentiment,
                    "compound_score": compound,
                    "positive": scores["pos"],
                    "negative": scores["neg"],
                    "neutral": scores["neu"],
                }
            else:
                return {"sentiment": sentiment, "score": compound}
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {e}")
            return {}

    def extract_keywords(
        self, text: str, top_k: int = 10, exclude_stopwords: bool = True
    ) -> List[Tuple[str, float]]:
        """
        Extract keywords from text using TF-IDF-like approach.
        使用类似 TF-IDF 的方法从文本中提取关键字

        Args:
            text: Input text / 输入文本
            top_k: Number of top keywords to return / 返回的顶部关键字数
            exclude_stopwords: Exclude common stopwords / 排除常见停用词

        Returns:
            List of (keyword, score) tuples / 关键字和评分元组列表
        """
        try:
            words = word_tokenize(text.lower())

            if exclude_stopwords:
                words = [w for w in words if w.isalnum() and w not in self.stop_words]
            else:
                words = [w for w in words if w.isalnum()]

            # Simple frequency-based scoring
            word_freq = {}
            for word in words:
                word_freq[word] = word_freq.get(word, 0) + 1

            # Normalize by total words
            total = len(words)
            sorted_keywords = sorted(
                [(w, f / total) for w, f in word_freq.items()],
                key=lambda x: x[1],
                reverse=True,
            )

            return sorted_keywords[:top_k]
        except Exception as e:
            logger.error(f"Error extracting keywords: {e}")
            return []

    def detect_hook_structure(self, text: str) -> Dict[str, Any]:
        """
        Detect hook pattern and engagement structure in text.
        检测文本中的钩子模式和参与度结构

        Args:
            text: Input text (e.g., video description) / 输入文本

        Returns:
            Hook analysis results / 钩子分析结果
        """
        try:
            sentences = sent_tokenize(text)
            if not sentences:
                return {}

            first_sentence = sentences[0]

            # Check for hook patterns
            hook_patterns = {
                "question": bool(re.search(r"\?", first_sentence)),
                "exclamation": bool(re.search(r"!", first_sentence)),
                "numbers": bool(re.search(r"\d+", first_sentence)),
                "power_words": self._contains_power_words(first_sentence),
                "curiosity_gap": self._contains_curiosity_gap(first_sentence),
            }

            has_cta = bool(
                re.search(r"(click|watch|subscribe|check|join|visit)", text, re.IGNORECASE)
            )

            return {
                "first_sentence": first_sentence,
                "sentence_count": len(sentences),
                "hook_patterns": hook_patterns,
                "has_cta": has_cta,
                "avg_sentence_length": sum(len(s.split()) for s in sentences) / len(sentences),
            }
        except Exception as e:
            logger.error(f"Error detecting hook structure: {e}")
            return {}

    def calculate_engagement_score(
        self, likes: int, comments: int, views: int, duration_seconds: int = 0
    ) -> Dict[str, Any]:
        """
        Calculate engagement metrics and scoring.
        计算参与度指标和评分

        Args:
            likes: Number of likes / 点赞数
            comments: Number of comments / 评论数
            views: Number of views / 浏览数
            duration_seconds: Video duration in seconds / 视频时长（秒）

        Returns:
            Engagement metrics / 参与度指标
        """
        try:
            if views == 0:
                return {"engagement_rate": 0, "score": 0}

            engagement_rate = ((likes + comments * 2) / views) * 100
            comment_like_ratio = comments / (likes + 1)  # Avoid division by zero

            # Scoring (0-100)
            score = min(engagement_rate * 10, 100)

            return {
                "engagement_rate": round(engagement_rate, 2),
                "engagement_score": round(score, 2),
                "comment_like_ratio": round(comment_like_ratio, 2),
                "like_rate": round((likes / views) * 100, 2) if views > 0 else 0,
                "comment_rate": round((comments / views) * 100, 4) if views > 0 else 0,
            }
        except Exception as e:
            logger.error(f"Error calculating engagement score: {e}")
            return {}

    def _contains_power_words(self, text: str) -> bool:
        """
        Check if text contains power words that attract attention.
        检查文本是否包含吸引注意力的强力词

        Args:
            text: Input text / 输入文本

        Returns:
            True if power words found / 是否找到强力词
        """
        power_words = [
            "amazing",
            "incredible",
            "shocking",
            "exclusive",
            "secret",
            "ultimate",
            "proven",
            "genius",
            "insane",
            "unbelievable",
            "never",
            "finally",
        ]
        text_lower = text.lower()
        return any(word in text_lower for word in power_words)

    def _contains_curiosity_gap(self, text: str) -> bool:
        """
        Check if text creates curiosity gap.
        检查文本是否创建好奇心间隙

        Args:
            text: Input text / 输入文本

        Returns:
            True if curiosity gap detected / 是否检测到好奇心间隙
        """
        gap_patterns = [
            r"you won't believe",
            r"wait until",
            r"you\s+(need|have)\s+to",
            r"don't (know|miss)",
            r"nobody (knows|talks about)",
        ]
        return any(re.search(pattern, text, re.IGNORECASE) for pattern in gap_patterns)
