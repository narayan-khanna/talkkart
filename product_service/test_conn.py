import asyncio
import asyncpg

async def test_connection():
    conn = await asyncpg.connect("postgresql://myuser:mysecretpassword@localhost:5432/productdb")
    print("✅ Connected")
    await conn.close()

asyncio.run(test_connection())
