import json
import math
import time, datetime
from traceback import format_exc, print_exc
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import uvicorn
from fastapi import Depends, FastAPI, HTTPException, Request, Response, status
from starlette.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException

from configs.config import FileConfig
from managers.log_manager import log_manager
from runtime.exception_handler import exception_handler, http_exception_handler, request_exception_handler
from runtime.request_middleware import request_middleware

from apis.sys import llm_api, sys_account_api, prompt_api
from apis.sys import user_api as sys_user_api
from apis.sys import file_api as sys_file_api
from apis.api import user_account_api

app = FastAPI()

# 处理跨域
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 文件服务文件夹
app.mount(f"/{FileConfig.root_url}",
          StaticFiles(directory=FileConfig.root_folder),
          name="files")
# 资源文件
app.mount(f"/assets", StaticFiles(directory="assets"), name="assets")

# 注册admin_api路由
app.include_router(sys_account_api.router)
app.include_router(sys_user_api.router)
app.include_router(sys_file_api.router)
app.include_router(llm_api.router)
# 注册app_api路由
app.include_router(user_account_api.router)
app.include_router(prompt_api.router)

@app.get("/")
async def root():
    return {"code": "20000", "msg": "ok!"}


# 添加请求中间件
app.add_middleware(request_middleware)

# 添加异常处理
app.add_exception_handler(RequestValidationError, request_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(Exception, exception_handler)

if __name__ == '__main__':
    uvicorn.run(app, port=6061)
