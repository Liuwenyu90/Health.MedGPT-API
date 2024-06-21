import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Text, String, Integer, DateTime, DOUBLE, DECIMAL, Float
from database import engine

Base = declarative_base() 

class sys_account_model(Base):
    '''管理员账号表'''
    __tablename__ = 'sys_account'

    Id = Column(Integer, primary_key=True)
    '''ID'''
    LoginName = Column(String(50), nullable=False)
    '''登录账号'''
    Password = Column(String(50), nullable=False)
    '''登录密码'''
    Mobile = Column(String(50), nullable=True)
    '''手机号'''
    NickName = Column(String(50), nullable=True)
    '''昵称'''
    HeadImg = Column(String(500), nullable=True)
    '''头像地址'''
    Status = Column(Integer, nullable=False)
    '''状态（-1：删除、0：冻结、1：正常）'''
    AddDate = Column(DateTime, nullable=False)
    '''添加日期'''
    ActiveDate = Column(DateTime, nullable=True)
    '''最后活跃日期'''

    def to_dict(_self):
        return {
            'Id': _self.Id,
            'LoginName': _self.LoginName,
            'Password': _self.Password,
            'Mobile': _self.Mobile,
            'NickName': _self.NickName,
            'HeadImg': _self.HeadImg,
            'Status': _self.Status,
            'AddDate': _self.AddDate.strftime('%Y-%m-%d %H:%M:%S') if _self.AddDate is not None else None,
            'ActiveDate': _self.ActiveDate.strftime('%Y-%m-%d %H:%M:%S') if _self.ActiveDate is not None else None,
        }

if __name__ == '__main__':
    from sqlalchemy import create_engine
    Base.metadata.create_all(engine)
    print('管理员账号表创建成功')