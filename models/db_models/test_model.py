from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Text, String, Integer, DateTime, DOUBLE, DECIMAL, Float

Base = declarative_base() 

class test_model(Base):
    __tablename__ = 'test'

    id = Column(Integer, primary_key=True)
    ''''''
    name = Column(String(255), nullable=True)
    '''name名称'''

    def to_dict(_self):
        return {
            'id': _self.id,
            'name': _self.name,
        }
