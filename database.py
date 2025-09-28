# database.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import create_engine

DATABASE_URL = "sqlite+aiosqlite:///./quotes.db"  # async URL
SYNC_DATABASE_URL = "sqlite:///./quotes.db"       # sync URL for scripts like seed_db.py

# Async engine & session
async_engine = create_async_engine(DATABASE_URL, echo=True, future=True)
AsyncSessionLocal = sessionmaker(
    async_engine, expire_on_commit=False, class_=AsyncSession
)

# Sync engine & session (for seeding & scripts)
engine = create_engine(SYNC_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

# Base class for models
Base = declarative_base()

# Dependency for async endpoints
async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session
