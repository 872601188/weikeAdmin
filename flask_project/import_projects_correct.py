#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
从oss_project表正确导入项目数据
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

def import_projects(sql_content, db_session):
    """从oss_project表导入项目数据"""
    print("从oss_project表导入项目数据...")
    values_list = parse_insert_values(sql_content, 'oss_project')
    
    # 字段索引映射（根据表结构）
    # 0: id, 1: code, 2: name, 3: start_date, 4: end_date, 5: category
    # 6: work_num, 7: cto_user, 8: manager, 9: status, 10: memo
    # 11: create_by, 12: create_time, 13: update_by, 14: update_time
    # 15: pre_code, 16: before_salesman, ...
    
    count = 0
    skip_count = 0
    
    for values in values_list:
        if len(values) < 10:
            continue
        
        try:
            project_id = clean_value(values[0])
            code = clean_value(values[1])
            name = clean_value(values[2])
            start_date = parse_date(values[3])
            end_date = parse_date(values[4])
            category = clean_value(values[5])
            manager = clean_value(values[8])  # 项目经理
            status = clean_value(values[9])
            create_by = clean_value(values[11])
            create_time = parse_datetime(values[12])
            
            # 查找before_salesman字段（可能在索引16或更后）
            salesman = clean_value(values[16]) if len(values) > 16 else None
            
            if not name:
                continue
            
            # 检查是否已存在
            existing = db_session.query(Project).filter_by(id=project_id).first()
            if existing:
                skip_count += 1
                continue
            
            # 状态映射
            status_map = {
                'setting': 'setting',
                'saleAudit': 'saleAudit',
                'completeInformation': 'completeInformation',
                'managerAudit': 'managerAudit',
                'confirm': 'confirm',
                'perform': 'perform',
                'review': 'review',
                'ending': 'ending',
                'archive': 'archive'
            }
            mapped_status = status_map.get(status, 'setting')
            
            # 类型映射
            category_map = {
                'assess': 'assess',
                'consult': 'consult',
                'train': 'train',
                'develop': 'develop',
                'mixture': 'mixture'
            }
            mapped_category = category_map.get(category, 'consult')
            
            project = Project(
                id=project_id,
                code=code or f"PROJ-{count+1:04d}",
                name=name,
                start_date=start_date,
                end_date=end_date,
                category=mapped_category,
                manager=manager,
                salesman=salesman,
                status=mapped_status,
                progress=0,
                del_flag=0,
                create_by=create_by,
                create_time=create_time or datetime.now()
            )
            db_session.add(project)
            count += 1
            
            if count % 50 == 0:
                db_session.commit()
                print(f"  已导入 {count} 个项目...")
        
        except Exception as e:
            print(f"  导入失败: {e}")
            continue
    
    db.session.commit()
    print(f"导入完成: 新增 {count} 个, 跳过 {skip_count} 个")
    return count

def main():
    print("=" * 60)
    print("从oss_project表导入项目数据")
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
        total = import_projects(content, db.session)
        
        print()
        print("=" * 60)
        print(f"当前项目总数: {Project.query.count()}")
        
        # 显示几条示例数据
        print("\n示例数据（前5条）:")
        for p in Project.query.limit(5).all():
            print(f"  {p.code}: {p.name[:30]}")
            print(f"    经理: {p.manager}, 销售: {p.salesman}")
        print("=" * 60)

if __name__ == '__main__':
    main()
