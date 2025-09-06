from datetime import datetime
from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer

from starlette.exceptions import HTTPException as StarletteHTTPException

from models.database import *
from models.db_models import *


class base_api:
    """BaseAPI"""

    oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

    # 权限校验,返回登录用户信息
    async def get_login_user(token: str = Depends(oauth2_scheme)):
        """权限校验,返回登录用户信息"""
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
        # 抛出一个HTTP异常
        raise StarletteHTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "code": "40100",
                "msg": "请求未授权"
            },
        )

    # 权限校验,返回登录的管理员账户信息
    async def get_login_sys(token: str = Depends(oauth2_scheme)):
        """权限校验,返回登录的管理员账户信息"""
        _db = session_maker()

        _tokenModel = _db.query(user_logintoken_model).filter(
            user_logintoken_model.AccountType == "sys_account",
            user_logintoken_model.LoginToken == token,
            user_logintoken_model.ExpireDate > datetime.now()).first()
        if _tokenModel is not None:

            _accountModel = _db.query(sys_account_model).filter(
                sys_account_model.Id == _tokenModel.AccountId,
                sys_account_model.Status > -1).first()

            if _accountModel is not None:
                # _accountModel.ActiveDate = datetime.now()
                # _db.commit()
                _db.close()
                return _accountModel

        _db.close()

        # 抛出一个401 HTTP异常
        raise StarletteHTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "code": "40100",
                "msg": "请求未授权"
            },
        )

    async def get_login_token(token: str = Depends(oauth2_scheme)):
        """权限校验，返回登录Token的信息"""
        _db = session_maker()

        token_model = _db.query(user_logintoken_model).filter(
            user_logintoken_model.LoginToken == token,
            user_logintoken_model.ExpireDate > datetime.now()).first()
        if token_model is not None:
            _db.close()  # 关闭数据库会话
            return token_model

        db.close()
        # 如果没有找到有效的token，抛出一个HTTP异常
        raise StarletteHTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "code": "40100",
                "msg": "请求未授权或Token无效"
            },
        )

    # 返回数据
    def ReturnData(code: int = 200, msg: str = "请求成功", data=None):
        """返回请请求"""
        return {"code": code, "msg": msg, "data": data}

    # 返回错误提示
    def ReturnError(code: int = 500, msg: str = "请求失败", data=None):
        """返回请请求"""
        return {"code": code, "msg": msg, "data": data}
