import math
import time, datetime
from fastapi.responses import JSONResponse
import uvicorn
from fastapi import Depends, FastAPI, HTTPException, Request, Response, status
from starlette.middleware.cors import CORSMiddleware

from apis.api import user_api
from middlewares.RequestMiddleware import add_request_middleware

app = FastAPI()

# 处理跨域
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
# app.include_router(base_api)
# app.include_router(test_api)
app.include_router(user_api.router)


@app.get("/")
async def root():
    return {"code": "20000", "msg": "API启动成功"}


# 添加请求中间件
app.add_middleware(add_request_middleware)


# 处理HTTP异常处理器
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: Exception):
    print("\n******************* HTTPException ***************************",
          datetime.datetime.now())
    print(request.url)
    print(exc)
    print("*********************************************************")
    return JSONResponse(
        status_code=exc.status_code,
        content=exc.detail,
    )

# 处理所有其他异常
@app.exception_handler(Exception)
async def all_exception_handler(request: Request, exc: Exception):
    print("\n******************* Exception ***************************",
          datetime.datetime.now())
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "code": "50000",
            "msg": "Internal server error"
        },
    )


if __name__ == '__main__':
    uvicorn.run(app, port=6061)
