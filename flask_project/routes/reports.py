"""
报表路由 - 工作量统计、分析报表
"""
from flask import Blueprint, render_template, request, jsonify, Response
from flask_login import login_required, current_user
from models import db, Workload, Project, User
from sqlalchemy import func, and_, or_
from datetime import datetime, timedelta, date
import calendar

reports_bp = Blueprint('reports', __name__)


@reports_bp.route('/')
@login_required
def index():
    """报表中心首页"""
    return render_template('reports/index.html')


@reports_bp.route('/weekly')
@login_required
def weekly():
    """周工作量报表"""
    # 获取查询参数
    year = request.args.get('year', datetime.now().year, type=int)
    week = request.args.get('week', datetime.now().isocalendar()[1], type=int)
    user_id = request.args.get('user_id', '').strip()
    
    # 计算周的开始和结束日期
    # ISO周：周一是第一天
    week_start = datetime.strptime(f'{year}-W{week:02d}-1', '%G-W%V-%u').date()
    week_end = week_start + timedelta(days=6)
    
    # 查询条件
    conditions = [
        Workload.work_date >= week_start,
        Workload.work_date <= week_end,
        Workload.del_flag == 0
    ]
    
    if user_id:
        conditions.append(Workload.create_by == user_id)
    
    # 查询每日工作量明细
    daily_data = db.session.query(
        User.realname.label('user_name'),
        Workload.work_date,
        func.sum(Workload.work_hours).label('total_hours'),
        func.group_concat(Workload.description).label('descriptions')
    ).join(User, User.id == Workload.create_by\
        ).filter(and_(*conditions)\
        ).group_by(Workload.create_by, Workload.work_date\
        ).order_by(User.realname, Workload.work_date).all()
    
    # 按人员汇总
    user_summary = db.session.query(
        User.id.label('user_id'),
        User.realname.label('user_name'),
        func.sum(Workload.work_hours).label('total_hours'),
        func.count(Workload.id).label('record_count')
    ).join(Workload, User.id == Workload.create_by\
        ).filter(and_(*conditions)\
        ).group_by(User.id, User.realname\
        ).order_by(func.sum(Workload.work_hours).desc()).all()
    
    # 按项目汇总
    project_summary = db.session.query(
        Project.name.label('project_name'),
        func.sum(Workload.work_hours).label('total_hours'),
        func.count(Workload.id).label('record_count')
    ).join(Workload, Project.id == Workload.project_id\
        ).filter(and_(*conditions)\
        ).group_by(Project.id, Project.name\
        ).order_by(func.sum(Workload.work_hours).desc()).all()
    
    # 获取所有用户用于筛选
    users = User.query.filter_by(status=1).order_by(User.realname).all()
    
    return render_template('reports/weekly.html',
                         year=year,
                         week=week,
                         week_start=week_start,
                         week_end=week_end,
                         daily_data=daily_data,
                         user_summary=user_summary,
                         project_summary=project_summary,
                         users=users,
                         selected_user=user_id)


