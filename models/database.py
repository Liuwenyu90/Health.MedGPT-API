from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from configs.config import DATABASE

DATABASE_URL = f'mysql+pymysql://{DATABASE.user}:{DATABASE.password}@{DATABASE.host}:{DATABASE.port}/{DATABASE.database}'
engine = create_engine(DATABASE_URL, echo=False)  # echo=True 打印SQL
session_maker = sessionmaker(bind=engine, autocommit=False, autoflush=False)

def get_db_session():
    _db = session_maker()
    try:
        yield _db
    finally:
        _db.close()

# DATABASE_URL = f'mysql+aiomysql://{DATABASE.user}:{DATABASE.password}@{DATABASE.host}:{DATABASE.port}/{DATABASE.database}'
# engine = create_async_engine(DATABASE_URL, echo=False)  # echo=True 打印SQL
# session_maker = sessionmaker(bind=engine, autocommit=False, autoflush=False, class_=AsyncSession)


