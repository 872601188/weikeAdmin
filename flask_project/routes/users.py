"""
用户管理路由 - 用户CRUD
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, User
from sqlalchemy import or_

users_bp = Blueprint('users', __name__)


@users_bp.route('/')
@login_required
def index():
    """用户列表"""
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    # 搜索条件
    keyword = request.args.get('keyword', '').strip()
    status = request.args.get('status', '').strip()
    
    query = User.query
    
    if keyword:
        query = query.filter(or_(
            User.username.contains(keyword),
            User.realname.contains(keyword),
            User.email.contains(keyword),
            User.work_no.contains(keyword)
        ))
    
    if status:
        query = query.filter_by(status=int(status))
    
    pagination = query.order_by(User.create_time.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    users = pagination.items
    return render_template('users/index.html', 
                         users=users, 
                         pagination=pagination,
                         keyword=keyword,
                         status=status)


@users_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """创建用户"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        realname = request.form.get('realname', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        org_code = request.form.get('org_code', '').strip()
        work_no = request.form.get('work_no', '').strip()
        post = request.form.get('post', '').strip()
        cost = request.form.get('cost', 1.00)
        password = request.form.get('password', '').strip()
        
        if not username or not realname:
            flash('用户名和真实姓名不能为空', 'error')
            return render_template('users/create.html')
        
        # 检查用户名是否已存在
        if User.query.filter_by(username=username).first():
            flash('用户名已存在', 'error')
            return render_template('users/create.html')
        
        # 创建用户
        user = User(
            username=username,
            realname=realname,
            email=email,
            phone=phone,
            org_code=org_code,
            work_no=work_no,
            post=post,
            cost=float(cost) if cost else 1.00,
            status=1
        )
        user.set_password(password or '123456')
        
        db.session.add(user)
        db.session.commit()
        
        flash('用户创建成功', 'success')
        return redirect(url_for('users.index'))
    
    return render_template('users/create.html')


@users_bp.route('/<user_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(user_id):
    """编辑用户"""
    user = User.query.get_or_404(user_id)
    
    if request.method == 'POST':
        user.realname = request.form.get('realname', '').strip()
        user.email = request.form.get('email', '').strip()
        user.phone = request.form.get('phone', '').strip()
        user.org_code = request.form.get('org_code', '').strip()
        user.work_no = request.form.get('work_no', '').strip()
        user.post = request.form.get('post', '').strip()
        cost = request.form.get('cost', '').strip()
        if cost:
            user.cost = float(cost)
        
        db.session.commit()
        flash('用户信息更新成功', 'success')
        return redirect(url_for('users.index'))
    
    return render_template('users/edit.html', user=user)


@users_bp.route('/<user_id>/delete', methods=['POST'])
@login_required
def delete(user_id):
    """删除用户（软删除）"""
    user = User.query.get_or_404(user_id)
    
    if user.id == current_user.id:
        flash('不能删除当前登录用户', 'error')
        return redirect(url_for('users.index'))
    
    user.status = 0  # 禁用用户
    db.session.commit()
    
    flash('用户已禁用', 'success')
    return redirect(url_for('users.index'))


@users_bp.route('/<user_id>')
@login_required
def detail(user_id):
    """用户详情"""
    user = User.query.get_or_404(user_id)
    return render_template('users/detail.html', user=user)


@users_bp.route('/reset-password/<user_id>', methods=['POST'])
@login_required
def reset_password(user_id):
    """重置用户密码"""
    user = User.query.get_or_404(user_id)
    user.set_password('123456')
    db.session.commit()
    flash('密码已重置为 123456', 'success')
    return redirect(url_for('users.index'))
