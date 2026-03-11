from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from typing import AsyncGenerator, Generator
from sqlmodel import SQLModel, Session, create_engine, select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker


from app.core.config import config
from app.core.logger import logger

# IMPORTANT: Import ALL models BEFORE creating tables
# This ensures they are registered in SQLModel.metadata
from app.database.schema import User, Conversation, Message, ToolCall, ToolResult

DB_PATH = config.DATA_DIR / "app.db"

DB_PATH.parent.mkdir(parents=True, exist_ok=True)

# 同步引擎
engine = create_engine(
    f"sqlite:///{DB_PATH.as_posix()}",
    connect_args={"check_same_thread": False}
)

# 异步引擎
async_engine = create_async_engine(
    f"sqlite+aiosqlite:///{DB_PATH.as_posix()}",
    connect_args={"check_same_thread": False}
)

# 异步会话工厂
async_session_maker = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

def create_db_and_tables():
    """创建数据库表并确保系统用户存在"""
    SQLModel.metadata.create_all(engine, checkfirst=True)

    # 确保系统用户存在
    with Session(engine) as session:
        existing_user = session.get(User, config.SYSTEM_USER_ID)
        if not existing_user:
            system_user = User(
                id=config.SYSTEM_USER_ID,
                email=config.SYSTEM_USER_EMAIL,
                hashed_password="no_password",  # 系统账号无需密码
                is_active=True,
            )
            session.add(system_user)
            session.commit()
            logger.info(f"System user created: {config.SYSTEM_USER_EMAIL}")

def get_session_db() -> Generator[Session, None, None]:
    """获取数据库会话（依赖注入用）"""
    with Session(engine) as session:
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

@contextmanager
def get_session() -> Generator[Session, None, None]:
    """获取数据库会话（上下文管理器用）"""
    session = Session(engine)
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

def create_db_session() -> Session:
    """创建新的数据库会话实例（同步）"""
    return Session(engine)


async def create_async_db_session() -> AsyncSession:
    """创建新的数据库会话实例（异步）"""
    return async_session_maker()


@asynccontextmanager
async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """
    获取异步数据库会话（上下文管理器用）

    使用示例:
        async with get_async_session() as session:
            result = await session.execute(select(User).where(User.id == user_id))
            user = result.scalar_one_or_none()
    """
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def get_async_session_db() -> AsyncGenerator[AsyncSession, None]:
    """
    获取异步数据库会话（依赖注入用）

    使用示例（FastAPI 依赖注入）:
        @app.get("/users/{user_id}")
        async def get_user(user_id: int, session: AsyncSession = Depends(get_async_session_db)):
            result = await session.execute(select(User).where(User.id == user_id))
            return result.scalar_one_or_none()
    """
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise

# 初始化数据库
create_db_and_tables()


async def close_db() -> None:
    """
    Close all database connections and dispose of engines.

    This should be called during application shutdown to ensure
    all database connections are properly closed.
    """
    # Close async engine
    await async_engine.dispose()

    # Close sync engine
    engine.dispose()

    logger.info("Database engines closed")


