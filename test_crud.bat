@echo off
chcp 65001 >nul
echo ==========================================
echo 启动 User CRUD YOLO 测试
echo ==========================================
cd flask_project

if exist venv\Scripts\python.exe (
    echo 使用虚拟环境...
    venv\Scripts\python.exe test_user_crud.py
) else (
    echo 使用系统Python...
    python test_user_crud.py
)

pause
