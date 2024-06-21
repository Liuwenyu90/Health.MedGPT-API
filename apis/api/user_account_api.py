import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
from datetime import datetime, timedelta
import time
from typing import Optional
import uuid
from fastapi import APIRouter, Depends, Form, HTTPException, Query, Request, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from apis.base_api import base_api
from managers.common_manager import common_manager
from managers.log_manager import log_manager
from models.db_models import *
from models.database import get_db_session
from functools import wraps

router = APIRouter(
    prefix="/api/account",
    tags=["user_account"],
    responses={404: {
        "code": 404,
        "msg": "错误的请求"
    }},
)

# 账号登录  
@router.post("/login")
async def user_login(request: Request,
                     _db: Session = Depends(get_db_session),
                     mobile: str = Form(None, description="手机号"),
                     password: str = Form(None, description="登录密码")):

    if mobile is None or len(mobile.strip()) == 0 or password is None or len(
            password.strip()) == 0:
        return base_api.ReturnError(msg="请输入手机号和密码")

    # 根据手机号查询
    accountModel = _db.query(user_account_model).filter_by(Mobile=mobile,
                                                           Status=1).first()

    if accountModel is None or accountModel.Password.lower(
    ) != common_manager.to_md5(password):
        return base_api.ReturnError(msg="用户名或密码错误")

    # 更新活跃日期
    accountModel.ActiveDate = datetime.now()

    # 生成本次登录的Token
    loginToken = f"{mobile}_{datetime.now().strftime('%Y%m%d%H%M%S')}_{str(uuid.uuid4()).replace('-', '')}"

    tokenModel = user_logintoken_model()
    tokenModel.AccountType = "user_account"
    tokenModel.AccountId = accountModel.Id
    tokenModel.LoginToken = loginToken
    tokenModel.LoginDate = datetime.now()
    tokenModel.ExpireDate = datetime.now() + timedelta(hours=4)
    tokenModel.LoginIP = f"{request.client.host}:{request.client.port}"

    _db.add(tokenModel)
    _db.commit()

    data = {
        "Id": accountModel.Id,
        "Mobile": accountModel.Mobile,
        "NickName": accountModel.NickName,
        "HeadImg": accountModel.HeadImg,
        "AddDate": accountModel.AddDate,
        "LoginToken": tokenModel.LoginToken,
        "ExpireDate": tokenModel.ExpireDate
    }

    return base_api.ReturnData(msg="登录成功", data=data)


# 账户注册
@router.post("/reg")
async def add_user(request: Request,
                   _db: Session = Depends(get_db_session),
                   loginName: str = Form(None),
                   mobile: str = Form(None),
                   password: str = Form(None)):
    if mobile is None or len(mobile.strip()) != 11:
        return base_api.ReturnError()

    accountModel = _db.query(user_account_model).filter(
        user_account_model.Mobile == mobile, user_account_model.Status
        > -1).first()

    if accountModel is not None:
        return base_api.ReturnError(msg="手机号已注册")

    accountModel = user_account_model()
    accountModel.Mobile = mobile
    accountModel.Password = common_manager.to_md5(password)
    accountModel.NickName = mobile
    accountModel.Status = 1
    accountModel.AddDate = datetime.now()

    result = _db.add(accountModel)
    _db.commit()

    if accountModel.Id > 0:
        return base_api.ReturnData(data=accountModel.to_dict(), msg="注册成功")
    else:
        return base_api.ReturnData(data=False, msg="")
