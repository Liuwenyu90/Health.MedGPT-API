'''
自动从现有的MySQL数据库中提取表结构，并根据这些表结构生成对应的SQLAlchemy模型类文件。
'''

import os
import mysql.connector
from configs.config import DATABASE as _DATABASE

# 创建数据库连接
cnx = mysql.connector.connect(
    **{
        'host': _DATABASE.host,
        'port': _DATABASE.port,
        'user': _DATABASE.user,
        'password': _DATABASE.password,
        'database': _DATABASE.database
    })


def Init():
    # 创建model所在文件夹
    os.makedirs(f"models/db_models", exist_ok=True)

    init_writer = []

    # 创建一个游标对象
    cursor = cnx.cursor()

    # 执行SQL查询以获取所有表名
    query = (
        "SELECT TABLE_NAME, TABLE_COMMENT FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_SCHEMA = %s"
    )

    cursor.execute(query, (_DATABASE.database, ))
    tables = cursor.fetchall()

    for table in tables:
        init_writer.append(f"from .{table[0]}_model import *")

        print(
            f"\n************Table: {table[0]} ，Table Comment: {table[1]}****************"
        )

        column_query = """
        SELECT  COLUMN_NAME, DATA_TYPE, CHARACTER_MAXIMUM_LENGTH AS Length, COLUMN_KEY, IS_NULLABLE, COLUMN_COMMENT AS `Comment`
        FROM 
            INFORMATION_SCHEMA.COLUMNS
        WHERE 
            TABLE_SCHEMA = %s AND 
            TABLE_NAME = %s
        ORDER BY ORDINAL_POSITION
        """

        dict_items = []
        table_writer = []
        table_writer.append(
            "from sqlalchemy.ext.declarative import declarative_base")
        table_writer.append(
            "from sqlalchemy import Column, Text, String, Integer, DateTime, DOUBLE, DECIMAL, Float\n"
        )
        table_writer.append("Base = declarative_base() \n")

        table_writer.append(f"class {table[0]}_model(Base):")

        if table[1] is not None and len(table[1]) > 0:
            table_writer.append(f"    '''{table[1]}'''")
        table_writer.append(f"    __tablename__ = '{table[0]}'\n")

        cursor.execute(column_query, (_DATABASE.database, table[0]))
        query_columns = cursor.fetchall()
        for col in query_columns:
            (COLUMN_NAME, DATA_TYPE, Length, COLUMN_KEY, IS_NULLABLE,
             Comment) = col
            
            print(
                f"COLUMN: {COLUMN_NAME}, Type: {DATA_TYPE}, Length: {Length or 'N/A'}, Key: {COLUMN_KEY or 'N/A'}, Nullable: {IS_NULLABLE == 'YES'}, Comment: {Comment or 'N/A'}"
            )

            type = ""
            if DATA_TYPE == "bigint" or DATA_TYPE == "int":
                type = "Integer"
            elif DATA_TYPE == "varchar" or DATA_TYPE == "char":
                type = f"String({Length})"
            elif DATA_TYPE == "decimal":
                type = f"DECIMAL"
            elif DATA_TYPE == "float":
                type = f"Float"
            elif DATA_TYPE == "double":
                type = f"DOUBLE"
            elif DATA_TYPE == "text" or DATA_TYPE == "mediumtext" or DATA_TYPE == "longtext":
                type = f"Text"
            elif DATA_TYPE == "datetime":
                type = f"DateTime"

            if COLUMN_KEY == "PRI":
                table_writer.append(
                    f"    {COLUMN_NAME} = Column({type}, primary_key=True)")
            else:
                table_writer.append(
                    f"    {COLUMN_NAME} = Column({type}, nullable={IS_NULLABLE== 'YES'})"
                )

            if Comment is not None:
                table_writer.append(f"    '''{Comment}'''")

            if type == "DateTime":
                dict_items.append(
                    f"'{COLUMN_NAME}': _self.{COLUMN_NAME}.strftime('%Y-%m-%d %H:%M:%S') if _self.{COLUMN_NAME} is not None else None,"
                )
            else:
                dict_items.append(
                    f"'{COLUMN_NAME}': _self.{COLUMN_NAME},")

        table_writer.append(f"\n    def to_dict(_self):")
        table_writer.append("        return {")
        for dict_item in dict_items:
            table_writer.append(f"            {dict_item}")
        table_writer.append("        }")

        with open(f'models/db_models/{table[0]}_model.py',
                  'w',
                  encoding='utf-8') as file:
            for content in table_writer:
                file.write(content + "\n")
    cursor.close()
    cnx.close()

    with open(f'models/db_models/__init__.py', 'w', encoding='utf-8') as file:
        for content in init_writer:
            file.write(content + "\n")


if __name__ == '__main__':
    Init()
