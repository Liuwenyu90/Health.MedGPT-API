import asyncio
from datetime import datetime, timedelta
import json
import requests
import os
import time
from typing import List, Optional
import uuid
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, UploadFile, status, Path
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

# LangChain
# from langchain.chat_models import ChatOpenAI
# from langchain.chains import ConversationChain
# from langchain.memory import ConversationBufferMemory, ConversationSummaryBufferMemory
# from langchain.prompts import PromptTemplate

router = APIRouter(prefix="/sys/llm", tags=["sys_llm"])

# llm = ChatOpenAI(temperature=0.3,
#         #  api_key="sk-8md7idZ8Xq68FOZNBdAb823e9cAf4d51B1377748BdDd7c38",
#         #  base_url="https://api.claudeshop.top/v1")
#             api_key="sk-1yJfl7LSgUKGIBxKdBJ3HDcm6vCd7uhUow2RRTr2ZE4yjUFL", # gpt3.5
#             base_url="https://api.chatanywhere.tech/v1")

# custom_prompt_template = """
# The following is a professional conversation between a human and an AI.
# When humans ask you who you are, you should say, "I am Li Shizhen, a TCM diagnosis and treatment assistant".
# The AI is knowledgeable and provides insightful information with a sprinkle of humor. 
# If the AI doesn't know the answer, it admits it with grace.

# Current conversation:
# {history}
# Human: {input}
# AI:
# """
# custom_prompt = PromptTemplate(input_variables=["history", "input"], template=custom_prompt_template)
# memory = ConversationSummaryBufferMemory(llm=llm, max_token_limit=1000)
# conversation = ConversationChain(llm=llm, memory=memory, prompt=custom_prompt, verbose=True)

# @router.api_route("/gpt", methods=["Post"], response_model=None)
# async def gpt(request: Request,
#                _db: Session = Depends(get_db_session),
#                _login_account: Optional[sys_account_model] = Depends(
#                    base_api.get_login_sys, ),
#                content: str = Form(...)):
    
#     response = conversation.predict(input=content)

#     # 定义请求体
#     _data = {
#         "MessageId": 2,
#         "UserId": 0,
#         "MessageContent": response
#     }

#     return base_api.ReturnData(msg="发送成功", data=_data)

@router.api_route("/kimi", methods=["Post"], response_model=None)
async def kimi(request: Request,
               _db: Session = Depends(get_db_session),
               _login_account: Optional[sys_account_model] = Depends(base_api.get_login_sys, ),
               _login_token: Optional[user_logintoken_model] = Depends(base_api.get_login_token,),
               talkId: int = Form(None),
               promptId: int = Form(...),
               content: str = Form(...)):

    if not _login_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    promptModel = _db.query(llm_prompt_model).filter(
        llm_prompt_model.Id == promptId).first()

    if not promptModel:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Prompt not found")

    talkModel = _db.query(llm_talk_model).filter(
        # llm_talk_model.AccountId == _login_account.Id,
        llm_talk_model.Id == talkId).first()
    
    if not talkModel:
        talkModel = llm_talk_model(
        AccountType=_login_token.AccountType, 
        AccountId=_login_token.AccountId,  
        PromptId=promptModel.Id,  
        PromptContent=promptModel.PromptContent,
        LLMModel=promptModel.ModelName,
        Status=1,
        AddDate=datetime.now()
        )
        _db.add(talkModel)
        _db.commit()
        _db.refresh(talkModel)

    # 查询talk_message的历史记录
    talkMessageList = _db.query(llm_talk_message_model).filter(
        llm_talk_message_model.TalkId == talkModel.Id).all()

    push_message_list = [{
    "role": "system",
    "content": promptModel.PromptContent
    }]
    for message in talkMessageList:
        push_message_list.append({"Role":message.Role,"Content":message.Content})
        
    # 定义URL和头部信息
    url = 'https://api.moonshot.cn/v1/chat/completions'
    headers = {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer sk-w7qNrqHDpi62gcaaEcA74YpYhFZv3WNwbFNzHFltmIhOtY3J'sk-1i7UeVusdvfq0lMX2sLY5oZiHU56asnTmSwjjTNANXNCJOWl
    }

    # 定义请求体，包括历史消息和当前用户输入
    data = {
        "model": "moonshot-v1-8k",
        "messages": push_message_list,
        "temperature": 0.3
    }
    json_data = json.dumps(data)
    # 发送请求到外部 API
    try:
        response = requests.post(url, headers=headers, data=json_data, proxies={"http": None, "https": None})
        response.raise_for_status()
        res_data = response.json()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

    res_message = res_data["choices"][0]["message"]["content"]
    res_total_tokens = res_data["usage"]["total_tokens"]

    # 存储用户消息
    user_message = llm_talk_message_model(
        TalkId=talkModel.Id,
        Content=content,
        Role='user',
        Status=1,
        AddDate=datetime.now()
    )
    _db.add(user_message)
    _db.commit()

    # 存储助手消息
    assistant_message = llm_talk_message_model(
        TalkId=talkModel.Id,
        Role='assistant',
        Content=res_data["choices"][0]["message"]["content"],
        TotalToken=res_total_tokens,
        SendMessageId=user_message.Id,  # 关联用户消息
        Status=1,
        AddDate=datetime.now()
    )
    _db.add(assistant_message)
    _db.commit()

    _data = {
        "TalkId": talkModel.Id,
        "MessageList": {
            "MessageId": user_message.Id,
            "UserId": talkModel.AccountId,
            "TotalTokens": res_total_tokens,
            "MessageContent": res_message
        }
    }
    # 返回响应
    return base_api.ReturnData(msg="发送成功并存储对话", data=_data)

