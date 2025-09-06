from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Text, String, Integer, DateTime, DOUBLE, DECIMAL, Float

Base = declarative_base() 

class llm_talk_model(Base):
    '''大模型对话表'''
    __tablename__ = 'llm_talk'

    Id = Column(Integer, primary_key=True)
    '''ID '''
    AccountType = Column(String(255), nullable=False)
    '''所属账号类型'''
    AccountId = Column(Integer, nullable=False)
    '''所属账号ID'''
    PromptId = Column(Integer, nullable=False)
    '''提示词助手ID'''
    PromptContent = Column(Text, nullable=False)
    '''提示词内容'''
    LLMModel = Column(String(255), nullable=True)
    '''使用大模型ID'''
    Status = Column(Integer, nullable=False)
    '''可用状态（0：删除，1：正常）'''
    AddDate = Column(DateTime, nullable=False)
    '''创建日期'''
    DeleteDate = Column(DateTime, nullable=True)
    '''删除日期'''

    def to_dict(_self):
        return {
            'Id': _self.Id,
            'AccountType': _self.AccountType,
            'AccountId': _self.AccountId,
            'PromptId': _self.PromptId,
            'PromptContent': _self.PromptContent,
            'LLMModel': _self.LLMModel,
            'Status': _self.Status,
            'AddDate': _self.AddDate.strftime('%Y-%m-%d %H:%M:%S') if _self.AddDate is not None else None,
            'DeleteDate': _self.DeleteDate.strftime('%Y-%m-%d %H:%M:%S') if _self.DeleteDate is not None else None,
        }
