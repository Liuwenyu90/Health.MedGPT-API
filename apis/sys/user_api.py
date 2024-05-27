import asyncio
from datetime import datetime, timedelta
import time
from typing import Optional
import uuid
from fastapi import APIRouter, Depends, Form, HTTPException, Query, Request, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import or_
from sqlalchemy.orm import Session
from apis.base_api import base_api
from managers.common_manager import common_manager
from managers.log_manager import log_manager
from models.db_models import *
from models.database import get_db_session
from functools import wraps

router = APIRouter(
    prefix="/sys/user",
    tags=["sys_user"],
    responses={404: {
        "code": 404,
        "msg": "错误的请求"
    }},
)


# 查询会员列表
@router.api_route("/list", methods=["GET"])
async def user_list(request: Request,
                    _db: Session = Depends(get_db_session),
                    _login_account: Optional[dict] = Depends(
                        base_api.get_login_sys),
                    keyword: str = Query(None),
                    pageIndex: str = Query(1),
                    pageSize: str = Query(10)):

    await asyncio.sleep(0.001)

    # 查询
    query = _db.query(user_account_model)
    if keyword is not None and len(keyword.strip()) > 0:
        query = query.filter(
            or_(user_account_model.Mobile.like(f"%{keyword}%"),
                user_account_model.NickName.like(f"%{keyword}%")))

    # 排序分页
    total_count = query.count()
    data_list = query.order_by(user_account_model.AddDate.desc()).offset(
        (pageIndex - 1) * pageSize).limit(pageSize).all()

    data = {
        "Count": total_count,
        "List": [data_item.to_dict() for data_item in data_list]
    }

    return base_api.ReturnData(data=data)


# 添加用户账户
@router.api_route("/add", methods=["GET", "POST"])
async def add_user(request: Request,
                   _db: Session = Depends(get_db_session),
                   _login_account: Optional[dict] = Depends(
                       base_api.get_login_sys),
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
