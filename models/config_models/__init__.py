class db_server_model:
    """数据库设置"""

    def __init__(self, type, host, port, user, password, database):
        self.type = type
        """数据库类型"""
        self.host = host
        """主机名"""
        self.port = port
        """端口号"""
        self.user = user
        """账号"""
        self.password = password
        """密码"""
        self.database = database
        """数据库名"""
        
class file_config_model:
    """文件设置"""

    def __init__(self, _root_folder, _root_url):
        self.root_folder = _root_folder
        """文件根目录"""
        self.root_url = _root_url
        """文件根路由"""