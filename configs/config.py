from models.config_models import *

DATABASE = db_server_model(
    type="mysql+pymysql",      # 异步：aiomysql
    host="localhost",
    port=3308,
    user="root",
    password="123456",
    database="health_medgpt",
)
"""数据库连接配置"""
