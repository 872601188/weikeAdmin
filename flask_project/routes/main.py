"""
主路由 - 首页、仪表盘
"""
from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from models import db, Project, Workload, User, ProjectCollection
from sqlalchemy import func, and_, or_
from datetime import datetime, timedelta, date
import calendar

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
@login_required
def index():
    """仪表盘首页"""
    now = datetime.now()
    current_year = now.year
    current_month = now.month
    
    # ===== 基础统计数据 =====
    
    # 总项目数
    total_projects = Project.query.filter_by(del_flag=0).count()
    
    # 进行中项目数
    active_projects = Project.query.filter(
        Project.status.in_(['setting', 'saleAudit', 'perform', 'review']),
        Project.del_flag == 0
    ).count()
    
    # 本月新增项目
    month_start = date(current_year, current_month, 1)
    month_end = date(current_year, current_month, calendar.monthrange(current_year, current_month)[1])
    new_projects_month = Project.query.filter(
        Project.create_time >= month_start,
        Project.del_flag == 0
    ).count()
    
    # 本月收款金额
    month_collections = db.session.query(
        func.sum(ProjectCollection.collection_amount).label('total')
    ).filter(
        ProjectCollection.del_flag == 0,
        func.strftime('%Y-%m', ProjectCollection.collection_time) == now.strftime('%Y-%m')
    ).scalar() or 0
    
    # ===== 同比/环比数据 =====
    
    # 计算上月和去年同期数据
    prev_month = current_month - 1 if current_month > 1 else 12
    prev_month_year = current_year if current_month > 1 else current_year - 1
    
    # 上月新增项目
    prev_month_start = date(prev_month_year, prev_month, 1)
    prev_month_end = date(prev_month_year, prev_month, calendar.monthrange(prev_month_year, prev_month)[1])
    new_projects_prev_month = Project.query.filter(
        Project.create_time >= prev_month_start,
        Project.create_time <= prev_month_end,
        Project.del_flag == 0
    ).count()
    
    # 环比增长率
    project_mom = ((new_projects_month - new_projects_prev_month) / (new_projects_prev_month or 1)) * 100
    
    # 去年同期新增项目
    last_year_same_month_start = date(current_year - 1, current_month, 1)
    last_year_same_month_end = date(current_year - 1, current_month, calendar.monthrange(current_year - 1, current_month)[1])
    new_projects_last_year = Project.query.filter(
        Project.create_time >= last_year_same_month_start,
        Project.create_time <= last_year_same_month_end,
        Project.del_flag == 0
    ).count()
    
    # 同比增长率
    project_yoy = ((new_projects_month - new_projects_last_year) / (new_projects_last_year or 1)) * 100
    
    # ===== 图表数据 =====
    
    # 最近6个月项目趋势
    months = []
    project_trend = []
    collection_trend = []
    
    for i in range(5, -1, -1):
        d = now - timedelta(days=i*30)
        month_key = d.strftime('%Y-%m')
        months.append(d.strftime('%m月'))
        
        # 当月项目数
        count = Project.query.filter(
            func.strftime('%Y-%m', Project.create_time) == month_key,
            Project.del_flag == 0
        ).count()
        project_trend.append(count)
        
        # 当月收款
        collection = db.session.query(
            func.sum(ProjectCollection.collection_amount)
        ).filter(
            func.strftime('%Y-%m', ProjectCollection.collection_time) == month_key,
            ProjectCollection.del_flag == 0
        ).scalar() or 0
        collection_trend.append(float(collection))
    
    # 项目类型分布
    category_stats = db.session.query(
        Project.category,
        func.count(Project.id).label('count')
    ).filter_by(del_flag=0).group_by(Project.category).all()
    
    # 项目状态分布
    status_stats = db.session.query(
        Project.status,
        func.count(Project.id).label('count')
    ).filter_by(del_flag=0).group_by(Project.status).all()
    
    # ===== 最近活动 =====
    
    # 最近创建的项目
    recent_projects = Project.query.filter_by(del_flag=0).order_by(
        Project.create_time.desc()
    ).limit(5).all()
    
    # 最近的收款记录
    recent_collections = db.session.query(
        ProjectCollection,
        Project.name.label('project_name')
    ).join(Project, Project.id == ProjectCollection.project_id\
        ).filter(ProjectCollection.del_flag == 0\
        ).order_by(ProjectCollection.create_time.desc()\
        ).limit(5).all()
    
    # ===== 工作量统计 =====
    
    # 本周工作量
    week_start = now - timedelta(days=now.weekday())
    week_workload = db.session.query(
        func.sum(Workload.work_hours)
    ).filter(
        Workload.work_date >= week_start.date(),
        Workload.del_flag == 0
    ).scalar() or 0
    
    # 本月工作量
    month_workload = db.session.query(
        func.sum(Workload.work_hours)
    ).filter(
        Workload.work_date >= month_start,
        Workload.work_date <= month_end,
        Workload.del_flag == 0
    ).scalar() or 0
    
    # 员工工作量排行
    user_workload_rank = db.session.query(
        User.realname,
        func.sum(Workload.work_hours).label('total_hours')
    ).join(Workload, User.id == Workload.create_by\
        ).filter(
            Workload.work_date >= month_start,
            Workload.work_date <= month_end,
            Workload.del_flag == 0
        ).group_by(User.id, User.realname\
        ).order_by(func.sum(Workload.work_hours).desc()\
        ).limit(10).all()
    
    return render_template('dashboard/index.html',
                         # 基础统计
                         total_projects=total_projects,
                         active_projects=active_projects,
                         new_projects_month=new_projects_month,
                         month_collections=month_collections,
                         # 增长率
                         project_mom=project_mom,
                         project_yoy=project_yoy,
                         # 趋势数据
                         months=months,
                         project_trend=project_trend,
                         collection_trend=collection_trend,
                         # 分布统计
                         category_stats=category_stats,
                         status_stats=status_stats,
                         # 最近活动
                         recent_projects=recent_projects,
                         recent_collections=recent_collections,
                         # 工作量统计
                         week_workload=week_workload,
                         month_workload=month_workload,
                         user_workload_rank=user_workload_rank,
                         now=now)


@main_bp.route('/dashboard/stats')
@login_required
def dashboard_stats():
    """仪表盘数据API"""
    # 可以返回JSON数据用于AJAX更新
    return jsonify({})
