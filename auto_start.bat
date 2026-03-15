@echo off
chcp 65001 >nul
title 项目管理系统 - 自动部署启动
echo ==========================================
echo    项目管理系统 - 自动部署启动工具
echo ==========================================
echo.

:: 设置变量
set "PROJECT_DIR=%~dp0flask_project"
set "VENV_DIR=%PROJECT_DIR%\.venv"
set "SQL_DIR=%~dp0sql"

echo 项目路径: %PROJECT_DIR%
echo 虚拟环境: %VENV_DIR%
echo.

:: 检查Python
echo [1/6] 检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python！请安装Python 3.8+
    pause
    exit /b 1
)
python --version
echo.

:: 创建虚拟环境
echo [2/6] 创建虚拟环境...
if not exist "%VENV_DIR%\Scripts\python.exe" (
    echo 正在创建虚拟环境...
    python -m venv "%VENV_DIR%"
    if errorlevel 1 (
        echo [错误] 创建虚拟环境失败
        pause
        exit /b 1
    )
    echo [OK] 虚拟环境创建完成
) else (
    echo [OK] 虚拟环境已存在
)
echo.

:: 激活虚拟环境并安装依赖
echo [3/6] 安装依赖...
call "%VENV_DIR%\Scripts\activate.bat"
cd /d "%PROJECT_DIR%"

python -m pip install --upgrade pip -q
pip install -q flask flask-sqlalchemy flask-login werkzeug python-dotenv

if errorlevel 1 (
    echo [错误] 依赖安装失败
    pause
    exit /b 1
)
echo [OK] 依赖安装完成
echo.

:: 创建数据库表
echo [4/6] 初始化数据库...
python -c "from app import create_app; from models import db; app = create_app(); db.create_all(app=app)"
echo [OK] 数据库初始化完成
echo.

:: 导入数据
echo [5/6] 导入SQL数据...
if exist "%SQL_DIR%\sys_user.sql" (
    echo 找到SQL文件，开始导入...
    python import_sql.py
    echo [OK] 数据导入完成
) else (
    echo [提示] 未找到SQL文件: %SQL_DIR%\sys_user.sql
    echo   跳过数据导入，使用默认账号
)
echo.

:: 启动服务
echo [6/6] 启动Flask服务...
echo.
echo ==========================================
echo    部署完成！
echo    访问地址: http://localhost:5000
echo    默认账号: admin / admin123
echo ==========================================
echo.
echo 正在启动服务...
echo 按Ctrl+C停止服务
echo.

python run.py

echo.
echo 服务已停止
pause
