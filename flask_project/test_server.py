#!/usr/bin/env python
"""测试服务器是否能正常启动"""
import socket
from app import create_app

def check_port(port):
    """检查端口是否被占用"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('127.0.0.1', port))
    sock.close()
    return result == 0  # 0 表示端口被占用

if __name__ == '__main__':
    # 找可用端口
    for port in [5000, 5001, 5002, 8080, 3000]:
        if not check_port(port):
            print(f"✅ 端口 {port} 可用")
            print(f"🚀 正在启动服务...")
            print(f"🌐 访问地址: http://127.0.0.1:{port}")
            print("=" * 50)
            
            app = create_app('development')
            app.run(debug=True, host='0.0.0.0', port=port)
            break
    else:
        print("❌ 所有常用端口都被占用，请手动指定端口")
