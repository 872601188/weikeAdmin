@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ==========================================
echo User CRUD YOLO 测试
echo ==========================================
echo.

if exist "venv\Scripts\python.exe" (
    set PYTHON=venv\Scripts\python.exe
    echo 使用虚拟环境Python
) else (
    set PYTHON=python
    echo 使用系统Python
)

echo.
echo 开始执行测试...
echo.
"%PYTHON%" test_user_crud.py
echo.
echo ==========================================
pause