@reports_bp.route('/monthly')
@login_required
def monthly():
    """月工作量报表"""
    # 获取查询参数
    year = request.args.get('year', datetime.now().year, type=int)
    month = request.args.get('month', datetime.now().month, type=int)
    user_id = request.args.get('user_id', '').strip()
    project_id = request.args.get('project_id', '').strip()
    
    # 计算月的开始和结束日期
    month_start = date(year, month, 1)
    month_end = date(year, month, calendar.monthrange(year, month)[1])
    
    # 查询条件
    conditions = [
        Workload.work_date >= month_start,
        Workload.work_date <= month_end,
        Workload.del_flag == 0
    ]
    
    if user_id:
        conditions.append(Workload.create_by == user_id)
    
    if project_id:
        conditions.append(Workload.project_id == project_id)
    
    # 查询每日明细
    daily_data = db.session.query(
        User.realname.label('user_name'),
        Workload.work_date,
        func.sum(Workload.work_hours).label('total_hours'),
        func.count(Workload.id).label('record_count')
    ).join(User, User.id == Workload.create_by\
        ).filter(and_(*conditions)\
        ).group_by(Workload.create_by, Workload.work_date\
        ).order_by(Workload.work_date, User.realname).all()
    
    # 按人员汇总
    user_summary = db.session.query(
        User.id.label('user_id'),
        User.realname.label('user_name'),
        func.sum(Workload.work_hours).label('total_hours'),
        func.count(Workload.id).label('record_count')
    ).join(Workload, User.id == Workload.create_by\
        ).filter(and_(*conditions)\
        ).group_by(User.id, User.realname\
        ).order_by(func.sum(Workload.work_hours).desc()).all()
    
    # 按项目汇总
    project_summary = db.session.query(
        Project.id.label('project_id'),
        Project.name.label('project_name'),
        func.sum(Workload.work_hours).label('total_hours'),
        func.count(Workload.id).label('record_count')
    ).join(Workload, Project.id == Workload.project_id\
        ).filter(and_(*conditions)\
        ).group_by(Project.id, Project.name\
        ).order_by(func.sum(Workload.work_hours).desc()).all()
    
    # 获取筛选选项
    users = User.query.filter_by(status=1).order_by(User.realname).all()
    projects = Project.query.filter_by(del_flag=0).order_by(Project.name).all()
    
    return render_template('reports/monthly.html',
                         year=year,
                         month=month,
                         month_start=month_start,
                         month_end=month_end,
                         daily_data=daily_data,
                         user_summary=user_summary,
                         project_summary=project_summary,
                         users=users,
                         projects=projects,
                         selected_user=user_id,
                         selected_project=project_id)


@reports_bp.route('/project-workload')
@login_required
def project_workload():
    """项目工作量统计报表"""
    # 获取查询参数
    project_id = request.args.get('project_id', '').strip()
    start_date = request.args.get('start_date', '').strip()
    end_date = request.args.get('end_date', '').strip()
    
    # 构建查询条件
    conditions = [Workload.del_flag == 0]
    
    if project_id:
        conditions.append(Workload.project_id == project_id)
    
    if start_date:
        conditions.append(Workload.work_date >= start_date)
    
    if end_date:
        conditions.append(Workload.work_date <= end_date)
    
    # 查询项目工作量明细
    workload_data = db.session.query(
        Project.name.label('project_name'),
        Project.code.label('project_code'),
        User.realname.label('user_name'),
        Workload.work_date,
        Workload.work_hours,
        Workload.description,
        Workload.create_time
    ).join(Project, Project.id == Workload.project_id\
        ).join(User, User.id == Workload.create_by\
        ).filter(and_(*conditions)\
        ).order_by(Project.name, Workload.work_date, User.realname).all()
    
    # 按项目汇总
    project_summary = db.session.query(
        Project.id,
        Project.name,
        func.sum(Workload.work_hours).label('total_hours'),
        func.count(Workload.id).label('record_count')
    ).join(Workload, Project.id == Workload.project_id\
        ).filter(and_(*conditions)\
        ).group_by(Project.id, Project.name\
        ).order_by(func.sum(Workload.work_hours).desc()).all()
    
    # 按人员汇总
    user_summary = db.session.query(
        User.id,
        User.realname.label('user_name'),
        func.sum(Workload.work_hours).label('total_hours'),
        func.count(Workload.id).label('record_count')
    ).join(Workload, User.id == Workload.create_by\
        ).filter(and_(*conditions)\
        ).group_by(User.id, User.realname\
        ).order_by(func.sum(Workload.work_hours).desc()).all()
    
    # 获取项目列表
    projects = Project.query.filter_by(del_flag=0).order_by(Project.name).all()
    
    return render_template('reports/project_workload.html',
                         workload_data=workload_data,
                         project_summary=project_summary,
                         user_summary=user_summary,
                         projects=projects,
                         selected_project=project_id,
                         start_date=start_date,
                         end_date=end_date)


