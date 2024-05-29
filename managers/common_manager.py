import hashlib


class common_manager:
    """公共辅助类"""

    def __init__(self):
        pass

    # 文本转MD5哈希值
    def to_md5(content):
        '''文本转MD5'''
        md5_hasher = hashlib.md5()
        if isinstance(content, str):
            content = content.encode()
        md5_hasher.update(content)

        md5_hexdigest = md5_hasher.hexdigest()

        return md5_hexdigest.lower()
