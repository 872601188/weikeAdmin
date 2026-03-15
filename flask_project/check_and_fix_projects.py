#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
检查并修复项目数据
"""
import re
import uuid
from datetime import datetime
from app import create_app
from models import db, Project

def generate_uuid():
    return str(uuid.uuid4()).replace('-', '')

def clean_value(value):
    if value is None or value == 'NULL' or value == 'null':
        return None
    value = value.strip()
    if (value.startswith("'") and value.endswith("'")) or (value.startswith('"') and value.endswith('"')):
        value = value[1:-1]
        value = value.replace("''", "'").replace('""', '"')
    return value if value else None

def parse_datetime(value):
    if not value:
        return None
    value = clean_value(value)
    if not value:
        return None
    try:
        return datetime.strptime(value, '%Y-%m-%d %H:%M:%S')
    except:
        try:
            return datetime.strptime(value, '%Y-%m-%d')
        except:
            return None

def parse_insert_values(sql_content, table_name):
    """解析INSERT语句中的值"""
    pattern = rf"INSERT INTO\s+`?{table_name}`?\s+VALUES\s+(.+?);"
    matches = re.findall(pattern, sql_content, re.IGNORECASE | re.DOTALL)
    
    all_values = []
    for match in matches:
        value_pattern = r'\((.*?)\)(?:,|$)'
        value_groups = re.findall(value_pattern, match, re.DOTALL)
        
        for group in value_groups:
            values = []
            current = ''
            in_quote = False
            quote_char = None
            i = 0
            
            while i < len(group):
                char = group[i]
                if not in_quote and char in "'\":
                    in_quote = True
                    quote_char = char
                    i += 1
                elif in_quote and char == quote_char:
                    if i + 1 < len(group) and group[i + 1] == quote_char:
                        current += char
                        i += 2
                    else:
                        in_quote = False
                        quote_char = None
                        i += 1
                elif not in_quote and char == ',':
                    values.append(current.strip())
                    current = ''
                    i += 1
                else:
                    current += char
                    i += 1
            
            if current.strip():
                values.append(current.strip())
            
            all_values.append(values)
    
    return all_values

def main():
    print("=" * 60)
    print("检查项目数据导入")
    print("=" * 60)
    
    app = create_app('development')
    
    with app.app_context():
        # 检查当前项目数据
        print("\n当前项目数据（前5条）:")
        projects = Project.query.limit(5).all()
        for p in projects:
            print(f"  - {p.code}: {p.name}")
        
        # 读取SQL文件
        sql_file = '..\\sql\\onl_oss_train.sql'
        try:
            with open(sql_file, 'r', encoding='utf-8') as f:
                content = f.read()
        except FileNotFoundError:
            sql_file = '..\\..\\sql\\onl_oss_train.sql'
            with open(sql_file, 'r', encoding='utf-8') as f:
                content = f.read()
        
        print(f"\n读取SQL文件: {sql_file}")
        
        # 解析几条数据查看字段
        values_list = parse_insert_values(content, 'oss_apply_resources')
        print(f"\n解析到 {len(values_list)} 条记录")
        
        print("\n前3条记录的字段值:")
        for i, values in enumerate(values_list[:3]):
            print(f"\n记录 {i+1}:")
            print(f"  [0] id: {clean_value(values[0])}")
            print(f"  [1] project_type: {clean_value(values[1])}")
            print(f"  [2] pre_sale_type: {clean_value(values[2])}")
            print(f"  [3] pre_code: {clean_value(values[3])}")
            print(f"  [4] pre_project: {clean_value(values[4])}")
            print(f"  [5] pre_sale_expert: {clean_value(values[5])}")
            print(f"  [7] work_desc: {clean_value(values[7])[:50] if clean_value(values[7]) else None}")
            print(f"  [10] create_time: {clean_value(values[10])}")

if __name__ == '__main__':
    main()
