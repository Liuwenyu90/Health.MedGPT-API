import math
import time

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware


# http请求中间件
# async def add_request_middleware(request: Request, call_next):
class add_request_middleware(BaseHTTPMiddleware):  
    '''http请求中间件'''
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        print(
            "\n************************** request *******************************"
        )
        print(request.url)
        
        response = await call_next(request)
        
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(math.floor(process_time * 1000))
        response.headers["server"] = "yxl"
        
        response_body = await response.body()
        print(response_body)
        print(
            "************************** response *******************************"
        )
        return response
