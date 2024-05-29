"""
用于设置数据库连接和会话管理，以便与MySQL数据库进行交互。
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from configs.config import DATABASE

DATABASE_URL = f'mysql+pymysql://{DATABASE.user}:{DATABASE.password}@{DATABASE.host}:{DATABASE.port}/{DATABASE.database}'
engine = create_engine(DATABASE_URL, echo=False)  # echo=True 打印SQL
session_maker = sessionmaker(bind=engine, autocommit=False, autoflush=False)

def get_db_session():
    '''
    生成器函数，用于创建和关闭数据库会话
    '''
    _db = session_maker()
    try:
        yield _db
    finally:
        _db.close()

