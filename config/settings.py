"""
Application Settings Configuration
应用程序设置配置：使用 Pydantic 从环境变量加载设置
"""

from typing import Optional
from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings from environment variables.
    从环境变量加载的应用程序设置
    """

    # Application metadata
    APP_NAME: str = "YouTube Content Matrix"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    # API Keys
    YOUTUBE_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    GEMINI_API_KEY: Optional[str] = None

    # Database
    DATABASE_URL: str = "sqlite:///./yt_content.db"
    DB_POOL_SIZE: int = 5
    DB_MAX_OVERFLOW: int = 10
    DB_TIMEOUT: int = 30

    # MinIO / Object Storage
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_USE_SSL: bool = False
    MINIO_BUCKET_PREFIX: str = "yt-content"

    # YouTube Configuration
    YOUTUBE_MAX_RESULTS: int = 50
    YOUTUBE_REGION_CODE: str = "US"
    YOUTUBE_COMMENT_LANGUAGE: str = "en"

    # Media Download Configuration
    MEDIA_DOWNLOAD_DIR: str = "/tmp/yt-downloads"
    MAX_VIDEO_DURATION_SECONDS: int = 3600  # 1 hour
    DOWNLOAD_TIMEOUT_SECONDS: int = 600  # 10 minutes

    # Vision Model Configuration
    VISION_PROVIDER: str = "openai"  # openai or gemini
    VISION_MODEL: str = "gpt-4-vision-preview"

    # Analysis Configuration
    SENTIMENT_MODEL: str = "vader"
    TEXT_LANGUAGE: str = "english"
    KEYWORD_EXTRACT_TOP_K: int = 10

    # Agent Configuration
    AGENT_WORKERS: int = 4
    AGENT_TASK_TIMEOUT_SECONDS: int = 300
    AGENT_RETRY_ATTEMPTS: int = 3

    # Web UI Configuration (Streamlit)
    STREAMLIT_PORT: int = 8501
    STREAMLIT_THEME: str = "dark"

    # Redis Configuration (for caching/message queue)
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_ENABLED: bool = False

    # Logging
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_FILE: Optional[str] = None

    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "allow"

    def get_database_url(self) -> str:
        """Get database URL with proper formatting / 获取格式正确的数据库 URL"""
        return self.DATABASE_URL

    def get_minio_config(self) -> dict:
        """Get MinIO configuration dictionary / 获取 MinIO 配置字典"""
        return {
            "endpoint": self.MINIO_ENDPOINT,
            "access_key": self.MINIO_ACCESS_KEY,
            "secret_key": self.MINIO_SECRET_KEY,
            "secure": self.MINIO_USE_SSL,
        }

    def validate_required_keys(self) -> bool:
        """
        Validate that required API keys are configured.
        验证已配置所需的 API 密钥

        Returns:
            True if all required keys are set / 如果所有必需密钥都已设置返回 True
        """
        required = ["YOUTUBE_API_KEY", "OPENAI_API_KEY"]
        missing = [key for key in required if not getattr(self, key)]

        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")

        return True


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    Get application settings instance (cached).
    获取应用程序设置实例（已缓存）

    Returns:
        Settings instance / Settings 实例
    """
    return Settings()
