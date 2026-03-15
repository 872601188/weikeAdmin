@echo off
chcp 65001 >nul
echo ==========================================
echo 项目管理系统启动中...
echo ==========================================
echo.
echo 正在检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请安装Python 3.8+
    pause
    exit /b 1
)

echo 正在安装依赖...
pip install -q -r requirements.txt
if errorlevel 1 (
    echo [警告] 依赖安装可能有问题，尝试继续...
)

echo.
echo ==========================================
echo 启动服务...
echo 访问地址: http://localhost:5000
echo 默认账号: admin / admin123
echo ==========================================
echo.
python run.py
pause
