import asyncio
from datetime import datetime, timedelta
import json
import requests
import os
import time
from typing import List, Optional
import uuid
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, UploadFile, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from apis.base_api import base_api
from configs.config import FileConfig
from managers.common_manager import common_manager
from managers.log_manager import log_manager
from models.db_models import *
from models.database import get_db_session
from functools import wraps

from models.enum import AccountType

router = APIRouter(prefix="/sys/llm", tags=["sys_llm"])


# 发送kimi对话
@router.api_route("/kimi", methods=["Post"], response_model=None)
async def kimi(request: Request,
               _db: Session = Depends(get_db_session),
               _login_account: Optional[sys_account_model] = Depends(
                   base_api.get_login_sys, ),
               content: str = Form(...)):

    # 定义URL和头部信息
    url = 'https://api.moonshot.cn/v1/chat/completions'
    headers = {
        'Content-Type':
        'application/json',
        'Authorization':
        'Bearer sk-w7qNrqHDpi62gcaaEcA74YpYhFZv3WNwbFNzHFltmIhOtY3J'
    }

    # 定义请求体
    data = {
        "model":
        "moonshot-v1-8k",
        "messages": [{
            "role": "system",
            "content": "你是一个老中医，名字叫华佗"
        }, {
            "role": "user",
            "content": content
        }],
        "temperature":
        0.3
    }

    # 将请求体转换为JSON格式
    json_data = json.dumps(data)

    # 发送POST请求
    response = requests.post(url, headers=headers, data=json_data)
    
    res_data = json.loads(response.text)
    
    _data = {
        "MessageId": 2,
        "UserId": 0,
        "MessageContent": res_data["choices"][0]["message"]["content"]
    }

    return base_api.ReturnData(msg="发送成功", data=_data)
