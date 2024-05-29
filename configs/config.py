from models.config_models import *

DATABASE = db_server_model(
    type="mysql+pymysql",      # 异步：aiomysql
    host="localhost",
    port=3306,
    user="root",
    password="123456",
    database="medgpt",
)
"""数据库连接配置"""
