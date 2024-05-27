from traceback import format_exc
from fastapi import HTTPException, Request, status
from fastapi.responses import JSONResponse

from managers.log_manager import log_manager


# 处理HTTP异常
async def http_exception_handler(request: Request, exc: HTTPException):
    print("**********http exception***********", exc.status_code)
    if exc.status_code == 401:
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "code": 401,
                "msg": "请求未授权"
            },
            headers={"Content-Type": "application/json"},
        )
    elif exc.status_code == 404:
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "code": 404,
                "msg": "错误的请求"
            },
            headers={"Content-Type": "application/json"},
        )
    else:
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "code": exc.status_code,
                "msg": "错误的请求"
            },
            headers={"Content-Type": "application/json"},
        )


# 处理其他异常
async def exception_handler(request: Request, exc: Exception):
    # print("\n******************* Exception Begin ***************************",
    #       datetime.datetime.now())
    # print(request.url)
    # print(ex) 

    # print("********************* Exception End **************************")
    traceback_info = format_exc()
    log_manager.write_error("【URL】" + str(request.url), traceback_info)

    data = {"code": "500", "msg": "服务异常"}
    return JSONResponse(status_code=status.HTTP_200_OK, content=data)
