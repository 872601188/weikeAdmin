"""
项目管理路由
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, Project, PreProject, Customer, Workload, ProjectCollection
from sqlalchemy import or_, func
from datetime import datetime, timedelta

projects_bp = Blueprint('projects', __name__)


@projects_bp.route('/')
@login_required
def index():
    """项目列表"""
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    # 筛选条件
    keyword = request.args.get('keyword', '').strip()
    status = request.args.get('status', '').strip()
    category = request.args.get('category', '').strip()
    
    query = Project.query.filter_by(del_flag=0)
    
    if keyword:
        query = query.filter(or_(
            Project.name.contains(keyword),
            Project.code.contains(keyword),
            Project.customer.contains(keyword)
        ))
    
    if status:
        query = query.filter_by(status=status)
    
    if category:
        query = query.filter_by(category=category)
    
    pagination = query.order_by(Project.create_time.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # 获取所有用户映射（用户名 -> 真实姓名）
    from models import User
    users = User.query.all()
    user_map = {u.username: u.realname for u in users}
    
    # 获取每个项目的报工条数
    project_ids = [p.id for p in pagination.items]
    workload_counts = {}
    if project_ids:
        counts = db.session.query(
            Workload.project_id,
            func.count(Workload.id).label('record_count')
        ).filter(Workload.project_id.in_(project_ids)).group_by(Workload.project_id).all()
        workload_counts = {c.project_id: c.record_count for c in counts}
    
    return render_template('projects/index.html',
                         projects=pagination.items,
                         pagination=pagination,
                         keyword=keyword,
                         status=status,
                         category=category,
                         user_map=user_map,
                         workload_counts=workload_counts)


@projects_bp.route('/<project_id>/workloads')
@login_required
def get_project_workloads(project_id):
    """获取项目的报工记录（AJAX接口）"""
    project = Project.query.get_or_404(project_id)
    
    # 获取详细报工记录 - create_by 存的是用户名
    workload_records = Workload.query.filter(
        Workload.project_id == project_id,
        Workload.del_flag == 0
    ).order_by(Workload.work_date.desc(), Workload.create_time.desc()).all()
    
    # 转换为JSON格式
    records = []
    total_audit_hours = 0
    for wl in workload_records:
        user = User.query.filter_by(username=wl.create_by).first()
        user_name = user.realname if user else (wl.create_by or '-')
        apply_hours = float(wl.apply_hours) if wl.apply_hours else 0
        audit_hours = float(wl.audit_hours) if wl.audit_hours else 0
        total_audit_hours += audit_hours
        
        records.append({
            'user_name': user_name,
            'work_date': wl.work_date.strftime('%Y-%m-%d') if wl.work_date else None,
            'apply_hours': apply_hours,
            'audit_hours': audit_hours,
            'status': wl.status or 'unconfirmed',
            'description': wl.content or wl.description or '-',
            'create_time': wl.create_time.strftime('%Y-%m-%d %H:%M') if wl.create_time else '-'
        })
    
    return jsonify({
        'project_name': project.name,
        'project_code': project.code,
        'records': records,
        'total_hours': total_audit_hours,
        'record_count': len(records)
    })


@projects_bp.route('/<project_id>')
@login_required
def detail(project_id):
    """项目详情"""
    project = Project.query.get_or_404(project_id)
    
    # 获取项目工作量统计 - 使用确认工作量(audit_hours)
    workload_stats = db.session.query(
        func.coalesce(func.sum(Workload.audit_hours), 0).label('total_hours'),
        func.count(Workload.id).label('record_count')
    ).filter_by(project_id=project_id, del_flag=0).first()
    
    # 获取项目成员工作量汇总 - 按用户名分组
    member_workloads_raw = db.session.query(
        Workload.create_by,
        func.sum(Workload.audit_hours).label('total_hours'),
        func.count(Workload.id).label('record_count')
    ).filter(Workload.project_id == project_id, Workload.del_flag == 0\
        ).group_by(Workload.create_by).all()
    
    # 转换为带真实姓名的列表
    member_workloads = []
    for m in member_workloads_raw:
        user = User.query.filter_by(username=m.create_by).first()
        member_workloads.append({
            'user_name': user.realname if user else m.create_by,
            'total_hours': m.total_hours or 0,
            'record_count': m.record_count
        })
    
    # 获取详细报工记录 - 不再使用JOIN，因为create_by存的是用户名
    workload_records = db.session.query(Workload\
        ).filter(Workload.project_id == project_id, Workload.del_flag == 0\
        ).order_by(Workload.work_date.desc(), Workload.create_time.desc()).all()
    
    # 包装成类似元组的对象以兼容模板
    class WorkloadWrapper:
        def __init__(self, workload):
            self.Workload = workload
    
    workload_records = [WorkloadWrapper(w) for w in workload_records]
    
    # 获取用户映射（用户名 -> 真实姓名）
    users = User.query.all()
    user_map = {u.username: u.realname for u in users}
    
    return render_template('projects/detail.html',
                         project=project,
                         workload_stats=workload_stats,
                         member_workloads=member_workloads,
                         workload_records=workload_records,
                         user_map=user_map)


@projects_bp.route('/stats')
@login_required
def stats():
    """项目统计"""
    # 按状态统计项目数量
    status_stats = db.session.query(
        Project.status,
        func.count(Project.id).label('count')
    ).filter_by(del_flag=0).group_by(Project.status).all()
    
    # 按类型统计项目数量
    category_stats = db.session.query(
        Project.category,
        func.count(Project.id).label('count')
    ).filter_by(del_flag=0).group_by(Project.category).all()
    
    # 按月统计新项目
    monthly_stats = db.session.query(
        func.strftime('%Y-%m', Project.create_time).label('month'),
        func.count(Project.id).label('count')
    ).filter(
        Project.create_time >= datetime.now() - timedelta(days=365)
    ).group_by('month').order_by('month').all()
    
    return render_template('projects/stats.html',
                         status_stats=status_stats,
                         category_stats=category_stats,
                         monthly_stats=monthly_stats)
