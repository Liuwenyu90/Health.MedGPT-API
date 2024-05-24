import math
import time

from fastapi import Request
from fastapi.responses import StreamingResponse
from starlette.middleware.base import BaseHTTPMiddleware


# http请求中间件
class request_middleware(BaseHTTPMiddleware):  
    '''http请求中间件'''
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        print(
            "\n==================================== Request ==========================================\n"
        )
        print(request.url)
        
        response = await call_next(request)
        
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(math.floor(process_time * 1000))
        response.headers["server"] = "yxl"
        
        print(
            "\n===================================== Response ========================================\n"
        )
        return response
