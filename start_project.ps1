#!/usr/bin/env pwsh
# 项目一键启动脚本

$ErrorActionPreference = "Stop"

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Flask 项目一键启动脚本" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# 进入项目目录
Set-Location -Path "$PSScriptRoot\flask_project"
Write-Host "📁 工作目录: $(Get-Location)" -ForegroundColor Gray

# 检查 Python
Write-Host ""
Write-Host "[1/4] 检查 Python 环境..." -ForegroundColor Yellow
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    Write-Host "❌ 未找到 Python，请先安装 Python 3.8+" -ForegroundColor Red
    exit 1
}
Write-Host "✅ Python 路径: $($python.Source)" -ForegroundColor Green

# 创建虚拟环境
Write-Host ""
Write-Host "[2/4] 检查虚拟环境..." -ForegroundColor Yellow
if (-not (Test-Path "venv\Scripts\python.exe")) {
    Write-Host "🔄 创建虚拟环境..." -ForegroundColor Blue
    python -m venv venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ 虚拟环境创建失败" -ForegroundColor Red
        exit 1
    }
    Write-Host "✅ 虚拟环境创建成功" -ForegroundColor Green
} else {
    Write-Host "✅ 虚拟环境已存在" -ForegroundColor Green
}

# 激活虚拟环境并安装依赖
Write-Host ""
Write-Host "[3/4] 安装依赖..." -ForegroundColor Yellow
& .\venv\Scripts\python.exe -m pip install -q -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "⚠️ 依赖安装可能有问题，尝试继续..." -ForegroundColor Yellow
} else {
    Write-Host "✅ 依赖安装完成" -ForegroundColor Green
}

# 启动项目
Write-Host ""
Write-Host "[4/4] 启动 Flask 服务..." -ForegroundColor Yellow
Write-Host ""
Write-Host "==========================================" -ForegroundColor Green
Write-Host "🚀 服务启动成功！" -ForegroundColor Green
Write-Host "🌐 访问地址: http://127.0.0.1:5000" -ForegroundColor Green
Write-Host "🔑 默认账号: admin / admin123" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Green
Write-Host ""
Write-Host "按 Ctrl+C 停止服务" -ForegroundColor Gray
Write-Host ""

& .\venv\Scripts\python.exe run.py
