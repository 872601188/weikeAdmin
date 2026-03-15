#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
重新导入项目数据（修正字段索引）
"""
import re
import uuid
from datetime import datetime
from decimal import Decimal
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

def parse_date(value):
    if not value:
        return None
    value = clean_value(value)
    if not value:
        return None
    try:
        return datetime.strptime(value, '%Y-%m-%d').date()
    except:
        return None

def parse_int(value):
    if not value:
        return None
    value = clean_value(value)
    if not value:
        return None
    try:
        return int(value)
    except:
        return None

def parse_decimal(value):
    if not value:
        return None
    value = clean_value(value)
    if not value:
        return None
    try:
        return Decimal(value)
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
                if not in_quote and char in "'\"":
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

def import_apply_resources(sql_content, db_session):
    """导入售前资源申请数据作为项目"""
    print("导入售前资源项目数据...")
    values_list = parse_insert_values(sql_content, 'oss_apply_resources')
    
    project_types = {
        '1': 'assess',
        '2': 'consult',
        '3': 'develop',
        '4': 'train',
        '5': 'mixture'
    }
    
    count = 0
    for values in values_list:
        if len(values) < 10:
            continue
        
        try:
            # 正确的字段索引
            project_type = clean_value(values[1])
            pre_project = clean_value(values[4])      # pre_project 字段（索引4）
            pre_sale_expert = clean_value(values[5])  # 售前专家（索引5）
            work_desc = clean_value(values[7])        # work_desc 字段（索引7）
            create_time = parse_datetime(values[10])  # create_time（索引10）
            
            # 优先使用预立项项目名称
            name = pre_project
            if not name:
                # 如果没有预立项项目名称，尝试使用工作描述的前30个字符
                if work_desc:
                    name = work_desc[:50] if len(work_desc) > 50 else work_desc
                else:
                    continue
            
            # 检查是否已存在
            existing = db_session.query(Project).filter_by(name=name).first()
            if existing:
                continue
            
            count += 1
            code = f"PRE-{datetime.now().strftime('%Y%m%d')}-{count:04d}"
            category = project_types.get(project_type, 'consult')
            
            project = Project(
                id=generate_uuid(),
                code=code,
                name=name,
                category=category,
                status='setting',
                del_flag=0,
                create_time=create_time or datetime.now()
            )
            db_session.add(project)
            
            if count % 50 == 0:
                db_session.commit()
                print(f"  已导入 {count} 个项目...")
        
        except Exception as e:
            print(f"  导入失败: {e}")
            continue
    
    db.session.commit()
    print(f"导入完成，共导入 {count} 个项目")
    return count

def main():
    print("=" * 60)
    print("重新导入项目数据")
    print("=" * 60)
    
    app = create_app('development')
    
    with app.app_context():
        # 清空现有项目数据
        print("\n清空现有项目数据...")
        Project.query.delete()
        db.session.commit()
        print("已清空项目表")
        
        # 读取SQL文件
        sql_file = '..\\sql\\onl_oss_train.sql'
        try:
            with open(sql_file, 'r', encoding='utf-8') as f:
                content = f.read()
        except FileNotFoundError:
            sql_file = '..\\..\\sql\\onl_oss_train.sql'
            with open(sql_file, 'r', encoding='utf-8') as f:
                content = f.read()
        
        print(f"读取SQL文件: {sql_file}")
        
        # 导入项目数据
        total = import_apply_resources(content, db.session)
        
        print()
        print("=" * 60)
        print(f"当前项目总数: {Project.query.count()}")
        print("=" * 60)

if __name__ == '__main__':
    main()