@router.api_route("/messages_history", methods=["GET"], response_model=None)
async def messages_history(request: Request,
                           _db: Session = Depends(get_db_session),
                           _login_account: Optional[sys_account_model] = Depends(base_api.get_login_sys, ),
                           _login_token: Optional[user_logintoken_model] = Depends(base_api.get_login_token,),
                           talkId: int = Form(...)):

    if not _login_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    # 查询对应对话 ID 的消息历史
    talkModel = _db.query(llm_talk_model).filter(llm_talk_model.Id == talkId).first()
    if not talkModel:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Talk not found")

    talkMessageList = _db.query(llm_talk_message_model).filter(llm_talk_message_model.TalkId == talkId).all()
    if not talkMessageList:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No messages found for this talk")

    # 准备返回的数据
    message_list = [{
        "MessageId": message.Id,
        "UserId": talkModel.AccountId,
        "Role": message.Role,
        "Content": message.Content,
        "AddDate": message.AddDate
    } for message in talkMessageList]

    _data = {
        "TalkId": talkModel.Id,
        "MessageList": message_list
    }

    # 返回响应
    return base_api.ReturnData(msg="获取历史消息成功", data=_data)

@router.api_route("/qwen", methods=["Post"], response_model=None)
async def qwen(request: Request,
               _db: Session = Depends(get_db_session),
               _login_account: Optional[sys_account_model] = Depends(
                   base_api.get_login_sys, ),
               content: str = Form(...)):

    url = 'https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions'
    headers = {
        'Content-Type':
        'application/json',
        'Authorization':
        'Bearer sk-fd69da54acee4c1ca606000fd24811ce'
    }

    data = {
        "model":
        "qwen-turbo",
        "messages": [{
            "role": "system",
            "content": "你是一个基于qwen大语言模型的老中医，名字叫华佗"
        }, {
            "role": "user",
            "content": content
        }],
        "temperature":
        0.3
    }

    json_data = json.dumps(data)
    response = requests.post(url, headers=headers, data=json_data)
    res_data = json.loads(response.text)
    
    _data = {
        "MessageId": 2,
        "UserId": 0,
        "MessageContent": res_data['choices'][0]['message']["content"]
    }

    return base_api.ReturnData(msg="发送成功", data=_data)


@router.api_route("/medgpt", methods=["Post"], response_model=None)
async def medgpt(request: Request,
               _db: Session = Depends(get_db_session),
            #    _login_account: Optional[sys_account_model] = Depends(
                #    base_api.get_login_sys, ),
               content: str = Form(...)):

    url = 'http://202.127.200.31:30001/v1/chat/completions'
    headers = {
        'Content-Type':
        'application/json',
    }

    data = {        
        "model" : "string",
        "messages" : [{
            "role" : "system",
            "content" : "你是一个基于MedGPT模型生成的老中医，名字叫华佗"
        },{
            "role" : "user",
            "content" : "患者神清，精神差，饮纳可，夜寐安，左侧肢体活动不利;舌质淡红;苔质薄;苔色白;脉象：濡,虚样"
        }],
        "do_sample" : True,
        "temperature" : 0,
        "top_p" : 0,
        "n" : 1,
        "max_tokens" : 0,
        "stream" : False
    }

    # 将请求体转换为JSON格式
    json_data = json.dumps(data)
    response = requests.post(url, headers=headers, data=json_data)
    res_data = json.loads(response.text)
    
    _data = {
        "MessageId": 2,
        "UserId": 0,
        "MessageContent": res_data["choices"][0]["message"]["content"]
    }

    return base_api.ReturnData(msg="发送成功", data=_data)