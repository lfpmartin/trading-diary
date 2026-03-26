import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import AsyncSessionLocal
from app.api.trades import get_unified_trades

async def test():
    async with AsyncSessionLocal() as ds:
        try:
            res = await get_unified_trades(skip=0, limit=100, db=ds)
            print("Success!", len(res))
        except Exception as e:
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test())
