from datetime import datetime
import time
from typing import Optional
from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from apis.base_api import base_api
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


# 账号列表
@router.api_route("/list", methods=["GET", "POST"])
async def search_user(request: Request,
                      _login_user: Optional[dict] = Depends(
                          base_api.get_current_user),
                      _db: Session = Depends(get_db_session)):
    print("***** login_user *****", _login_user)
    a = int("11f")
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

    data = {"Count": total_count, "List": data_list}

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
    _user_account_model.Status = 1
    _user_account_model.AddDate = datetime.now()

    result = _db.add(_user_account_model)
    _db.commit()

    return {"result": result, "id": _user_account_model.Id}
