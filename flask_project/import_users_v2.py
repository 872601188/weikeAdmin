#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""修复用户数据导入 - V2"""
import re
import uuid
from datetime import datetime
from decimal import Decimal
from app import create_app
from models import db, User
from sqlalchemy.orm import sessionmaker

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

def main():
    print("=" * 60)
    print("修复用户数据导入 V2")
    print("=" * 60)
    
    app = create_app('development')
    
    with app.app_context():
        # 读取SQL文件
        sql_file = '..\\sql\\sys_user.sql'
        try:
            with open(sql_file, 'r', encoding='utf-8') as f:
                content = f.read()
        except FileNotFoundError:
            sql_file = '..\\..\\sql\\sys_user.sql'
            with open(sql_file, 'r', encoding='utf-8') as f:
                content = f.read()
        
        print(f"读取SQL文件: {sql_file}")
        
        # 解析INSERT语句
        pattern = r"INSERT INTO\s+`?sys_user`?\s+VALUES\s+(.+?);"
        matches = re.findall(pattern, content, re.IGNORECASE | re.DOTALL)
        
        # 收集所有用户数据
        users_data = []
        
        for match in matches:
            value_pattern = r'\((.*?)\)(?:,|$)'
            groups = re.findall(value_pattern, match, re.DOTALL)
            
            for group in groups:
                # 解析值组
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
                
                if len(values) < 5:
                    continue
                
                user_id = clean_value(values[0]) or generate_uuid()
                username = clean_value(values[1])
                realname = clean_value(values[2])
                password = clean_value(values[3])
                salt = clean_value(values[4])
                email = clean_value(values[8]) if len(values) > 8 else None
                phone = clean_value(values[9]) if len(values) > 9 else None
                org_code = clean_value(values[10]) if len(values) > 10 else None
                status = parse_int(values[11]) if len(values) > 11 else 1
                work_no = clean_value(values[19]) if len(values) > 19 else None
                post = clean_value(values[20]) if len(values) > 20 else None
                cost = parse_decimal(values[38]) if len(values) > 38 else Decimal('1.00')
                
                if not username:
                    continue
                
                users_data.append({
                    'id': user_id,
                    'username': username,
                    'realname': realname or username,
                    'password_hash': password,
                    'salt': salt,
                    'email': email,
                    'phone': phone,
                    'org_code': org_code,
                    'status': 1 if status == 1 else 0,
                    'work_no': work_no,
                    'post': post,
                    'cost': cost or Decimal('1.00'),
                    'create_time': datetime.now()
                })
        
        print(f"解析到 {len(users_data)} 个用户")
        
        # 获取已存在的用户名和工号
        existing_usernames = set(u.username for u in User.query.all())
        existing_worknos = set(u.work_no for u in User.query.filter(User.work_no.isnot(None)).all())
        
        print(f"已存在用户: {len(existing_usernames)} 个")
        
        # 导入用户
        count = 0
        skip_count = 0
        error_count = 0
        
        for data in users_data:
            try:
                # 检查用户名是否已存在
                if data['username'] in existing_usernames:
                    skip_count += 1
                    continue
                
                # 检查工号是否已存在
                if data['work_no'] and data['work_no'] in existing_worknos:
                    data['work_no'] = None  # 清空重复工号
                
                # 创建用户
                user = User(**data)
                db.session.add(user)
                db.session.flush()  #  flush 但不提交
                
                # 记录已添加的
                existing_usernames.add(data['username'])
                if data['work_no']:
                    existing_worknos.add(data['work_no'])
                
                count += 1
                
                if count % 50 == 0:
                    db.session.commit()
                    print(f"  已导入 {count} 个用户...")
            
            except Exception as e:
                error_count += 1
                db.session.rollback()
                if error_count <= 3:
                    print(f"  导入失败 {data['username']}: {e}")
                continue
        
        db.session.commit()
        
        print()
        print("=" * 60)
        print("导入结果:")
        print(f"  ✅ 成功导入: {count} 个用户")
        print(f"  ⏭️  已存在跳过: {skip_count} 个")
        print(f"  ❌ 导入失败: {error_count} 个")
        print(f"  📊 当前总用户数: {User.query.count()}")
        print("=" * 60)

if __name__ == '__main__':
    main()
