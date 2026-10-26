import asyncio

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from app.core.config import settings


async def main():
    from urllib.parse import urlparse
    from app.core.config import settings

    u = urlparse(settings.DATABASE_URL)
    print("scheme:", u.scheme)
    print("host:", u.hostname)
    print("port:", u.port)
    print("db:", u.path)
    engine = create_async_engine(
        settings.DATABASE_URL,
        connect_args={"timeout": 10},
    )

    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
            print("Database connection successful!")
    except Exception as e:
        print(f"Database connection failed: {type(e).__name__}: {e}")
        raise SystemExit(1)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())