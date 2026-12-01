from sqlalchemy.engine import URL
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

url = URL.create("postgresql+psycopg",
                 host= os.getenv("DB_HOST"),
                 database=os.getenv("DB_NAME"),
                 username=os.getenv("DB_USER"),
                 port=int(os.getenv("DB_PORT")),
                 password=os.getenv("DB_PASSWORD"))

engine = create_async_engine(url, echo=True)

localsession = async_sessionmaker(bind=engine, expire_on_commit=False)

async def get_db():
    async with localsession() as conn:
        try:
            yield conn
        except Exception:
            await conn.rollback()
            raise
