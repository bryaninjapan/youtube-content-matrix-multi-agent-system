"""
Database Connection Management
数据库连接管理：SQLAlchemy 会话工厂和连接池
"""

import logging
from typing import Generator

from sqlalchemy import create_engine, event, Engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool, StaticPool

from .models import Base

logger = logging.getLogger(__name__)


class DatabaseConfig:
    """Database configuration / 数据库配置"""

    def __init__(
        self,
        url: str = "sqlite:///./yt_content.db",
        echo: bool = False,
        pool_size: int = 5,
        max_overflow: int = 10,
        pool_timeout: int = 30,
    ) -> None:
        """
        Initialize database configuration.
        初始化数据库配置

        Args:
            url: Database URL / 数据库 URL
            echo: Echo SQL statements / 回显 SQL 语句
            pool_size: Connection pool size / 连接池大小
            max_overflow: Max overflow connections / 最大溢出连接数
            pool_timeout: Pool timeout in seconds / 连接池超时时间
        """
        self.url = url
        self.echo = echo
        self.pool_size = pool_size
        self.max_overflow = max_overflow
        self.pool_timeout = pool_timeout

    def get_engine_kwargs(self) -> dict:
        """Get SQLAlchemy engine creation kwargs / 获取 SQLAlchemy 引擎创建参数"""
        is_sqlite = self.url.startswith("sqlite")

        if is_sqlite:
            return {
                "echo": self.echo,
                "connect_args": {"check_same_thread": False},
                "poolclass": StaticPool,
            }
        else:
            return {
                "echo": self.echo,
                "pool_size": self.pool_size,
                "max_overflow": self.max_overflow,
                "pool_timeout": self.pool_timeout,
                "pool_pre_ping": True,
                "poolclass": QueuePool,
            }


# Global database engine and session factory
engine: Engine = None
SessionLocal: sessionmaker = None


def init_db(config: DatabaseConfig = None) -> None:
    """
    Initialize database engine and session factory.
    初始化数据库引擎和会话工厂

    Args:
        config: DatabaseConfig instance / DatabaseConfig 实例
    """
    global engine, SessionLocal

    if config is None:
        config = DatabaseConfig()

    logger.info(f"Initializing database: {config.url}")

    engine_kwargs = config.get_engine_kwargs()
    engine = create_engine(config.url, **engine_kwargs)

    SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

    # Create tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created/verified")

    # Add connection event listeners
    @event.listens_for(Engine, "connect")
    def receive_connect(dbapi_conn, connection_record):
        """Enable foreign keys for SQLite / 为 SQLite 启用外键"""
        if "sqlite" in config.url:
            cursor = dbapi_conn.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()


def get_db_session() -> Generator[Session, None, None]:
    """
    Dependency injection for database session.
    数据库会话的依赖注入

    Yields:
        SQLAlchemy Session object / SQLAlchemy Session 对象
    """
    if SessionLocal is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")

    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Database error: {e}")
        raise
    finally:
        db.close()


def get_db() -> Session:
    """
    Get database session (non-generator version).
    获取数据库会话（非生成器版本）

    Returns:
        SQLAlchemy Session object / SQLAlchemy Session 对象
    """
    if SessionLocal is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    return SessionLocal()


def close_db() -> None:
    """
    Close database connections.
    关闭数据库连接
    """
    global engine
    if engine:
        engine.dispose()
        logger.info("Database connections closed")
