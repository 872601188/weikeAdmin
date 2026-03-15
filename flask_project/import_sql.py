"""
SQL数据导入脚本
用于将现有MySQL SQL文件导入到SQLite数据库
"""
import os
import re
import hashlib
import uuid
from datetime import datetime
from decimal import Decimal


def generate_uuid():
    """生成UUID字符串"""
    return str(uuid.uuid4()).replace('-', '')


def parse_insert_values(sql_content, table_name):
    """解析INSERT语句中的值"""
    # 匹配 INSERT INTO `table_name` VALUES (...),(...);
    pattern = rf"INSERT INTO\s+`?{table_name}`?\s+VALUES\s+(.+?);"
    matches = re.findall(pattern, sql_content, re.IGNORECASE | re.DOTALL)
    
    all_values = []
    for match in matches:
        # 处理多行VALUES
        # 找到所有括号内的值组
        value_pattern = r'\((.*?)\)(?:,|$)'
        value_groups = re.findall(value_pattern, match, re.DOTALL)
        
        for group in value_groups:
            # 解析单个值组
            values = parse_value_group(group)
            all_values.append(values)
    
    return all_values


def parse_value_group(group):
    """解析值组，处理引号内的逗号"""
    values = []
    current = ''
    in_quote = False
    quote_char = None
    
    i = 0
    while i < len(group):
        char = group[i]
        
        if not in_quote and char in "'\"":
            in_quote = True
            quote_char = char
            i += 1
        elif in_quote and char == quote_char:
            # 检查是否是转义
            if i + 1 < len(group) and group[i + 1] == quote_char:
                current += char
                i += 2
            else:
                in_quote = False
                quote_char = None
                i += 1
        elif not in_quote and char == ',':
            values.append(current.strip())
            current = ''
            i += 1
        else:
            current += char
            i += 1
    
    if current.strip():
        values.append(current.strip())
    
    return values


def clean_value(value):
    """清理值"""
    if value is None or value == 'NULL' or value == 'null':
        return None
    value = value.strip()
    if (value.startswith("'") and value.endswith("'")) or \
       (value.startswith('"') and value.endswith('"')):
        value = value[1:-1]
        # 处理转义引号
        value = value.replace("''", "'").replace('""', '"')
    return value if value else None


def parse_datetime(value):
    """解析日期时间"""
    if not value:
        return None
    value = clean_value(value)
    if not value:
        return None
    try:
        # 处理 MySQL datetime 格式
        return datetime.strptime(value, '%Y-%m-%d %H:%M:%S')
    except:
        try:
            return datetime.strptime(value, '%Y-%m-%d')
        except:
            return None


def parse_date(value):
    """解析日期"""
    if not value:
        return None
    value = clean_value(value)
    if not value:
        return None
    try:
        return datetime.strptime(value, '%Y-%m-%d').date()
    except:
        return None


def parse_decimal(value):
    """解析小数"""
    if not value:
        return None
    value = clean_value(value)
    if not value:
        return None
    try:
        return Decimal(value)
    except:
        return None


def parse_int(value):
    """解析整数"""
    if not value:
        return None
    value = clean_value(value)
    if not value:
        return None
    try:
        return int(value)
    except:
        return None


