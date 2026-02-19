from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import text
from config import settings
import logging

logger = logging.getLogger("lexi-db")


def get_database_url() -> str:
    url = settings.effective_database_url
    if settings.SUPABASE_DB_URL:
        logger.info("Using Supabase PostgreSQL database")
    else:
        logger.info("Using local SQLite database")
    return url


engine = create_async_engine(
    get_database_url(),
    echo=settings.DEBUG,
    future=True,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    pass


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created/verified")


async def get_session() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def check_db_connection() -> dict:
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        
        db_type = "supabase" if settings.SUPABASE_DB_URL else "sqlite"
        
        return {
            "status": "connected",
            "type": db_type,
            "url_masked": mask_db_url(get_database_url())
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)[:100]
        }


def mask_db_url(url: str) -> str:
    if "@" in url:
        parts = url.split("@")
        return f"{parts[0].split(':')[0]}:****@{parts[1]}"
    return url.split("/")[-1]
