from sqlalchemy import Enum


class AccountType(Enum):
    """账户类型"""
    SYS_ACCOUNT = "sys_account"
    """管理员账户"""
    DOC_ACCOUNT = "doc_account"
    """医生账户"""
    USRE_ACCOUNT = "user_account"
    """会员账户"""