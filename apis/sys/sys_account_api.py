import asyncio
from datetime import datetime, timedelta
import time
from typing import Optional
import uuid
from fastapi import APIRouter, Depends, Form, HTTPException, Query, Request, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from apis.sys.sys_base_api import sys_base_api
from managers.common_manager import common_manager
from managers.log_manager import log_manager
from models.db_models import *
from models.database import get_db_session
from functools import wraps

router = APIRouter(
    prefix="/sys/account",
    tags=["sys_account"],
    responses={404: {
        "description": "not found"
    }},
)

# 用户注册
@router.post("/register")
async def register_user(request: Request,
                        _db: Session = Depends(get_db_session),
                        loginName: str = Form(...),  # 确保loginName是必需的
                        password: str = Form(...),
                        mobile: str = Form(...),
                        nickName: str = Form(...)):
    # 检查账号是否已存在
    accountModel = _db.query(sys_account_model).filter_by(LoginName=loginName).first()
    if accountModel:
        return sys_base_api.ReturnError(msg="账号已存在")

    # 创建新的用户账户
    new_account = sys_account_model()
    new_account.LoginName = loginName
    new_account.Password = common_manager.to_md5(password)  # 确保密码被加密
    new_account.Mobile = mobile
    new_account.NickName = nickName
    new_account.Status = 1  # 假设新注册的用户状态为1，即激活状态
    new_account.AddDate = datetime.now()

    _db.add(new_account)
    _db.commit()

    return sys_base_api.ReturnData(msg="注册成功", data=new_account.to_dict())


# 账号登录
@router.post("/login")
async def account_login(request: Request,
                        _db: Session = Depends(get_db_session),
                        loginName: str = Form(None, description="登陆名"),
                        password: str = Form(None, description="登录密码")):

    if loginName is None or password is None:
        return sys_base_api.ReturnError(msg="请输入账号和密码")

    # 根据账号查询
    accountModel = _db.query(sys_account_model).filter_by(LoginName=loginName,
                                                          Status=1).first()

    if accountModel is None or accountModel.Password.lower(
    ) != common_manager.to_md5(password):
        return sys_base_api.ReturnError(msg="账号或密码错误")

    # 更新活跃日期
    accountModel.ActiveDate = datetime.now()

    # 生成本次登录的Token
    loginToken = f"{loginName}_{datetime.now().strftime('%Y%m%d%H%M%S')}_{str(uuid.uuid4()).replace('-', '')}"

    tokenModel = user_logintoken_model()
    tokenModel.AccountType = "sys_account"
    tokenModel.AccountId = accountModel.Id
    tokenModel.LoginToken = loginToken
    tokenModel.LoginDate = datetime.now()
    tokenModel.ExpireDate = datetime.now() + timedelta(hours=8)
    tokenModel.LoginIP = f"{request.client.host}:{request.client.port}"

    _db.add(tokenModel)
    _db.commit()

    data = {
        "Id": accountModel.Id,
        "LoginName": accountModel.LoginName,
        "Mobile": accountModel.Mobile,
        "NickName": accountModel.NickName,
        "HeadImg": accountModel.HeadImg,
        "AddDate": accountModel.AddDate,
        "LoginToken": tokenModel.LoginToken,
        "ExpireDate": tokenModel.ExpireDate
    }

    return sys_base_api.ReturnData(msg="登录成功", data=data)
