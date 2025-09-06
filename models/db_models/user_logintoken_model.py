from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Text, String, Integer, DateTime, DOUBLE, DECIMAL, Float

Base = declarative_base() 

class user_logintoken_model(Base):
    '''账号登录token表'''
    __tablename__ = 'user_logintoken'

    Id = Column(Integer, primary_key=True)
    '''ID'''
    AccountType = Column(String(50), nullable=False)
    '''账号类型(sys_account、user_account)'''
    AccountId = Column(Integer, nullable=False)
    '''登录账号ID'''
    LoginToken = Column(String(128), nullable=False)
    '''登录Token'''
    LoginDate = Column(DateTime, nullable=False)
    '''登录时间'''
    ExpireDate = Column(DateTime, nullable=False)
    '''登录过期时间'''
    LoginIP = Column(String(50), nullable=True)
    '''登录IP'''

    def to_dict(_self):
        return {
            'Id': _self.Id,
            'AccountType': _self.AccountType,
            'AccountId': _self.AccountId,
            'LoginToken': _self.LoginToken,
            'LoginDate': _self.LoginDate.strftime('%Y-%m-%d %H:%M:%S') if _self.LoginDate is not None else None,
            'ExpireDate': _self.ExpireDate.strftime('%Y-%m-%d %H:%M:%S') if _self.ExpireDate is not None else None,
            'LoginIP': _self.LoginIP,
        }
