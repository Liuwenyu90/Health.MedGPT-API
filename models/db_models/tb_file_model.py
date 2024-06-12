from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Text, String, Integer, DateTime, DOUBLE, DECIMAL, Float

Base = declarative_base() 

class tb_file_model(Base):
    '''文件信息表'''
    __tablename__ = 'tb_file'

    Id = Column(Integer, primary_key=True)
    '''ID'''
    AccountType = Column(String(255), nullable=True)
    '''账号类型（sys_account、user_account）'''
    AccountId = Column(Integer, nullable=False)
    '''账号ID'''
    FileId = Column(String(255), nullable=False)
    '''文件ID'''
    FileType = Column(String(255), nullable=False)
    '''文件类型(txt/img/audio/video)'''
    FileName = Column(String(255), nullable=False)
    '''文件名称'''
    FileSize = Column(Integer, nullable=False)
    '''文件大小（字节）'''
    FilePath = Column(String(255), nullable=True)
    '''文件存储路径'''
    FileUrl = Column(String(1000), nullable=False)
    '''文件访问地址（不含主机名）'''
    AddDate = Column(DateTime, nullable=False)
    '''添加日期'''
    IsTemp = Column(String(255), nullable=True)
    '''是否临时文件（1：是，0：否）-临时文件72小时后天后自动删除'''

    def to_dict(_self):
        return {
            'Id': _self.Id,
            'AccountType': _self.AccountType,
            'AccountId': _self.AccountId,
            'FileId': _self.FileId,
            'FileType': _self.FileType,
            'FileName': _self.FileName,
            'FileSize': _self.FileSize,
            'FilePath': _self.FilePath,
            'FileUrl': _self.FileUrl,
            'AddDate': _self.AddDate.strftime('%Y-%m-%d %H:%M:%S') if _self.AddDate is not None else None,
            'IsTemp': _self.IsTemp,
        }
