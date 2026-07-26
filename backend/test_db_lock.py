import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

async def test_write():
    engine = create_async_engine("sqlite+aiosqlite:///./social_agent.db")
    try:
        async with engine.begin() as conn:
            await asyncio.wait_for(conn.execute(text("UPDATE campaigns SET title='Test' WHERE id=1")), timeout=2.0)
            print("DB is writable!")
    except asyncio.TimeoutError:
        print("DB WRITE TIMEOUT - LOCKED!")
    except Exception as e:
        print("DB ERROR:", e)

asyncio.run(test_write())
