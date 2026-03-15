#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
重新创建工作量数据，使用正确的项目ID
"""
from datetime import datetime, timedelta
from decimal import Decimal
from app import create_app
from models import db, Workload, Project, User
import random

def create_workload_with_correct_projects():
    """创建与项目关联的工作量数据"""
    print("=" * 60)
    print("重新创建工作量数据")
    print("=" * 60)
    
    app = create_app('development')
    
    with app.app_context():
        # 清空现有工作量数据
        print("\n清空现有工作量数据...")
        Workload.query.delete()
        db.session.commit()
        
        # 获取所有项目和用户
        projects = Project.query.all()
        users = User.query.filter_by(status=1).all()
        
        print(f"\n项目数量: {len(projects)}")
        print(f"用户数量: {len(users)}")
        
        if not projects:
            print("❌ 没有项目数据")
            return
        
        if not users:
            print("❌ 没有用户数据")
            return
        
        # 创建工作量数据
        count = 0
        base_date = datetime(2026, 3, 10)
        
        # 只为前50个项目创建工作量（避免数据太多）
        for project in projects[:50]:
            # 每个项目3-8条记录
            num_records = random.randint(3, 8)
            
            for _ in range(num_records):
                # 随机选择用户
                user = random.choice(users)
                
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
                    project_id=project.id,  # 使用正确的项目ID
                    work_date=work_date.date(),
                    work_hours=work_hours,
                    description=description,
                    work_content=description,
                    create_by=user.id,  # 使用用户ID
                    create_time=datetime.now()
                )
                db.session.add(workload)
                count += 1
                
                if count % 50 == 0:
                    db.session.commit()
                    print(f"  已创建 {count} 条工作量记录...")
        
        db.session.commit()
        
        print()
        print("=" * 60)
        print(f"✅ 成功创建 {count} 条工作量记录")
        print(f"当前总工作量记录: {Workload.query.count()}")
        print("=" * 60)
        
        # 验证关联
        print("\n验证关联：")
        workloads = Workload.query.limit(5).all()
        for w in workloads:
            project = Project.query.filter_by(id=w.project_id).first()
            user = User.query.filter_by(id=w.create_by).first()
            print(f"  项目: {project.name[:20] if project else 'Not Found'}...")
            print(f"  用户: {user.realname if user else 'Not Found'}")
            print(f"  工时: {w.work_hours}h")
            print("---")

if __name__ == '__main__':
    create_workload_with_correct_projects()