@reports_bp.route('/employee-performance')
@login_required
def employee_performance():
    """员工业绩报表"""
    # 获取查询参数
    year = request.args.get('year', datetime.now().year, type=int)
    quarter = request.args.get('quarter', '').strip()
    
    # 确定时间范围
    if quarter == '1':
        start_date = date(year, 1, 1)
        end_date = date(year, 3, 31)
    elif quarter == '2':
        start_date = date(year, 4, 1)
        end_date = date(year, 6, 30)
    elif quarter == '3':
        start_date = date(year, 7, 1)
        end_date = date(year, 9, 30)
    elif quarter == '4':
        start_date = date(year, 10, 1)
        end_date = date(year, 12, 31)
    else:
        start_date = date(year, 1, 1)
        end_date = date(year, 12, 31)
    
    # 查询员工工作量统计
    performance_data = db.session.query(
        User.id,
        User.realname,
        User.org_code,
        func.sum(Workload.work_hours).label('total_hours'),
        func.count(Workload.id).label('record_count'),
        func.count(Workload.project_id.distinct()).label('project_count')
    ).outerjoin(Workload, and_(
        User.id == Workload.create_by,
        Workload.work_date >= start_date,
        Workload.work_date <= end_date,
        Workload.del_flag == 0
    )).filter(User.status == 1\
        ).group_by(User.id, User.realname, User.org_code\
        ).order_by(func.sum(Workload.work_hours).desc()).all()
    
    # 按月统计趋势
    monthly_trend = db.session.query(
        func.strftime('%Y-%m', Workload.work_date).label('month'),
        func.sum(Workload.work_hours).label('total_hours'),
        func.count(Workload.id).label('record_count')
    ).filter(
        Workload.work_date >= start_date,
        Workload.work_date <= end_date,
        Workload.del_flag == 0
    ).group_by('month').order_by('month').all()
    
    return render_template('reports/employee_performance.html',
                         year=year,
                         quarter=quarter,
                         start_date=start_date,
                         end_date=end_date,
                         performance_data=performance_data,
                         monthly_trend=monthly_trend)


@reports_bp.route('/employee-detail/<user_id>')
@login_required
def employee_detail(user_id):
    """员工工作量详情"""
    # 获取查询参数
    start_date = request.args.get('start_date', '').strip()
    end_date = request.args.get('end_date', '').strip()
    
    # 获取员工信息
    user = User.query.get_or_404(user_id)
    
    # 构建查询条件
    conditions = [
        Workload.create_by == user_id,
        Workload.del_flag == 0
    ]
    
    if start_date:
        conditions.append(Workload.work_date >= start_date)
    
    if end_date:
        conditions.append(Workload.work_date <= end_date)
    
    # 查询详细工作量记录
    workload_records = db.session.query(
        Workload,
        Project.name.label('project_name')
    ).join(Project, Project.id == Workload.project_id\
        ).filter(and_(*conditions)\
        ).order_by(Workload.work_date.desc(), Workload.create_time.desc()).all()
    
    # 统计汇总
    total_hours = db.session.query(
        func.sum(Workload.work_hours)
    ).filter(and_(*conditions)).scalar() or 0
    
    total_records = db.session.query(
        func.count(Workload.id)
    ).filter(and_(*conditions)).scalar() or 0
    
    # 按项目汇总
    project_summary = db.session.query(
        Project.name.label('project_name'),
        func.sum(Workload.work_hours).label('total_hours'),
        func.count(Workload.id).label('record_count')
    ).join(Workload, Project.id == Workload.project_id\
        ).filter(and_(*conditions)\
        ).group_by(Project.id, Project.name\
        ).order_by(func.sum(Workload.work_hours).desc()).all()
    
    return render_template('reports/employee_detail.html',
                         user=user,
                         workload_records=workload_records,
                         project_summary=project_summary,
                         total_hours=total_hours,
                         total_records=total_records,
                         start_date=start_date,
                         end_date=end_date)


@reports_bp.route('/export/<report_type>')
@login_required
def export_report(report_type):
    """导出报表"""
    # 这里可以实现导出功能（CSV、Excel等）
    # 暂时返回提示
    flash('导出功能开发中...', 'info')
    return redirect(url_for('reports.index'))
