#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
YOLO 模式 - User CRUD 测试
不依赖Flask服务器，直接测试数据库操作
"""
import os
import sys
from datetime import datetime

# 确保在项目目录
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def test_crud():
    """测试User的CRUD操作"""
    results = []
    
    print("=" * 60)
    print("🚀 YOLO 模式 - User CRUD 测试开始")
    print("=" * 60)
    
    # ========== 1. 环境检查 ==========
    print("\n[1/6] 检查Python环境...")
    print(f"   Python版本: {sys.version}")
    print(f"   工作目录: {os.getcwd()}")
    results.append(("环境检查", True, "OK"))
    
    # ========== 2. 导入依赖 ==========
    print("\n[2/6] 导入依赖...")
    try:
        from app import create_app
        from models import db, User
        from werkzeug.security import generate_password_hash, check_password_hash
        print("   ✅ 所有依赖导入成功")
        results.append(("依赖导入", True, "OK"))
    except Exception as e:
        print(f"   ❌ 导入失败: {e}")
        results.append(("依赖导入", False, str(e)))
        return results
    
    # ========== 3. 创建应用和数据库 ==========
    print("\n[3/6] 初始化Flask应用和数据库...")
    try:
        app = create_app('testing')  # 使用测试配置
        with app.app_context():
            db.create_all()
            print("   ✅ 数据库初始化成功")
            results.append(("数据库初始化", True, "OK"))
    except Exception as e:
        print(f"   ❌ 数据库初始化失败: {e}")
        results.append(("数据库初始化", False, str(e)))
        return results
    
    # ========== 4. CREATE - 创建用户 ==========
    print("\n[4/6] 测试 CREATE (创建用户)...")
    try:
        with app.app_context():
            # 清理旧数据
            User.query.filter(User.username.like('test_%')).delete(synchronize_session=False)
            db.session.commit()
            
            # 创建测试用户
            test_user = User(
                id='test_001',
                username='test_user',
                realname='测试用户',
                email='test@example.com',
                phone='13800138000',
                org_code='A07',
                cost_coefficient=1.0,
                status=1
            )
            test_user.set_password('test123')
            
            db.session.add(test_user)
            db.session.commit()
            
            # 验证创建
            user = User.query.filter_by(username='test_user').first()
            assert user is not None, "用户创建失败"
            assert user.realname == '测试用户', "用户数据不匹配"
            print(f"   ✅ 创建用户成功: {user.username} ({user.realname})")
            results.append(("CREATE", True, f"创建用户: {user.username}"))
    except Exception as e:
        print(f"   ❌ 创建失败: {e}")
        results.append(("CREATE", False, str(e)))
    
    # ========== 5. READ - 读取用户 ==========
    print("\n[5/6] 测试 READ (读取用户)...")
    try:
        with app.app_context():
            # 测试单条查询
            user = User.query.filter_by(username='test_user').first()
            assert user is not None, "用户不存在"
            
            # 测试列表查询
            all_users = User.query.all()
            
            # 测试条件查询
            active_users = User.query.filter_by(status=1).count()
            
            print(f"   ✅ 查询成功:")
            print(f"      - 单条查询: {user.username} | {user.realname}")
            print(f"      - 总用户数: {len(all_users)}")
            print(f"      - 活跃用户: {active_users}")
            results.append(("READ", True, f"查询到 {len(all_users)} 个用户"))
    except Exception as e:
        print(f"   ❌ 读取失败: {e}")
        results.append(("READ", False, str(e)))
    
    # ========== 6. UPDATE - 更新用户 ==========
    print("\n[6/6] 测试 UPDATE (更新用户)...")
    try:
        with app.app_context():
            user = User.query.filter_by(username='test_user').first()
            
            # 更新字段
            old_name = user.realname
            user.realname = '测试用户-已更新'
            user.email = 'updated@example.com'
            user.update_time = datetime.now()
            
            db.session.commit()
            
            # 验证更新
            updated_user = User.query.filter_by(username='test_user').first()
            assert updated_user.realname == '测试用户-已更新', "更新失败"
            assert updated_user.email == 'updated@example.com', "邮箱更新失败"
            
            print(f"   ✅ 更新成功:")
            print(f"      - 原姓名: {old_name}")
            print(f"      - 新姓名: {updated_user.realname}")
            print(f"      - 新邮箱: {updated_user.email}")
            results.append(("UPDATE", True, f"更新为: {updated_user.realname}"))
    except Exception as e:
        print(f"   ❌ 更新失败: {e}")
        results.append(("UPDATE", False, str(e)))
    
    # ========== 7. DELETE - 删除用户 ==========
    print("\n[7/6] 测试 DELETE (删除用户)...")
    try:
        with app.app_context():
            user = User.query.filter_by(username='test_user').first()
            user_id = user.id
            
            db.session.delete(user)
            db.session.commit()
            
            # 验证删除
            deleted = User.query.filter_by(username='test_user').first()
            assert deleted is None, "删除失败"
            
            print(f"   ✅ 删除成功: 用户ID {user_id}")
            results.append(("DELETE", True, f"删除用户ID: {user_id}"))
    except Exception as e:
        print(f"   ❌ 删除失败: {e}")
        results.append(("DELETE", False, str(e)))
    
    # ========== 8. 密码验证测试 ==========
    print("\n[8/6] 测试密码验证...")
    try:
        with app.app_context():
            # 创建带密码的用户
            pwd_user = User(
                id='test_pwd',
                username='test_pwd_user',
                realname='密码测试用户',
                status=1
            )
            pwd_user.set_password('my_secret_password')
            db.session.add(pwd_user)
            db.session.commit()
            
            # 验证正确密码
            user = User.query.filter_by(username='test_pwd_user').first()
            is_valid = user.check_password('my_secret_password')
            is_invalid = user.check_password('wrong_password')
            
            assert is_valid == True, "正确密码验证失败"
            assert is_invalid == False, "错误密码应该验证失败"
            
            print(f"   ✅ 密码验证成功")
            print(f"      - 正确密码验证: {'通过' if is_valid else '失败'}")
            print(f"      - 错误密码验证: {'拒绝' if not is_invalid else '错误'}")
            
            # 清理
            db.session.delete(user)
            db.session.commit()
            
            results.append(("密码验证", True, "密码功能正常"))
    except Exception as e:
        print(f"   ❌ 密码验证失败: {e}")
        results.append(("密码验证", False, str(e)))
    
    # ========== 测试报告 ==========
    print("\n" + "=" * 60)
    print("📊 CRUD 测试报告")
    print("=" * 60)
    
    success_count = sum(1 for _, status, _ in results if status)
    fail_count = len(results) - success_count
    
    for name, status, msg in results:
        icon = "✅" if status else "❌"
        print(f"   {icon} {name:12s} - {msg}")
    
    print("-" * 60)
    print(f"   总计: {len(results)} 项 | ✅ 通过: {success_count} | ❌ 失败: {fail_count}")
    
    if fail_count == 0:
        print("\n🎉 所有测试通过！User CRUD 功能正常！")
    else:
        print(f"\n⚠️ 有 {fail_count} 项测试失败，请检查错误信息")
    
    print("=" * 60)
    
    return results

if __name__ == '__main__':
    try:
        test_crud()
    except KeyboardInterrupt:
        print("\n\n⚠️ 测试被中断")
    except Exception as e:
        print(f"\n❌ 测试发生异常: {e}")
        import traceback
        traceback.print_exc()
