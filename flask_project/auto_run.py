#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
项目管理系统自动化部署脚本
功能：创建虚拟环境、安装依赖、导入数据、启动服务
"""
import os
import sys
import subprocess
import venv
from pathlib import Path


def print_step(step_num, total, message):
    """打印步骤信息"""
    print(f"\n[{step_num}/{total}] {message}")
    print("-" * 50)


def run_cmd(cmd, cwd=None, check=True):
    """运行命令"""
    print(f">>> {cmd}")
    result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout)
    if result.stderr and "WARNING" not in result.stderr:
        print(result.stderr, file=sys.stderr)
    if check and result.returncode != 0:
        raise RuntimeError(f"命令执行失败: {cmd}")
    return result


def main():
    """主函数"""
    total_steps = 6
    current_step = 0
    
    # 路径设置
    project_dir = Path(__file__).parent.absolute()
    venv_dir = project_dir / ".venv"
    sql_dir = project_dir.parent / "sql"
    
    print("=" * 60)
    print("项目管理系统 - 自动化部署")
    print("=" * 60)
    print(f"项目目录: {project_dir}")
    print(f"虚拟环境: {venv_dir}")
    
    try:
        # 步骤1: 检查Python
        current_step += 1
        print_step(current_step, total_steps, "检查Python环境")
        result = run_cmd("python --version", check=False)
        if result.returncode != 0:
            raise RuntimeError("未找到Python，请安装Python 3.8+")
        
        # 步骤2: 创建虚拟环境
        current_step += 1
        print_step(current_step, total_steps, "创建虚拟环境")
        if not (venv_dir / "Scripts" / "python.exe").exists():
            print("正在创建虚拟环境...")
            venv.create(venv_dir, with_pip=True)
            print("[OK] 虚拟环境创建完成")
        else:
            print("[OK] 虚拟环境已存在")
        
        # 获取虚拟环境的Python路径
        if sys.platform == "win32":
            python_exe = venv_dir / "Scripts" / "python.exe"
            pip_exe = venv_dir / "Scripts" / "pip.exe"
        else:
            python_exe = venv_dir / "bin" / "python"
            pip_exe = venv_dir / "bin" / "pip"
        
        # 步骤3: 安装依赖
        current_step += 1
        print_step(current_step, total_steps, "安装依赖")
        run_cmd(f"{python_exe} -m pip install --upgrade pip", cwd=project_dir)
        run_cmd(f"{pip_exe} install flask flask-sqlalchemy flask-login werkzeug python-dotenv", cwd=project_dir)
        print("[OK] 依赖安装完成")
        
        # 步骤4: 初始化数据库
        current_step += 1
        print_step(current_step, total_steps, "初始化数据库")
        init_script = """
from app import create_app
from models import db
app = create_app()
with app.app_context():
    db.create_all()
    print("[OK] 数据库表创建完成")
"""
        result = subprocess.run(
            [str(python_exe), "-c", init_script],
            cwd=project_dir,
            capture_output=True,
            text=True
        )
        print(result.stdout)
        if result.stderr:
            print(result.stderr)
        
        # 步骤5: 导入数据
        current_step += 1
        print_step(current_step, total_steps, "导入SQL数据")
        if (sql_dir / "sys_user.sql").exists():
            print(f"找到SQL文件: {sql_dir}")
            result = subprocess.run(
                [str(python_exe), "import_sql.py"],
                cwd=project_dir,
                capture_output=True,
                text=True
            )
            print(result.stdout)
            if result.returncode != 0:
                print("[警告] 数据导入出现错误，继续启动...")
            else:
                print("[OK] 数据导入完成")
        else:
            print(f"[提示] 未找到SQL文件: {sql_dir / 'sys_user.sql'}")
            print("  跳过数据导入，使用默认账号: admin / admin123")
        
        # 步骤6: 启动服务
        current_step += 1
        print_step(current_step, total_steps, "启动Flask服务")
        print("\n" + "=" * 60)
        print("部署完成！")
        print("访问地址: http://localhost:5000")
        print("默认账号: admin / admin123")
        print("=" * 60 + "\n")
        print("正在启动服务，按Ctrl+C停止...\n")
        
        # 启动Flask
        subprocess.run([str(python_exe), "run.py"], cwd=project_dir)
        
    except KeyboardInterrupt:
        print("\n\n用户中断操作")
    except Exception as e:
        print(f"\n[错误] {e}")
        input("\n按回车键退出...")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
