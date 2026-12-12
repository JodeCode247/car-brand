from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.core.config import settings

if settings.ENVIRONMENT == "local":
    DATABASE_URL="postgresql+asyncpg://postgres:password@localhost:5432/mydb"

else:
    DATABASE_URL= settings.DATABASE_URL


def get_engine():
    engine = create_async_engine(
        DATABASE_URL,
        echo=True
    )
    return engine
engine = get_engine()

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
    autoflush=False,
)

Base = declarative_base()

async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
             
