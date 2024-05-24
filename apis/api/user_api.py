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
    prefix="/api/user",
    tags=["user"],
    responses={404: {
        "description": "not found"
    }},
)


# 账号登录
@router.post("/login")
async def user_login(request: Request,
                     _db: Session = Depends(get_db_session),
                     mobile: str = Form(None, length=11, description="手机号"),
                     password: str = Form(None,
                                          min_length=6,
                                          max_length=32,
                                          description="登录密码")):

    if mobile is None or password is None:
        return base_api.ReturnError(msg="请输入手机号和密码")

    # 根据手机号查询
    userModel = _db.query(user_account_model).filter_by(Mobile=mobile,
                                                        Status=1).first()

    if userModel is None or userModel.Password.lower(
    ) != common_manager.to_md5(password):
        return base_api.ReturnError(msg="用户名或密码错误")

    # 更新活跃日期
    userModel.ActiveDate = datetime.now()

    # 生成本次登录的Token
    loginToken = f"{mobile}_{datetime.now().strftime('%Y%m%d%H%M%S')}_{str(uuid.uuid4()).replace('-', '')}"

    tokenModel = user_logintoken_model()
    tokenModel.UserId = userModel.Id
    tokenModel.LoginToken = loginToken
    tokenModel.LoginDate = datetime.now()
    tokenModel.ExpireDate = datetime.now() + timedelta(hours=4)
    tokenModel.LoginIP = f"{request.client.host}:{request.client.port}"

    _db.add(tokenModel)
    _db.commit()

    data = {
        "Id": userModel.Id,
        "Mobile": userModel.Mobile,
        "NickName": userModel.NickName,
        "HeadImg": userModel.HeadImg,
        "AddDate": userModel.AddDate,
        "LoginToken": tokenModel.LoginToken,
        "ExpireDate": tokenModel.ExpireDate
    }

    return base_api.ReturnData(msg="登录成功", data=data)


# 账号列表
@router.api_route("/list", methods=["GET", "POST"])
async def search_user(
        request: Request,
        _db: Session = Depends(get_db_session),
        #_login_user: Optional[dict] = Depends(base_api.get_current_user),
        mobile: str = Form(None),
):
    await asyncio.sleep(0.001)

    # 获取参数
    _form = await request.form()
    keyword = _form.get("keyword") or request.query_params.get("keyword")
    mobile = _form.get("mobile") or request.query_params.get("mobile")
    pageIndex = int(
        _form.get("pageIndex") or request.query_params.get("pageIndex") or "1")
    pageSize = int(
        _form.get("pageSize") or request.query_params.get("pageSize") or "10")

    # 查询
    query = _db.query(user_account_model)
    if keyword is not None and len(keyword) > 0:
        query = query.filter(user_account_model.Mobile.like(f"%{keyword}%"))
    if mobile is not None and len(mobile) > 0:
        query = query.filter_by(Mobile=mobile)

    # 排序分页
    total_count = query.count()
    data_list = query.order_by(user_account_model.AddDate.desc()).offset(
        (pageIndex - 1) * pageSize).limit(pageSize).all()

    data = {"Count": total_count, "List": [data_item.to_dict() for data_item in data_list]}

    return base_api.ReturnData(data=data)


# 添加账户
@router.api_route("/add", methods=["GET", "POST"])
async def add_user(request: Request,
                   _db: Session = Depends(get_db_session),
                   mobile: str = Form(None)):
    # 参数
    _form = await request.form()
    mobile = _form.get("mobile") or request.query_params.get("mobile")

    _user_account_model = user_account_model()
    _user_account_model.Mobile = mobile
    _user_account_model.Password = common_manager.to_md5("123456")
    _user_account_model.NickName = mobile
    _user_account_model.Status = 1
    _user_account_model.AddDate = datetime.now()

    result = _db.add(_user_account_model)
    _db.commit()

    return base_api.ReturnData(data=_user_account_model.to_dict())


@router.api_route("/test", methods=["GET", "POST"])
async def test():
    
    print(f"Starting task at {datetime.now()}")  
    await asyncio.sleep(0.0001)
        
    print(f"Finishing task at {datetime.now()}")
    
    return datetime.now()
