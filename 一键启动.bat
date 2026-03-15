@echo off
chcp 65001 >nul
title 项目管理系统 - 一键启动
echo ==========================================
echo    项目管理系统 - 一键启动工具
echo ==========================================
echo.

:: 检查Python环境
echo [1/5] 正在检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python！
    echo 请安装Python 3.8或更高版本，并添加到系统PATH
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)
for /f "tokens=*" %%a in ('python --version') do set PYTHON_VERSION=%%a
echo [OK] 找到Python: %PYTHON_VERSION%
echo.

:: 进入项目目录
cd /d "%~dp0\flask_project"
echo [2/5] 项目目录: %CD%
echo.

:: 安装依赖
echo [3/5] 正在检查并安装依赖...
if not exist "requirements.txt" (
    echo [错误] 未找到requirements.txt文件
    pause
    exit /b 1
)

pip install -q -r requirements.txt
if errorlevel 1 (
    echo [警告] 依赖安装可能有问题，尝试继续...
) else (
    echo [OK] 依赖检查完成
)
echo.

:: 检查SQL文件并导入数据
echo [4/5] 正在检查数据文件...
set SQL_DIR=..\sql
if not exist "%SQL_DIR%\sys_user.sql" (
    set SQL_DIR=.\sql
)

if exist "%SQL_DIR%\sys_user.sql" (
    echo 找到SQL文件，准备导入数据...
    python import_sql.py
    if errorlevel 1 (
        echo [警告] 数据导入过程出现错误，尝试继续启动...
    ) else (
        echo [OK] 数据导入完成
    )
) else (
    echo [提示] 未找到SQL文件，跳过数据导入
    echo   如需导入数据，请将SQL文件放在sql目录中
)
echo.

:: 启动应用
echo [5/5] 正在启动Flask应用...
echo.
echo ==========================================
echo    服务启动成功！
echo    访问地址: http://localhost:5000
echo    默认账号: admin / admin123
echo ==========================================
echo.
echo 按Ctrl+C可以停止服务
echo.

python run.py

if errorlevel 1 (
    echo.
    echo [错误] 应用启动失败！
    echo 请检查错误信息 above
    pause
    exit /b 1
)

pause
