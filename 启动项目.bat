@echo off
chcp 65001 >nul
title 项目管理系统自动部署
cd /d "%~dp0"

:: 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请安装Python 3.8+
    start https://www.python.org/downloads/
    pause
    exit /b 1
)

:: 进入项目目录并执行Python自动部署脚本
cd flask_project
python auto_run.py

pause
