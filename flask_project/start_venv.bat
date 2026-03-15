@echo off
chcp 65001 >nul
echo ==========================================
echo 项目管理系统启动脚本（虚拟环境版）
echo ==========================================
echo.

cd /d "%~dp0"

echo [1/4] 检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请安装Python 3.8+
    pause
    exit /b 1
)

if not exist "venv" (
    echo [2/4] 创建虚拟环境...
    python -m venv venv
    if errorlevel 1 (
        echo [错误] 虚拟环境创建失败
        pause
        exit /b 1
    )
) else (
    echo [2/4] 虚拟环境已存在
)

echo [3/4] 激活虚拟环境并安装依赖...
call venv\Scripts\activate.bat
pip install -q -r requirements.txt
if errorlevel 1 (
    echo [警告] 依赖安装可能有问题，尝试继续...
)

echo [4/4] 启动Flask服务...
echo.
echo ==========================================
echo 访问地址: http://localhost:5000
echo 默认账号: admin / admin123
echo ==========================================
echo.

python run.py
pause
