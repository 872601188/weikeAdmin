"""
Flask 应用启动脚本
"""
from app import create_app

app = create_app('development')

if __name__ == '__main__':
    print("=" * 50)
    print("项目管理系统启动中...")
    print("访问地址: http://localhost:5000")
    print("默认账号: admin / admin123")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)
