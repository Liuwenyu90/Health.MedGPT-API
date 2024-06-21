import asyncio
from datetime import datetime, timedelta
import time
from typing import Optional
import uuid
from fastapi import APIRouter, Depends, Form, HTTPException, Query, Request, status, FastAPI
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
    prefix="/api/member",
    tags=["member_account"],
    responses={404: {
        "code": 404,
        "msg": "错误的请求"
    }},
)


@router.post("/search")
async def member_search(request: Request, 
                        _db: Session = Depends(get_db_session),
                        keyword: str = Form(None, description="关键词"),                     
                        status: int = Form(1, description="状态"),
                        start_date: datetime = Form(None, description="开始日期"),
                        end_date: datetime = Form(None, description="结束日期"),
                        page: int = Form(1, ge=1, description="页码"),
                        page_size: int = Form(10, ge=1, description="每页大小")):
    query = _db.query(user_account_model)
    print(query)

    if keyword:
        query = query.filter(
            or_(
                user_account_model.Mobile.like(F"%{keyword}%"),
                user_account_model.NickName.like(f"%{keyword}%")
            )
        )

    if status is not None:
        query = query.filter(user_account_model.Status == 1)
    if start_date and end_date:
        query = query.filter(user_account_model.AddDate.between(start_date, end_date))

    # 按照注册日期倒序查询
    query = query.order_by(user_account_model.AddDate.desc())

    # 分页逻辑
    total_count = query.count()
    members = query.offset((page - 1) * page_size).limit(page_size).all()
    
    data = [  
        {
        "Id": member.Id,
        "Mobile": member.Mobile,  
        "NickName": member.NickName,
        "Status": member.Status,  
        "AddDate": member.AddDate,  # datatime.now
        "LastActiveDate": member.ActiveDate
        }
        for member in members  # ?
    ]
    return base_api.ReturnData(msg="搜索成功", data=data)


# 【添加会员】：录入用户资料（手机号、昵称）
@router.post("/add")
async def add_member(
    mobile: str = Form(...),
    nickname: str = Form(...),
    db: Session = Depends(get_db_session)
    ):
    # 检查手机号是否已注册
    if db.query(user_account_model).filter(user_account_model.Mobile == mobile).first():
        return base_api.ReturnError(msg="手机号已注册")
    
    new_member = user_account_model(Mobile=mobile, NickName=nickname)
    new_member.Status = 1  
    new_member.AddDate = datetime.datetime.now() 
    db.add(new_member)
    db.commit()
    return base_api.ReturnData(data=new_member.to_dict(), msg="会员添加成功")
# 【添加会员】（编辑）：修改用户资料（手机号、昵称）

@router.post("/edit")
async def edit_member(request: Request,
        id: int = Form(...),
        mobile: str = Form(...),
        nickname: str = Form(...),
        db: Session = Depends(get_db_session)
    ):
    print('789')
    member = db.query(user_account_model).filter(user_account_model.Id == id).first()
    if not member:
        return base_api.ReturnError(msg="会员不存在") # 缺失了对手机号是否已注册的校验逻辑，以避免不同会员间手机号重复的问题

    member.Mobile = mobile
    member.NickName = nickname
    db.commit()
    return base_api.ReturnData()
