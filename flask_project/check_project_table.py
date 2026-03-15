#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""检查SQL文件中的oss_project表"""

with open('..\\sql\\onl_oss_train.sql', 'r', encoding='utf-8') as f:
    content = f.read()

# 查找oss_project表结构
start = content.find("CREATE TABLE `oss_project`")
end = content.find("CREATE TABLE `oss_project_baseline_change`")
project_section = content[start:end]

print("=== oss_project 表结构 ===")
print(project_section[:1500])
print("\n...")

# 查找是否有INSERT语句
insert_start = content.find("INSERT INTO `oss_project`")
if insert_start > 0:
    print("\n=== oss_project 数据示例（前3条）===")
    lines = content[insert_start:insert_start+3000].split('\n')
    for line in lines[:4]:
        print(line[:200])
else:
    print("\n=== 未找到 oss_project 的 INSERT 数据 ===")
