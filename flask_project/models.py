from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import uuid

db = SQLAlchemy()


def generate_uuid():
    """生成UUID字符串"""
    return str(uuid.uuid4()).replace('-', '')


class User(UserMixin, db.Model):
    """用户表 - 对应原sys_user表"""
    __tablename__ = 'sys_user'
    
    id = db.Column(db.String(32), primary_key=True, default=generate_uuid)
    username = db.Column(db.String(100), unique=True, nullable=True, comment='登录账号')
    realname = db.Column(db.String(100), nullable=True, comment='真实姓名')
    password_hash = db.Column(db.String(255), nullable=True, comment='密码哈希')
    salt = db.Column(db.String(45), nullable=True, comment='密码盐')
    email = db.Column(db.String(45), nullable=True, comment='电子邮件')
    phone = db.Column(db.String(45), nullable=True, comment='电话')
    sex = db.Column(db.Integer, nullable=True, comment='性别')
    telephone = db.Column(db.String(45), nullable=True, comment='座机')
    org_code = db.Column(db.String(64), nullable=True, comment='机构编码')
    status = db.Column(db.Integer, nullable=True, default=1, comment='状态:1-正常,2-冻结')
    work_no = db.Column(db.String(100), nullable=True, comment='工号')
    post = db.Column(db.String(100), nullable=True, comment='职务')
    avatar = db.Column(db.String(255), nullable=True, comment='头像')
    cost = db.Column(db.Numeric(6, 2), default=1.00, comment='成本系数')
    type = db.Column(db.String(10), nullable=True, comment='企微类别')
    
    # 审计字段
    create_by = db.Column(db.String(32), nullable=True, comment='创建人')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    update_by = db.Column(db.String(32), nullable=True, comment='更新人')
    update_time = db.Column(db.DateTime, onupdate=datetime.now, comment='更新时间')
    
    def set_password(self, password):
        """设置密码"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """验证密码"""
        if self.password_hash:
            return check_password_hash(self.password_hash, password)
        return False
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'realname': self.realname,
            'email': self.email,
            'phone': self.phone,
            'org_code': self.org_code,
            'status': self.status,
            'work_no': self.work_no,
            'post': self.post,
            'cost': float(self.cost) if self.cost else 1.00,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
        }
    
    def is_admin(self):
        """检查是否为管理员"""
        return self.username == 'admin' or self.org_code == 'ADMIN'


class Customer(db.Model):
    """客户表"""
    __tablename__ = 'oss_customer'
    
    id = db.Column(db.String(50), primary_key=True, default=generate_uuid)
    name = db.Column(db.String(64), nullable=False, comment='客户名称')
    code = db.Column(db.String(50), nullable=True, comment='客户编码')
    category = db.Column(db.String(16), nullable=False, comment='客户类别')
    industry = db.Column(db.String(16), nullable=False, comment='所属行业')
    source = db.Column(db.String(16), nullable=False, comment='客户来源')
    region = db.Column(db.String(64), nullable=False, comment='所在地区')
    address = db.Column(db.String(128), nullable=True, comment='公司地址')
    website = db.Column(db.String(128), nullable=True, comment='公司网址')
    business = db.Column(db.String(256), nullable=True, comment='业务说明')
    customer_owner = db.Column(db.String(32), nullable=True, comment='客户所有者')
    enabled = db.Column(db.String(32), default='1', comment='是否有效')
    del_flag = db.Column(db.Integer, default=0, comment='逻辑删除')
    
    create_by = db.Column(db.String(50), nullable=True)
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_by = db.Column(db.String(50), nullable=True)
    update_time = db.Column(db.DateTime, onupdate=datetime.now)


class PreProject(db.Model):
    """预立项表"""
    __tablename__ = 'oss_pre_project'
    
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    name = db.Column(db.String(64), nullable=True, comment='项目名称')
    code = db.Column(db.String(32), nullable=True, comment='项目编号')
    pre_date = db.Column(db.Date, nullable=True, comment='预立项日期')
    customer_id = db.Column(db.String(32), db.ForeignKey('oss_customer.id'), nullable=True)
    salesman = db.Column(db.String(32), nullable=True, comment='当前销售经理')
    contract_amount = db.Column(db.String(10), nullable=True, comment='预计签约金额')
    status = db.Column(db.String(32), nullable=True, comment='项目状态')
    is_project = db.Column(db.Integer, default=0, comment='是否关联立项')
    is_contract = db.Column(db.Integer, default=0, comment='是否关联合同')
    del_flag = db.Column(db.Integer, default=0)
    
    create_by = db.Column(db.String(50), nullable=True)
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, onupdate=datetime.now)
    
    customer = db.relationship('Customer', backref='pre_projects')


class Project(db.Model):
    """项目立项表"""
    __tablename__ = 'oss_project'
    
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    code = db.Column(db.String(32), nullable=False, comment='立项编号')
    name = db.Column(db.String(64), nullable=False, comment='项目名称')
    start_date = db.Column(db.Date, nullable=True, comment='起始日期')
    end_date = db.Column(db.Date, nullable=True, comment='结束日期')
    category = db.Column(db.String(32), nullable=True, comment='项目类型')
    manager = db.Column(db.String(36), db.ForeignKey('sys_user.id'), nullable=True, comment='项目经理')
    salesman = db.Column(db.String(36), db.ForeignKey('sys_user.id'), nullable=True, comment='销售经理')
    status = db.Column(db.String(32), nullable=True, comment='项目状态')
    customer = db.Column(db.String(64), nullable=True, comment='客户名称')
    contract_value = db.Column(db.String(255), nullable=True, comment='签约金额')
    progress = db.Column(db.Numeric(5, 2), default=0.00, comment='项目进度')
    post_project_time = db.Column(db.Date, nullable=True, comment='实际结项时间')
    del_flag = db.Column(db.Integer, default=0)
    
    create_by = db.Column(db.String(50), nullable=True)
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, onupdate=datetime.now)
    
    manager_user = db.relationship('User', foreign_keys=[manager], backref='managed_projects', overlaps="manager_rel")
    salesman_user = db.relationship('User', foreign_keys=[salesman], backref='sold_projects', overlaps="salesman_rel")
    
    # 使用primaryjoin避免冲突
    manager_rel = db.relationship('User', foreign_keys='Project.manager', backref='projects_as_manager', lazy='joined')
    salesman_rel = db.relationship('User', foreign_keys='Project.salesman', backref='projects_as_salesman')


class Workload(db.Model):
    """工作量表"""
    __tablename__ = 'oss_workload'
    
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    project_id = db.Column(db.String(36), db.ForeignKey('oss_project.id'), nullable=True)
    task_id = db.Column(db.String(36), nullable=True)
    work_date = db.Column(db.Date, nullable=True, comment='工作日期')
    # 原有字段兼容
    work_hours = db.Column(db.Numeric(10, 2), nullable=True, comment='工作时长', default=0)
    description = db.Column(db.Text, nullable=True, comment='工作内容')
    work_content = db.Column(db.Text, nullable=True, comment='工作内容')
    # 正确的字段映射
    apply_hours = db.Column(db.Numeric(10, 2), nullable=True, comment='提交工时', default=0)
    audit_hours = db.Column(db.Numeric(10, 2), nullable=True, comment='有效工时(确认工作量)', default=0)
    rated_hours = db.Column(db.Numeric(10, 2), nullable=True, comment='额定工时', default=0)
    # create_by 存的是用户名，不是ID
    create_by = db.Column(db.String(50), nullable=True, comment='报工人员用户名')
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_by = db.Column(db.String(50), nullable=True)
    update_time = db.Column(db.DateTime, onupdate=datetime.now)
    del_flag = db.Column(db.Integer, default=0, comment='逻辑删除')
    status = db.Column(db.String(20), nullable=True, comment='确认状态')
    category = db.Column(db.String(32), nullable=True, comment='工作形式')
    content = db.Column(db.String(1024), nullable=True, comment='工作内容')
    start_date = db.Column(db.Date, nullable=True, comment='开始时间')
    end_date = db.Column(db.Date, nullable=True, comment='结束时间')
    work_place = db.Column(db.String(32), nullable=True, comment='工作地点')
    matter = db.Column(db.String(32), nullable=True, comment='工作事项')
    
    project = db.relationship('Project', backref='workloads')
    
    def get_creator_name(self):
        """获取报工人员真实姓名"""
        if self.create_by:
            user = User.query.filter_by(username=self.create_by).first()
            if user:
                return user.realname or user.username
            return self.create_by
        return '-'
    
    def get_apply_hours_display(self):
        """获取报工工时显示"""
        if self.apply_hours is not None:
            return float(self.apply_hours)
        return 0.0
    
    def get_audit_hours_display(self):
        """获取确认工作量显示"""
        if self.audit_hours is not None:
            return float(self.audit_hours)
        return 0.0


class ProjectCollection(db.Model):
    """项目回款表"""
    __tablename__ = 'oss_project_collection_amount'
    
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    project_id = db.Column(db.String(36), db.ForeignKey('oss_project.id'), nullable=True)
    collection_amount = db.Column(db.Numeric(10, 2), nullable=True, comment='回款金额')
    collection_time = db.Column(db.Date, nullable=True, comment='回款日期')
    collection_date = db.Column(db.Date, nullable=True, comment='回款日期')
    collection_remark = db.Column(db.String(255), nullable=True, comment='回款备注')
    create_time = db.Column(db.DateTime, default=datetime.now)
    create_by = db.Column(db.String(50), nullable=True)
    del_flag = db.Column(db.Integer, default=0)
    
    project = db.relationship('Project', backref='collections')


class Contract(db.Model):
    """合同表"""
    __tablename__ = 'oss_contract'
    
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    name = db.Column(db.String(200), nullable=True, comment='合同名称')
    project_id = db.Column(db.String(36), db.ForeignKey('oss_project.id'), nullable=True)
    code = db.Column(db.String(32), nullable=True, comment='项目编号')
    customer_id = db.Column(db.String(64), db.ForeignKey('oss_customer.id'), nullable=True)
    amount = db.Column(db.Numeric(10, 2), nullable=True, comment='合同金额')
    contract_type = db.Column(db.String(32), nullable=True, comment='合同类型')
    status = db.Column(db.Integer, nullable=True, comment='审批状态')
    
    create_time = db.Column(db.DateTime, default=datetime.now)
    
    project = db.relationship('Project', backref='contracts')
    customer_obj = db.relationship('Customer', backref='contracts')