def import_users(sql_content, db_session, User):
    """导入用户数据"""
    print("正在导入用户数据...")
    values_list = parse_insert_values(sql_content, 'sys_user')
    
    count = 0
    for values in values_list:
        if len(values) < 5:
            continue
        
        try:
            user_id = clean_value(values[0]) or generate_uuid()
            username = clean_value(values[1])
            realname = clean_value(values[2])
            password = clean_value(values[3])
            salt = clean_value(values[4])
            avatar = clean_value(values[5]) if len(values) > 5 else None
            sex = parse_int(values[7]) if len(values) > 7 else None
            email = clean_value(values[8]) if len(values) > 8 else None
            phone = clean_value(values[9]) if len(values) > 9 else None
            org_code = clean_value(values[10]) if len(values) > 10 else None
            status = parse_int(values[11]) if len(values) > 11 else 1
            del_flag = parse_int(values[12]) if len(values) > 12 else 0
            work_no = clean_value(values[19]) if len(values) > 19 else None
            post = clean_value(values[20]) if len(values) > 20 else None
            telephone = clean_value(values[21]) if len(values) > 21 else None
            create_time = parse_datetime(values[23]) if len(values) > 23 else datetime.now()
            update_time = parse_datetime(values[25]) if len(values) > 25 else None
            cost = parse_decimal(values[38]) if len(values) > 38 else Decimal('1.00')
            user_type = clean_value(values[39]) if len(values) > 39 else None
            
            if not username:
                continue
            
            # 检查用户是否已存在
            existing = db_session.query(User).filter_by(username=username).first()
            if existing:
                print(f"  用户已存在，跳过: {username}")
                continue
            
            user = User(
                id=user_id,
                username=username,
                realname=realname or username,
                password_hash=password,
                salt=salt,
                avatar=avatar,
                sex=sex,
                email=email,
                phone=phone,
                org_code=org_code,
                status=1 if status == 1 else 0,  # 只保留正常状态用户
                work_no=work_no,
                post=post,
                telephone=telephone,
                cost=cost or Decimal('1.00'),
                type=user_type,
                create_time=create_time,
                update_time=update_time
            )
            db_session.add(user)
            count += 1
            
            if count % 50 == 0:
                db_session.commit()
                print(f"  已导入 {count} 个用户...")
        
        except Exception as e:
            print(f"  导入用户失败: {e}")
            continue
    
    db_session.commit()
    print(f"用户数据导入完成，共导入 {count} 个用户")
    return count


def import_train_projects(sql_content, db_session, Project):
    """导入培训项目数据"""
    print("正在导入培训项目数据...")
    values_list = parse_insert_values(sql_content, 'onl_oss_train')
    
    count = 0
    for values in values_list:
        if len(values) < 8:
            continue
        
        try:
            project_id = clean_value(values[0]) or generate_uuid()
            create_by = clean_value(values[1])
            create_time = parse_datetime(values[2])
            name = clean_value(values[6])
            train_type = clean_value(values[7])
            start_date = parse_date(values[8])
            lecturer = clean_value(values[9])
            trainee = parse_int(values[10])
            examinee = parse_int(values[11])
            examination_passer = parse_int(values[12])
            satisficing = parse_decimal(values[13])
            estimate = clean_value(values[14])
            proposal = clean_value(values[15])
            end_date = parse_date(values[16])
            remark = clean_value(values[17])
            
            if not name:
                continue
            
            # 检查项目是否已存在
            existing = db_session.query(Project).filter_by(name=name).first()
            if existing:
                print(f"  项目已存在，跳过: {name}")
                continue
            
            # 生成项目编码
            code = f"TRAIN-{datetime.now().strftime('%Y%m%d')}-{count+1:04d}"
            
            project = Project(
                id=project_id,
                code=code,
                name=name,
                category='train',
                status='perform',
                customer=remark,  # 客户名称放在备注字段
                start_date=start_date,
                end_date=end_date,
                del_flag=0,
                create_time=create_time or datetime.now()
            )
            db_session.add(project)
            count += 1
            
            if count % 10 == 0:
                db_session.commit()
                print(f"  已导入 {count} 个培训项目...")
        
        except Exception as e:
            print(f"  导入培训项目失败: {e}")
            continue
    
    db_session.commit()
    print(f"培训项目数据导入完成，共导入 {count} 个项目")
    return count


