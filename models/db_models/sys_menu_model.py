from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Text, String, Integer, DateTime, DOUBLE, DECIMAL, Float

Base = declarative_base() 

class sys_menu_model(Base):
    '''管理后台菜单表'''
    __tablename__ = 'sys_menu'

    Id = Column(Integer, primary_key=True)
    '''ID'''
    ParentId = Column(Integer, nullable=False)
    '''上级菜单ID'''
    MenuName = Column(String(255), nullable=False)
    '''菜单名称'''
    MenuIcon = Column(String(255), nullable=True)
    '''菜单图标'''
    MenuUrl = Column(String(255), nullable=True)
    '''菜单链接'''
    Sort = Column(Integer, nullable=True)
    '''排序'''
    Status = Column(Integer, nullable=False)
    '''状态（-1：删除、0：冻结、1：正常）'''
    AddDate = Column(DateTime, nullable=False)
    '''添加日期'''

    def to_dict(_self):
        return {
            'Id': _self.Id,
            'ParentId': _self.ParentId,
            'MenuName': _self.MenuName,
            'MenuIcon': _self.MenuIcon,
            'MenuUrl': _self.MenuUrl,
            'Sort': _self.Sort,
            'Status': _self.Status,
            'AddDate': _self.AddDate.strftime('%Y-%m-%d %H:%M:%S') if _self.AddDate is not None else None,
        }
