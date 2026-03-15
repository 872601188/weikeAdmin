#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
创建示例工作量数据
用于测试报表功能
"""
from datetime import datetime, timedelta
from decimal import Decimal
from app import create_app
from models import db, Workload, Project, User
import random

def create_sample_workload():
    """创建示例工作量数据"""
    print("=" * 60)
    print("创建示例工作量数据")
    print("=" * 60)
    
    app = create_app('development')
    
    with app.app_context():
        # 获取所有用户和项目
        users = User.query.filter(User.status == 1).all()
        projects = Project.query.all()
        
        if not users:
            print("❌ 没有用户数据")
            return
        
        if not projects:
            print("❌ 没有项目数据")
            return
        
        print(f"[OK] 找到 {len(users)} 个用户")
        print(f"[OK] 找到 {len(projects)} 个项目")
        
        # 检查是否已有工作量数据
        existing_count = Workload.query.count()
        if existing_count > 0:
            print(f"[!] 已有 {existing_count} 条工作量记录")
        
        # 创建2026年3月的工作量数据
        count = 0
        base_date = datetime(2026, 3, 10)  # 从3月10日开始
        
        # 为每个用户创建一些工作量记录
        for i, user in enumerate(users[:20]):  # 只为前20个用户创建
            # 每个用户创建5-10条记录
            num_records = random.randint(5, 10)
            
            for j in range(num_records):
                # 随机选择项目
                project = random.choice(projects)
                
                # 随机日期（3月10日-3月20日）
                work_date = base_date + timedelta(days=random.randint(0, 10))
                
                # 随机工时 2-8小时
                work_hours = Decimal(str(random.randint(2, 8)))
                
                # 工作内容
                descriptions = [
                    '项目需求分析',
                    '系统设计文档编写',
                    '代码开发',
                    '功能测试',
                    '客户沟通',
                    '项目汇报',
                    '技术方案编写',
                    '培训准备',
                    'bug修复',
                    '文档整理'
                ]
                description = random.choice(descriptions)
                
                workload = Workload(
                    project_id=project.id,
                    work_date=work_date.date(),
                    work_hours=work_hours,
                    description=description,
                    work_content=description,
                    create_by=user.id,
                    create_time=datetime.now()
                )
                db.session.add(workload)
                count += 1
        
        db.session.commit()
        
        print()
        print("=" * 60)
        print(f"[OK] 成功创建 {count} 条工作量记录")
        print(f"[INFO] 当前总工作量记录: {Workload.query.count()}")
        print("=" * 60)
        print()
        print("现在可以刷新报表页面查看数据了！")
        print("URL: http://localhost:5000/reports/weekly")

if __name__ == '__main__':
    create_sample_workload()
