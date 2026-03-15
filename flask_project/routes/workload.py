"""
工作量管理路由
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, Workload, Project, User
from sqlalchemy import func, and_
from datetime import datetime, date, timedelta

workload_bp = Blueprint('workload', __name__)


@workload_bp.route('/')
@login_required
def index():
    """工作量列表"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    # 筛选条件
    project_id = request.args.get('project_id', '').strip()
    start_date = request.args.get('start_date', '').strip()
    end_date = request.args.get('end_date', '').strip()
    
    conditions = [Workload.del_flag == 0]
    
    if project_id:
        conditions.append(Workload.project_id == project_id)
    
    if start_date:
        conditions.append(Workload.work_date >= start_date)
    
    if end_date:
        conditions.append(Workload.work_date <= end_date)
    
    # 非管理员只能查看自己的工作量 - create_by 存的是用户名
    if not current_user.is_admin():
        conditions.append(Workload.create_by == current_user.username)
    
    query = Workload.query.filter(and_(*conditions))
    
    pagination = query.order_by(Workload.work_date.desc(), Workload.create_time.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # 获取项目列表用于筛选
    projects = Project.query.filter_by(del_flag=0).order_by(Project.name).all()
    
    return render_template('workload/index.html',
                         workloads=pagination.items,
                         pagination=pagination,
                         projects=projects,
                         project_id=project_id,
                         start_date=start_date,
                         end_date=end_date)


@workload_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """添加工作量"""
    if request.method == 'POST':
        project_id = request.form.get('project_id', '').strip()
        work_date = request.form.get('work_date', '').strip()
        work_hours = request.form.get('work_hours', '').strip()
        description = request.form.get('description', '').strip()
        
        if not all([project_id, work_date, work_hours]):
            flash('请填写必填项', 'error')
            return redirect(url_for('workload.create'))
        
        try:
            work_hours = float(work_hours)
            if work_hours <= 0 or work_hours > 24:
                flash('工时必须在0-24之间', 'error')
                return redirect(url_for('workload.create'))
        except ValueError:
            flash('工时格式不正确', 'error')
            return redirect(url_for('workload.create'))
        
        # 检查日期是否已锁定
        work_date_obj = datetime.strptime(work_date, '%Y-%m-%d').date()
        # TODO: 添加日期锁定检查逻辑
        
        workload = Workload(
            project_id=project_id,
            work_date=work_date_obj,
            work_hours=work_hours,
            apply_hours=work_hours,
            audit_hours=work_hours,
            description=description,
            content=description,
            create_by=current_user.username,
            update_by=current_user.username
        )
        
        db.session.add(workload)
        db.session.commit()
        
        flash('工作量添加成功', 'success')
        return redirect(url_for('workload.index'))
    
    # 获取项目列表
    projects = Project.query.filter_by(del_flag=0).order_by(Project.name).all()
    
    # 默认日期为今天
    today = date.today().strftime('%Y-%m-%d')
    
    return render_template('workload/create.html', projects=projects, today=today)


@workload_bp.route('/<workload_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(workload_id):
    """编辑工作量"""
    workload = Workload.query.get_or_404(workload_id)
    
    # 检查权限 - create_by 存的是用户名
    if not current_user.is_admin() and workload.create_by != current_user.username:
        flash('无权编辑此工作量', 'error')
        return redirect(url_for('workload.index'))
    
    if request.method == 'POST':
        workload.project_id = request.form.get('project_id', '').strip()
        work_date = request.form.get('work_date', '').strip()
        work_hours = float(request.form.get('work_hours', 0))
        workload.work_hours = work_hours
        workload.apply_hours = work_hours
        workload.audit_hours = work_hours
        workload.description = request.form.get('description', '').strip()
        workload.content = request.form.get('description', '').strip()
        workload.update_by = current_user.username
        workload.update_time = datetime.now()
        
        if work_date:
            workload.work_date = datetime.strptime(work_date, '%Y-%m-%d').date()
        
        db.session.commit()
        flash('工作量更新成功', 'success')
        return redirect(url_for('workload.index'))
    
    projects = Project.query.filter_by(del_flag=0).order_by(Project.name).all()
    
    return render_template('workload/edit.html', workload=workload, projects=projects)


@workload_bp.route('/<workload_id>/delete', methods=['POST'])
@login_required
def delete(workload_id):
    """删除工作量"""
    workload = Workload.query.get_or_404(workload_id)
    
    # 检查权限 - create_by 存的是用户名
    if not current_user.is_admin() and workload.create_by != current_user.username:
        flash('无权删除此工作量', 'error')
        return redirect(url_for('workload.index'))
    
    workload.del_flag = 1
    workload.update_by = current_user.username
    workload.update_time = datetime.now()
    db.session.commit()
    
    flash('工作量已删除', 'success')
    return redirect(url_for('workload.index'))


@workload_bp.route('/my-workload')
@login_required
def my_workload():
    """我的工作量"""
    # 获取当前用户的月度工作量统计 - 使用确认工作量
    current_year = datetime.now().year
    current_month = datetime.now().month
    
    # 月度汇总
    monthly_summary = db.session.query(
        func.strftime('%Y-%m', Workload.work_date).label('month'),
        func.sum(Workload.audit_hours).label('total_hours'),
        func.count(Workload.id).label('record_count')
    ).filter(
        Workload.create_by == current_user.username,
        Workload.del_flag == 0,
        func.strftime('%Y', Workload.work_date) == str(current_year)
    ).group_by('month').order_by('month').all()
    
    # 按项目汇总
    project_summary = db.session.query(
        Project.name,
        func.sum(Workload.audit_hours).label('total_hours'),
        func.count(Workload.id).label('record_count')
    ).join(Workload, Project.id == Workload.project_id\
        ).filter(
            Workload.create_by == current_user.username,
            Workload.del_flag == 0
        ).group_by(Project.id, Project.name\
        ).order_by(func.sum(Workload.audit_hours).desc()).all()
    
    return render_template('workload/my_workload.html',
                         monthly_summary=monthly_summary,
                         project_summary=project_summary)
