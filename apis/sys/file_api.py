import asyncio
from datetime import datetime, timedelta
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

router = APIRouter(
    prefix="/sys/file",
    tags=["sys_file"],
    responses={404: {
        "code": 404,
        "msg": "错误的请求"
    }},
)

# 文件类型：image \ audio \ video
type_list = [{
    "type": "png",
    "value": "image"
}, {
    "type": "jpg",
    "value": "image"
}, {
    "type": "jpeg",
    "value": "image"
}, {
    "type": "gif",
    "value": "image"
}]


# 上传文件
@router.api_route("/upload", methods=["Post"], response_model=None)
async def file_upload(
    request: Request,
    _db: Session = Depends(get_db_session),
    _login_account: Optional[sys_account_model] = Depends(
        base_api.get_login_sys),
    # file: UploadFile = File(...),
):
    form = await request.form()  # 获取多部分表单数据
    file: UploadFile = None

    # 遍历表单中的所有项，查找文件
    for name, value in form.items():
        if name == "file":
            file = value
            break

    if not file:
        return base_api.ReturnError(msg="未选择文件")
    # 获取文件扩展名
    _extend_name = file.filename.split('.')[-1]

    # 文件类型：image \ audio \ video
    file_types = [item for item in type_list if item["type"] == _extend_name]
    if file_types is None or len(file_types) == 0:
        return base_api.ReturnError(msg="错误的文件类型")

    file_type = file_types[0]["value"]

    # 是否为临时文件（1：是，0：否）
    # isTemp = request.form.get("isTemp") or request.args.get("isTemp") or 1

    # 创建文件子目录
    sub_folder = os.path.join(file_type, str(datetime.now().year),
                              str(datetime.now().month),
                              str(datetime.now().day))
    os.makedirs(os.path.join(FileConfig.root_folder, sub_folder),
                exist_ok=True)

    # 生成UUID作为新文件名
    _fileId = str(uuid.uuid4()).replace("-", "")
    fileName = f"{_fileId}.{_extend_name}"

    # 构建完整的文件存储路径
    filePath = os.path.join(FileConfig.root_folder, sub_folder, fileName)
    file_url = (FileConfig.root_url + "\\" + sub_folder + "\\" +
                fileName).replace("\\", "/")

    print("\n\n*****开始上传文件：", filePath, file.filename)

    # 将文件保存到目标路径
    # file.save(filePath)
    contents = await file.read()
    with open(filePath, "wb") as f:
        f.write(contents)

    print("*****上传文件完成：", file_url)

    # 存入数据库
    fileModel = tb_file_model()
    fileModel.AccountType = AccountType.SYS_ACCOUNT
    fileModel.AccountId = _login_account.Id
    fileModel.FileId = _fileId
    fileModel.FileType = file.content_type
    fileModel.FileName = file.filename
    fileModel.FileSize = os.path.getsize(filePath)
    fileModel.FilePath = filePath
    fileModel.FileUrl = file_url
    fileModel.AddDate = datetime.now()
    fileModel.IsTemp = 0

    _db.add(fileModel)
    _db.commit()

    host = request.url.scheme + "://" + request.url.hostname + ":" + str(
        request.url.port) + "/"
    _data = {"FileHost": host, "FilePath": file_url}
    return base_api.ReturnData(msg="上传成功", data=_data)
