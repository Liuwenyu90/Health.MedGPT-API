from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Text, String, Integer, DateTime, DOUBLE, DECIMAL, Float

Base = declarative_base() 

class llm_talk_message_model(Base):
    '''大模型对话消息表'''
    __tablename__ = 'llm_talk_message'

    Id = Column(Integer, primary_key=True)
    '''ID '''
    TalkId = Column(Integer, nullable=False)
    '''对话ID'''
    Role = Column(String(255), nullable=False)
    '''角色类型（system、user、assistant）'''
    Content = Column(Text, nullable=False)
    '''消息内容'''
    TotalToken = Column(Integer, nullable=True)
    '''消耗的token数'''
    SendMessageId = Column(Integer, nullable=True)
    '''关联发送的消息ID（只有assistant中才有）'''
    Status = Column(Integer, nullable=False)
    '''可用状态（0：删除，1：正常）'''
    AddDate = Column(DateTime, nullable=False)
    '''创建日期'''
    DeleteDate = Column(DateTime, nullable=True)
    '''删除日期'''

    def to_dict(_self):
        return {
            'Id': _self.Id,
            'TalkId': _self.TalkId,
            'Role': _self.Role,
            'Content': _self.Content,
            'TotalToken': _self.TotalToken,
            'SendMessageId': _self.SendMessageId,
            'Status': _self.Status,
            'AddDate': _self.AddDate.strftime('%Y-%m-%d %H:%M:%S') if _self.AddDate is not None else None,
            'DeleteDate': _self.DeleteDate.strftime('%Y-%m-%d %H:%M:%S') if _self.DeleteDate is not None else None,
        }
