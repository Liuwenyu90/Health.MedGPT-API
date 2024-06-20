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
    prefix="/sys/account",
    tags=["sys_account"],
    responses={404: {
        "code": 404,
        "msg": "错误的请求"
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


@router.post("/test")
def test(request: Request,
        _db: Session = Depends(get_db_session),
        _login_account: Optional[sys_account_model] = Depends(
            base_api.get_login_sys)):
    
    return base_api.ReturnData(msg="test api")


# 账号登录
@router.post("/login")
async def account_login(request: Request,
                        _db: Session = Depends(get_db_session),
                        loginName: str = Form(None, description="登陆名"),
                        password: str = Form(None, description="登录密码")):
    print(Session)
    if loginName is None or len(
            loginName.strip()) == 0 or password is None or len(
                password.strip()) == 0:
        return base_api.ReturnError(msg="请输入手机号和密码")

    # 根据账号查询
    accountModel = _db.query(sys_account_model).filter_by(LoginName=loginName,
                                                          Status=1).first()
    
    # 根据手机号查询
    if accountModel is None:
        accountModel = _db.query(sys_account_model).filter_by(Mobile=loginName,
                                                          Status=1).first()

    if accountModel is None or accountModel.Password.lower(
    ) != common_manager.to_md5(password):
        return base_api.ReturnError(msg="账号或密码错误")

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
        "AddDate": accountModel.AddDate.strftime('%Y-%m-%d %H:%M:%S'),
        "LoginToken": tokenModel.LoginToken,
        "ExpireDate": tokenModel.ExpireDate
    }

    return base_api.ReturnData(msg="登录成功", data=data)


# 修改账号信息
@router.post("/edit")
async def edit_account(
        request: Request,
        _db: Session = Depends(get_db_session),
        _login_account: Optional[sys_account_model] = Depends(
            base_api.get_login_sys),
        nickName: str = Form(None, description="昵称"),
        headImg: str = Form(None, description="头像"),
        mobile: str = Form(None, description="手机号"),
):

    if nickName is None or len(nickName.strip()) == 0:
        return base_api.ReturnError(msg="请输入昵称")
    if headImg is None or len(headImg.strip()) == 0:
        return base_api.ReturnError(msg="请上传头像")
    if mobile is None or len(mobile.strip()) == 0:
        return base_api.ReturnError(msg="请输入手机号")

    accountModel = _db.query(sys_account_model).filter(
        sys_account_model.Id == _login_account.Id, sys_account_model.Status
        > -1).first()

    accountModel.NickName = nickName
    accountModel.HeadImg = headImg
    accountModel.Mobile = mobile

    _db.commit()

    data = True

    return base_api.ReturnData(msg="修改成功", data=data)


# 获取登录的账号资料
@router.api_route("/detail", methods=["Get", "Post"], response_model=None)
async def get_sys_account(
    request: Request,
    _db: Session = Depends(get_db_session),
    _login_account: Optional[sys_account_model] = Depends(
        base_api.get_login_sys)):

    _token = request.headers.get("Authorization").replace("Bearer ", "")

    tokenModel = _db.query(user_logintoken_model).filter(
        user_logintoken_model.AccountType == "sys_account",
        user_logintoken_model.AccountId == _login_account.Id,
        user_logintoken_model.LoginToken == _token).first()

    data = {
        "Id": _login_account.Id,
        "LoginName": _login_account.LoginName,
        "Mobile": _login_account.Mobile,
        "NickName": _login_account.NickName,
        "HeadImg": _login_account.HeadImg,
        "AddDate": _login_account.AddDate.strftime('%Y-%m-%d %H:%M:%S'),
        "LoginToken": tokenModel.LoginToken,
        "ExpireDate": tokenModel.ExpireDate.strftime('%Y-%m-%d %H:%M:%S'),
    }

    return base_api.ReturnData(msg="修改成功", data=data)


# 获取管理后台菜单
@router.api_route("/getmenu", methods=["Get", "Post"], response_model=None)
async def get_sys_menu(request: Request,
                       _db: Session = Depends(get_db_session),
                       _login_account: Optional[sys_account_model] = Depends(
                           base_api.get_login_sys)):

    menuList = _db.query(sys_menu_model).filter(
        sys_menu_model.Status == 1).order_by(sys_menu_model.Sort.desc(),
                                             sys_menu_model.Id.asc()).all()

    data = [{
        'MenuId': item.Id,
        'ParentId': item.ParentId,
        'MenuName': item.MenuName,
        'MenuIcon': item.MenuIcon,
        'MenuUrl': item.MenuUrl
    } for item in menuList]

    return base_api.ReturnData(data=data)


# 修改账号密码
@router.post("/EditPassword")
async def edit_accountpassward(
        request: Request,
        _db: Session = Depends(get_db_session),
        _login_account: Optional[sys_account_model] = Depends(
            base_api.get_login_sys),
        password: str = Form(None, description="原密码"),
        newPassword: str = Form(None, description="新密码"),
        checkNewPassword: str = Form(None, description="请再次输入密码"),
):

    if password is None or len(password.strip()) == 0:
        return base_api.ReturnError(msg="请输入原密码")
    
    accountModel = _db.query(sys_account_model).filter(
        sys_account_model.Password == _login_account.Password, sys_account_model.Status
        > -1).first()
    # print("*"*50)
    # print(accountModel.Password)
    
    if newPassword is None or len(newPassword.strip()) == 0:
        return base_api.ReturnError(msg="请输入新密码")
    if checkNewPassword is None or len(checkNewPassword.strip()) == 0:
        return base_api.ReturnError(msg="请再次输入新密码")
    

    if common_manager.to_md5(password) != accountModel.Password:
        return base_api.ReturnError(msg="原密码输入错误")
    if newPassword == password:
        return base_api.ReturnError(msg="新密码不能与原密码相同")
    if checkNewPassword != newPassword:
        return base_api.ReturnError(msg="两次输入的新密码不一致，请确认后再输入")
    
    accountModel.Password = common_manager.to_md5(newPassword)

    _db.commit()

    data = True

    return base_api.ReturnData(msg="修改密码成功", data=data)

