'''
为用户端API提供一个基础结构，包括身份验证、数据库查询、以及统一的响应格式
'''

from datetime import datetime
from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer

from models.database import *
from models.db_models import *

class base_api:
    """用户端BaseAPI"""

    oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

    # 权限校验,返回登录用户信息
    async def get_login_user(token: str = Depends(oauth2_scheme)):

        _db = session_maker()

        _tokenModel = _db.query(user_logintoken_model).filter(
            user_logintoken_model.AccountType == "user_account",
            user_logintoken_model.LoginToken == token,
            user_logintoken_model.ExpireDate > datetime.now()).first()
        if _tokenModel is not None:
            _accountModel = _db.query(user_account_model).filter(
                user_account_model.Id == _tokenModel.AccountId,
                user_account_model.Status > -1).first()

            if _accountModel is not None:
                _db.close()
                return _accountModel

        _db.close()
        # 任何步骤中未找到有效信息, 抛出一个HTTP异常
        credentials_exception = HTTPException(status_code=status.HTTP_200_OK,
                                              detail={
                                                  "code": "40100",
                                                  "msg": "请求未授权"
                                              })
        raise credentials_exception

    # 返回数据
    def ReturnData(code: int = 20000, msg: str = "请求成功", data=None):
        """返回请请求"""
        return {"code": code, "msg": msg, "data": data}

    # 返回数据
    def ReturnError(code: int = 50000, msg: str = "请求成功", data=None):
        """返回请请求"""
        return {"code": code, "msg": msg, "data": data}
