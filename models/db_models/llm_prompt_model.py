from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Text, String, Integer, DateTime, DOUBLE, DECIMAL, Float

Base = declarative_base() 

class llm_prompt_model(Base):
    '''大模型提示词'''
    __tablename__ = 'llm_prompt'

    Id = Column(Integer, primary_key=True)
    '''PromptID'''
    ModelName = Column(String(50), nullable=False)
    '''大模型名称'''
    PromptName = Column(String(50), nullable=False)
    '''Prompt名称'''
    PromptIcon = Column(String(500), nullable=False)
    '''Prompt图标'''
    PromptIntro = Column(String(255), nullable=False)
    '''Prompt简介'''
    PromptContent = Column(String(255), nullable=False)
    '''Prompt内容'''
    Sort = Column(Integer, nullable=True)
    '''排序值（优先级从大到小）'''
    Status = Column(Integer, nullable=False)
    '''状态（0：停用，1：正常）'''
    AddDate = Column(DateTime, nullable=False)
    '''添加日期'''

    def to_dict(_self):
        return {
            'Id': _self.Id,
            'ModelName': _self.ModelName,
            'PromptName': _self.PromptName,
            'PromptIcon': _self.PromptIcon,
            'PromptIntro': _self.PromptIntro,
            'PromptContent': _self.PromptContent,
            'Sort': _self.Sort,
            'Status': _self.Status,
            'AddDate': _self.AddDate.strftime('%Y-%m-%d %H:%M:%S') if _self.AddDate is not None else None,
        }
