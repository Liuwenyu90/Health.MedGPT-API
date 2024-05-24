import math
import time

from fastapi import Request
from fastapi.responses import StreamingResponse
from starlette.middleware.base import BaseHTTPMiddleware

from managers.log_manager import log_manager


# http请求中间件
class request_middleware(BaseHTTPMiddleware):
    '''http请求中间件'''

    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        print(
            "\n==================================== Request =========================================="
        )
        title = f"【{request.method}】{str(request.url)}"
        log_manager.write(type="request", title=title)
        print(title)

        # 等待请求结束
        response = await call_next(request)

        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(
            math.floor(process_time * 1000))
        response.headers["server"] = "yxl"

        # 推送请求记录到
        print(
            "===================================== Response ========================================\n"
        )
        return response
