from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer


class base_api:
    """API"""

    # 权限校验,返回登录用户信息
    oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

    async def get_current_user(token: str = Depends(oauth2_scheme)):
        if len(token) >= 6:
            return {"LoginName": "15112345678", "token": token}

        # 抛出一个HTTP异常
        credentials_exception = HTTPException(status_code=status.HTTP_200_OK,
                                              detail={
                                                  "code": "40100",
                                                  "msg": "请求未授权"
                                              })
        raise credentials_exception

    # 返回数据
    def ReturnData(code=20000, msg="请求成功", data=None):
        """返回请请求"""
        return {"code": code, "msg": msg, "data": data}
