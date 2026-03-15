# 项目管理系统

基于 Flask + SQLite + SQLAlchemy + Tailwind CSS 的项目管理系统，用于项目管理、工作量统计和报表分析。

## 功能特性

### 1. 用户管理
- 用户登录认证（支持原MySQL sys_user表MD5密码）
- 用户CRUD操作
- 权限管理

### 2. 项目管理
- 项目列表查看
- 项目详情（含工作量统计）
- 项目状态跟踪

### 3. 工作量管理
- 添加/编辑/删除工作量记录
- 按项目筛选工作量
- 个人工作量统计

### 4. 报表统计
- **周工作量报表**：按周统计员工工作量
- **月工作量报表**：按月统计员工工作量
- **项目工作量统计**：按项目统计工时投入
- **员工业绩报表**：员工业绩排名和趋势分析

### 5. 仪表盘
- 项目数量统计（同比/环比）
- 收款统计
- 工作量趋势图表
- 项目类型/状态分布

## 技术栈

- **后端**: Flask 3.0, Flask-SQLAlchemy, Flask-Login
- **前端**: Tailwind CSS, Font Awesome, Chart.js
- **数据库**: SQLite
- **密码加密**: Werkzeug

## 安装与运行

### 1. 安装依赖

```bash
cd flask_project
pip install -r requirements.txt
```

### 2. 运行应用

```bash
python run.py
```

访问 http://localhost:5000

### 3. 默认账号

- 用户名: `admin`
- 密码: `admin123`

## 数据导入

如需从现有MySQL SQL文件导入数据：

```bash
python import_sql.py
```

支持导入：
- `sys_user.sql` - 用户数据
- `onl_oss_train.sql` - 培训/项目数据

## 项目结构

```
flask_project/
├── app.py              # Flask应用入口
├── config.py           # 配置文件
├── models.py           # 数据库模型
├── run.py              # 启动脚本
├── import_sql.py       # SQL数据导入工具
├── requirements.txt    # 依赖列表
├── routes/             # 路由蓝图
│   ├── auth.py         # 认证路由
│   ├── main.py         # 主仪表盘
│   ├── projects.py     # 项目管理
│   ├── workload.py     # 工作量管理
│   ├── reports.py      # 报表统计
│   └── users.py        # 用户管理
├── templates/          # HTML模板
│   ├── base.html       # 基础布局
│   ├── auth/           # 认证模板
│   ├── dashboard/      # 仪表盘
│   ├── projects/       # 项目模板
│   ├── workload/       # 工作量模板
│   ├── reports/        # 报表模板
│   └── users/          # 用户模板
├── static/             # 静态资源
└── migrations/         # 数据库迁移
```

## 数据库模型

### sys_user - 用户表
- 登录认证
- 用户基本信息
- 成本系数

### oss_project - 项目表
- 项目基本信息
- 项目状态
- 项目经理关联

### oss_workload - 工作量表
- 工时记录
- 项目关联
- 创建人关联

### oss_project_collection_amount - 回款表
- 收款记录
- 项目关联

## 主要路由

| 路由 | 功能 |
|------|------|
| `/` | 仪表盘首页 |
| `/auth/login` | 登录页面 |
| `/projects/` | 项目列表 |
| `/workload/` | 工作量管理 |
| `/reports/weekly` | 周工作量报表 |
| `/reports/monthly` | 月工作量报表 |
| `/reports/project-workload` | 项目工作量统计 |
| `/reports/employee-performance` | 员工业绩报表 |
| `/users/` | 用户管理 |

## 开发说明

### 添加新功能

1. 在 `routes/` 目录创建新的蓝图
2. 在 `templates/` 创建对应模板
3. 在 `app.py` 注册蓝图

### 数据库迁移

```bash
flask db init
flask db migrate
flask db upgrade
```

## License

MIT
