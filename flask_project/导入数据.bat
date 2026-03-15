@echo off
chcp 65001 >nul
echo ==========================================
echo SQL数据导入工具
echo ==========================================
echo.
echo 正在检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请安装Python 3.8+
    pause
    exit /b 1
)

echo Python环境正常
echo.
echo 正在导入数据...
cd /d "%~dp0"
python import_sql.py
if errorlevel 1 (
    echo.
    echo [错误] 数据导入失败
    pause
    exit /b 1
)

echo.
echo ==========================================
echo 导入完成！
echo ==========================================
pause
