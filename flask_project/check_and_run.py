#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
诊断并启动Flask服务
"""
import sys
import subprocess

def check_python():
    """检查Python版本"""
    print("=" * 50)
    print("步骤1: 检查Python环境")
    print("=" * 50)
    version = sys.version_info
    print(f"Python版本: {version.major}.{version.minor}.{version.micro}")
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python版本太低，需要3.8+")
        return False
    print("✅ Python版本符合要求")
    return True

def check_dependencies():
    """检查依赖是否安装"""
    print("\n" + "=" * 50)
    print("步骤2: 检查依赖包")
    print("=" * 50)
    
    required = ['flask', 'flask_sqlalchemy', 'flask_login', 'werkzeug']
    missing = []
    
    for pkg in required:
        try:
            if pkg == 'flask_sqlalchemy':
                __import__('flask_sqlalchemy')
            elif pkg == 'flask_login':
                __import__('flask_login')
            else:
                __import__(pkg)
            print(f"✅ {pkg} 已安装")
        except ImportError:
            print(f"❌ {pkg} 未安装")
            missing.append(pkg)
    
    if missing:
        print(f"\n⚠️ 缺少依赖: {', '.join(missing)}")
        print("正在安装依赖...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("✅ 依赖安装完成")
    else:
        print("✅ 所有依赖已安装")
    
    return True

def check_database():
    """检查数据库"""
    print("\n" + "=" * 50)
    print("步骤3: 检查数据库")
    print("=" * 50)
    
    try:
        from app import create_app
        from models import db
        
        app = create_app('development')
        with app.app_context():
            # 尝试查询
            from models import User
            count = User.query.count()
            print(f"✅ 数据库连接正常，用户数量: {count}")
        return True
    except Exception as e:
        print(f"❌ 数据库错误: {e}")
        print("尝试初始化数据库...")
        try:
            from app import create_app
            from models import db
            app = create_app('development')
            with app.app_context():
                db.create_all()
            print("✅ 数据库初始化完成")
            return True
        except Exception as e2:
            print(f"❌ 数据库初始化失败: {e2}")
            return False

def start_server():
    """启动服务器"""
    print("\n" + "=" * 50)
    print("步骤4: 启动Flask服务")
    print("=" * 50)
    
    try:
        from app import create_app
        app = create_app('development')
        
        print("\n" + "🚀 " * 20)
        print("服务启动成功！")
        print("访问地址: http://127.0.0.1:5000")
        print("默认账号: admin / admin123")
        print("🚀 " * 20 + "\n")
        
        app.run(debug=True, host='0.0.0.0', port=5000)
        
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    print("\n")
    print("🔍 Flask项目诊断工具")
    
    if not check_python():
        sys.exit(1)
    
    if not check_dependencies():
        sys.exit(1)
    
    if not check_database():
        sys.exit(1)
    
    start_server()
