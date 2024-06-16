from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query, Form
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_

from apis.base_api import base_api
from models.db_models import llm_prompt_model as llm_prompt
from models.database import get_db_session

router = APIRouter(
    prefix="/api/prompt",
    tags=["Prompt管理"],
    responses={404: {
        "code": 404,
        "msg": "Not Found"
    }},
)

# 新建接口
@router.post("/createPrompt")
async def create_prompt(prompt_name: str = Form(...),
                        prompt_icon: str = Form(...),
                        prompt_intro: str = Form(...),
                        prompt_content: str = Form(...),
                        status: int = Form(...),
                        _db: Session = Depends(get_db_session)):
    """
    新建 Prompt
    """
    prompt = llm_prompt(
        PromptName=prompt_name,
        PromptIcon=prompt_icon,
        PromptIntro=prompt_intro,
        PromptContent=prompt_content,
        Sort=0,  # 默认排序值为 0
        Status=status,
        AddDate=datetime.now()
    )
    _db.add(prompt)
    _db.commit()
    return base_api.ReturnData(msg="创建成功")

# 搜索接口
@router.get("/searchPrompt")
async def search_prompts(keyword: Optional[str] = Form(None, description="搜索关键词"),
                         status: Optional[int] = Form(None, description="状态"),
                         _db: Session = Depends(get_db_session)):
    """
    根据关键词和状态搜索 Prompt
    """
    query = _db.query(llm_prompt)

    if keyword:
        query = query.filter(
            or_(llm_prompt.PromptName.like(f"%{keyword}%"),
                llm_prompt.PromptIntro.like(f"%{keyword}%"))
        )
    if status is not None:
        query = query.filter(llm_prompt.Status == status)

    prompts = query.order_by(llm_prompt.Sort.desc(), llm_prompt.AddDate.desc()).all()

    if prompts:
        return base_api.ReturnData(msg="查询成功", data=[
            {
                "id": prompt.Id,
                "prompt_name": prompt.PromptName,
                "prompt_icon": prompt.PromptIcon,
                "prompt_intro": prompt.PromptIntro,
                "status": prompt.Status,
                "sort": prompt.Sort,
                "add_date": prompt.AddDate
            } for prompt in prompts
        ])
    else:
        return base_api.ReturnError(msg="没有找到匹配的数据")


# 列表接口
@router.get("/list")
async def get_prompts(page: int = Query(1, description="页码"),
                     page_size: int = Query(10, description="每页数量"),
                     _db: Session = Depends(get_db_session)):
    """
    分页获取 Prompt 列表
    """
    total = _db.query(llm_prompt).count()
    prompts = _db.query(llm_prompt).order_by(llm_prompt.Sort.desc(),
                                            llm_prompt.AddDate.desc()).offset(
        (page - 1) * page_size).limit(page_size).all()

    return base_api.ReturnData(msg="查询成功", data={
        "total": total,
        "prompts": [
            {
                "id": prompt.Id,
                "prompt_name": prompt.PromptName,
                "prompt_icon": prompt.PromptIcon,
                "prompt_intro": prompt.PromptIntro,
                "status": prompt.Status,
                "sort": prompt.Sort,
                "call_count": 0,  # 调用量暂时显示0
                "add_date": prompt.AddDate
            } for prompt in prompts
        ]
    })


# 编辑接口
@router.post("/edit")
async def edit_prompt(id: int = Form(...),
                      prompt_name: str = Form(...),
                      prompt_icon: str = Form(...),
                      prompt_intro: str = Form(...),
                      prompt_content: str = Form(...),
                      _db: Session = Depends(get_db_session)):
    """
    编辑 Prompt
    """
    prompt = _db.query(llm_prompt).filter(llm_prompt.Id == id).first()
    if not prompt:
        return base_api.ReturnError(msg="Prompt 不存在")

    prompt.PromptName = prompt_name
    prompt.PromptIcon = prompt_icon
    prompt.PromptIntro = prompt_intro
    prompt.PromptContent = prompt_content
    _db.commit()
    return base_api.ReturnData(msg="修改成功")


# 删除接口（伪删除）
@router.delete("/delete")
async def delete_prompt(id: int, _db: Session = Depends(get_db_session)):
    """
    删除 Prompt (伪删除)
    """
    prompt = _db.query(llm_prompt).filter(llm_prompt.Id == id).first()
    if not prompt:
        return base_api.ReturnError(msg="Prompt 不存在")

    prompt.Status = -1  # 将状态改为 -1 表示已删除
    _db.commit()
    return base_api.ReturnData(msg="删除成功")


# 修改排序值接口
@router.post("/update_sort")
async def update_sort(id: int = Form(...),
                      sort: int = Form(...),
                      _db: Session = Depends(get_db_session)):
    """
    修改 Prompt 排序值
    """
    prompt = _db.query(llm_prompt).filter(llm_prompt.Id == id).first()
    if not prompt:
        return base_api.ReturnError(msg="Prompt 不存在")

    prompt.Sort = sort
    _db.commit()
    return base_api.ReturnData(msg="修改成功")