def import_apply_resources(sql_content, db_session, Project):
    """导入售前资源申请数据作为项目"""
    print("正在导入售前资源项目数据...")
    values_list = parse_insert_values(sql_content, 'oss_apply_resources')
    
    count = 0
    project_types = {
        '1': 'assess',  # 评估
        '2': 'consult', # 咨询
        '3': 'develop', # 研发
        '4': 'train',   # 培训
        '5': 'mixture'  # 混合
    }
    
    for values in values_list:
        if len(values) < 10:
            continue
        
        try:
            # 使用预立项项目名称或工作描述生成项目名称
            # 注意：字段索引要对应正确
            pre_project = clean_value(values[4])  # pre_project 字段
            work_desc = clean_value(values[7])    # work_desc 字段
            pre_sale_expert = clean_value(values[5])  # 售前专家
            project_type = clean_value(values[1])
            create_time = parse_datetime(values[10])  # create_time 字段
            
            # 优先使用预立项项目名称，如果没有则使用工作描述
            name = pre_project or work_desc
            if not name:
                continue
            
            # 检查项目是否已存在（避免重复）
            existing = db_session.query(Project).filter_by(name=name).first()
            if existing:
                continue
            
            # 生成项目编码
            count += 1
            code = f"PRE-{datetime.now().strftime('%Y%m%d')}-{count:04d}"
            
            category = project_types.get(project_type, 'consult')
            
            project = Project(
                id=generate_uuid(),
                code=code,
                name=name[:64],  # 限制长度
                category=category,
                status='setting',
                del_flag=0,
                create_time=create_time or datetime.now()
            )
            db_session.add(project)
            
            if count % 50 == 0:
                db_session.commit()
                print(f"  已导入 {count} 个售前项目...")
        
        except Exception as e:
            print(f"  导入售前项目失败: {e}")
            continue
    
    db_session.commit()
    print(f"售前项目数据导入完成，共导入 {count} 个项目")
    return count


def main():
    """主函数"""
    print("=" * 60)
    print("SQL数据导入工具")
    print("=" * 60)
    
    # 导入Flask应用
    try:
        from app import create_app
        from models import db, User, Project
    except ImportError as e:
        print(f"导入错误: {e}")
        print("请确保在正确的目录下运行此脚本")
        return
    
    app = create_app()
    
    with app.app_context():
        sql_dir = os.path.join(os.path.dirname(__file__), '..', 'sql')
        
        if not os.path.exists(sql_dir):
            print(f"SQL目录不存在: {sql_dir}")
            sql_dir = os.path.join(os.path.dirname(__file__), 'sql')
            print(f"尝试使用: {sql_dir}")
        
        if not os.path.exists(sql_dir):
            print("找不到SQL文件目录，请检查文件路径")
            return
        
        print(f"SQL文件目录: {sql_dir}")
        print()
        
        total_users = 0
        total_projects = 0
        
        # 导入用户
        user_sql_file = os.path.join(sql_dir, 'sys_user.sql')
        if os.path.exists(user_sql_file):
            print(f"找到用户SQL文件: {user_sql_file}")
            with open(user_sql_file, 'r', encoding='utf-8') as f:
                sql_content = f.read()
            total_users = import_users(sql_content, db.session, User)
        else:
            print(f"未找到用户SQL文件: {user_sql_file}")
        
        print()
        
        # 导入培训项目
        project_sql_file = os.path.join(sql_dir, 'onl_oss_train.sql')
        if os.path.exists(project_sql_file):
            print(f"找到项目SQL文件: {project_sql_file}")
            with open(project_sql_file, 'r', encoding='utf-8') as f:
                sql_content = f.read()
            total_projects += import_train_projects(sql_content, db.session, Project)
            total_projects += import_apply_resources(sql_content, db.session, Project)
        else:
            print(f"未找到项目SQL文件: {project_sql_file}")
        
        print()
        print("=" * 60)
        print("数据导入完成！")
        print(f"- 导入用户: {total_users} 个")
        print(f"- 导入项目: {total_projects} 个")
        print("=" * 60)
        print()
        print("默认管理员账号: admin / admin123")


if __name__ == '__main__':
    main()
