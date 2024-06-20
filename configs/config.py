from models.config_models import *

DATABASE = db_server_model(
    type="mysql+pymysql",  # 异步：aiomysql
    host="localhost",
    port=3306,
    user="root",
    password="123456",
    database="health_medgpt")
"""数据库连接配置"""

FileConfig = file_config_model(root_folder="static.files", root_url="files")
"""文件系统设置接口"""

