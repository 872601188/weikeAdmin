#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
检查项目数据
"""
import re
from datetime import datetime
from app import create_app
from models import Project

def clean_value(value):
    if value is None or value == 'NULL' or value == 'null':
        return None
    value = value.strip()
    if (value.startswith("'") and value.endswith("'")) or (value.startswith('"') and value.endswith('"')):
        value = value[1:-1]
        value = value.replace("''", "'").replace('""', '"')
    return value if value else None

def main():
    app = create_app('development')
    
    with app.app_context():
        print("=== 当前项目数据（前10条）===")
        projects = Project.query.limit(10).all()
        for p in projects:
            print(f"Code: {p.code}")
            print(f"Name: {p.name}")
            print(f"Category: {p.category}")
            print(f"Status: {p.status}")
            print("---")
        
        # 读取SQL文件查看原始数据
        print("\n=== SQL原始数据（前3条）===")
        with open('..\\sql\\onl_oss_train.sql', 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        count = 0
        for line in lines:
            if 'INSERT INTO `oss_apply_resources`' in line:
                # 提取值部分
                match = re.search(r'VALUES \((.+?)\);', line)
                if match:
                    values_str = match.group(1)
                    # 简单分割（不考虑引号内的逗号）
                    values = []
                    parts = values_str.split(',')
                    
                    # 合并被引号包围的部分
                    current = ''
                    in_quote = False
                    for part in parts:
                        part = part.strip()
                        if not in_quote:
                            if part.startswith("'") and not part.endswith("'"):
                                in_quote = True
                                current = part
                            else:
                                values.append(part)
                        else:
                            current += ',' + part
                            if part.endswith("'"):
                                in_quote = False
                                values.append(current)
                                current = ''
                    
                    if len(values) >= 11:
                        print(f"\n记录 {count+1}:")
                        print(f"  [4] pre_project: {clean_value(values[4])}")
                        print(f"  [5] pre_sale_expert: {clean_value(values[5])}")
                        print(f"  [7] work_desc: {clean_value(values[7])}")
                        print(f"  [10] create_time: {clean_value(values[10])}")
                        
                        count += 1
                        if count >= 3:
                            break

if __name__ == '__main__':
    main()
