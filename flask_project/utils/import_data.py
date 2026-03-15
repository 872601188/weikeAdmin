"""
数据导入工具：将MySQL导出的SQL数据转换为SQLite数据库
"""
import sqlite3
import re
import os
from datetime import datetime


def init_database(db_path='work_report.db'):
    """初始化SQLite数据库并创建表结构"""
    if os.path.exists(db_path):
        os.remove(db_path)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 创建用户表
    cursor.execute('''
    CREATE TABLE sys_user (
        id VARCHAR(32) PRIMARY KEY,
        username VARCHAR(100) UNIQUE,
        realname VARCHAR(100),
        password_hash VARCHAR(255),
        salt VARCHAR(45),
        email VARCHAR(45),
        phone VARCHAR(45),
        org_code VARCHAR(64),
        status INTEGER DEFAULT 1,
        work_no VARCHAR(100) UNIQUE,
        post VARCHAR(100),
        avatar VARCHAR(255),
        cost DECIMAL(6,2) DEFAULT 1.00,
        type VARCHAR(10),
        create_by VARCHAR(32),
        create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
        update_by VARCHAR(32),
        update_time DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # 创建客户表
    cursor.execute('''
    CREATE TABLE oss_customer (
        id VARCHAR(50) PRIMARY KEY,
        name VARCHAR(64) NOT NULL,
        code VARCHAR(50),
        category VARCHAR(16) NOT NULL,
        industry VARCHAR(16) NOT NULL,
        source VARCHAR(16) NOT NULL,
        region VARCHAR(64) NOT NULL,
        address VARCHAR(128),
        website VARCHAR(128),
        business VARCHAR(256),
        customer_owner VARCHAR(32),
        enabled VARCHAR(32) DEFAULT '1',
        del_flag INTEGER DEFAULT 0,
        create_by VARCHAR(50),
        create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
        update_by VARCHAR(50),
        update_time DATETIME
    )
    ''')
    
    # 创建预立项表
    cursor.execute('''
    CREATE TABLE oss_pre_project (
        id VARCHAR(36) PRIMARY KEY,
        name VARCHAR(64),
        code VARCHAR(32),
        pre_date DATE,
        customer_id VARCHAR(32),
        salesman VARCHAR(32),
        contract_amount VARCHAR(10),
        status VARCHAR(32),
        is_project INTEGER DEFAULT 0,
        is_contract INTEGER DEFAULT 0,
        del_flag INTEGER DEFAULT 0,
        create_by VARCHAR(50),
        create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
        update_time DATETIME
    )
    ''')
    
    # 创建项目表
    cursor.execute('''
    CREATE TABLE oss_project (
        id VARCHAR(36) PRIMARY KEY,
        code VARCHAR(32) NOT NULL,
        name VARCHAR(64) NOT NULL,
        start_date DATE,
        end_date DATE,
        category VARCHAR(32),
        manager VARCHAR(36),
        salesman VARCHAR(36),
        status VARCHAR(32),
        customer VARCHAR(64),
        contract_value VARCHAR(255),
        progress DECIMAL(5,2) DEFAULT 0.00,
        post_project_time DATE,
        del_flag INTEGER DEFAULT 0,
        create_by VARCHAR(50),
        create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
        update_time DATETIME
    )
    ''')
    
    # 创建工作量表
    cursor.execute('''
    CREATE TABLE oss_workload (
        id VARCHAR(36) PRIMARY KEY,
        project_id VARCHAR(36),
        task_id VARCHAR(36),
        work_date DATE,
        work_hours DECIMAL(10,2),
        work_content TEXT,
        create_by VARCHAR(50),
        create_time DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # 创建回款表
    cursor.execute('''
    CREATE TABLE oss_project_collection_amount (
        id VARCHAR(36) PRIMARY KEY,
        project_id VARCHAR(36),
        collection_amount DECIMAL(10,2),
        collection_date DATE,
        collection_remark VARCHAR(255)
    )
    ''')
    
    # 创建合同表
    cursor.execute('''
    CREATE TABLE oss_contract (
        id VARCHAR(36) PRIMARY KEY,
        name VARCHAR(200),
        project_id VARCHAR(36),
        code VARCHAR(32),
        customer_id VARCHAR(64),
        amount DECIMAL(10,2),
        contract_type VARCHAR(32),
        status INTEGER,
        create_time DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    conn.commit()
    conn.close()
    print(f"✅ 数据库初始化完成: {db_path}")


def extract_insert_values(sql_content):
    """从INSERT语句中提取值"""
    pattern = r"INSERT INTO `\w+` VALUES \((.+?)\);"
    matches = re.findall(pattern, sql_content, re.DOTALL)
    
    values_list = []
    for match in matches:
        # 处理多行数据，按),(
        rows = re.split(r'\),\s*\(', match)
        for row in rows:
            # 清理首尾括号
            row = row.strip()
            if row.startswith('('):
                row = row[1:]
            if row.endswith(')'):
                row = row[:-1]
            
            # 解析值
            values = parse_values(row)
            if values:
                values_list.append(values)
    
    return values_list


def parse_values(value_string):
    """解析SQL值字符串"""
    values = []
    current = ''
    in_string = False
    string_char = None
    
    i = 0
    while i < len(value_string):
        char = value_string[i]
        
        if char in ("'", '"') and not in_string:
            in_string = True
            string_char = char
            if current.strip():
                values.append(convert_value(current.strip()))
                current = ''
        elif char == string_char and in_string:
            # 检查是否是转义
            if i > 0 and value_string[i-1] == '\\':
                current += char
            else:
                in_string = False
                string_char = None
                values.append(current)
                current = ''
        elif char == ',' and not in_string:
            if current.strip():
                values.append(convert_value(current.strip()))
            elif not in_string:
                values.append(None)
            current = ''
        else:
            current += char
        
        i += 1
    
    if current.strip():
        values.append(convert_value(current.strip()))
    
    return values


def convert_value(val):
    """转换SQL值为Python值"""
    if val is None or val == 'NULL' or val == '':
        return None
    
    # 处理字符串
    if isinstance(val, str):
        val = val.strip()
        if val.upper() == 'NULL':
            return None
        # 去除字符串引号
        if (val.startswith("'") and val.endswith("'")) or \
           (val.startswith('"') and val.endswith('"')):
            val = val[1:-1]
        return val
    
    return val


def parse_datetime(dt_str):
    """解析日期时间字符串"""
    if not dt_str or dt_str == 'NULL':
        return None
    
    dt_str = str(dt_str).strip()
    formats = [
        '%Y-%m-%d %H:%M:%S',
        '%Y-%m-%d %H:%M',
        '%Y-%m-%d',
        '%Y/%m/%d %H:%M:%S',
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(dt_str, fmt)
        except ValueError:
            continue
    
    return None


def import_users_from_sql(sql_file, db_path='work_report.db'):
    """从SQL文件导入用户数据"""
    print(f"📥 正在导入用户数据...")
    
    with open(sql_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取sys_user表的INSERT语句
    pattern = r"INSERT INTO `sys_user` VALUES \((.+?)\);"
    matches = re.findall(pattern, content, re.DOTALL)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    count = 0
    for match in matches:
        rows = re.split(r'\),\s*\(', match)
        for row in rows:
            row = row.strip()
            if row.startswith('('):
                row = row[1:]
            if row.endswith(')'):
                row = row[:-1]
            
            values = parse_values(row)
            if len(values) >= 10:
                try:
                    # 从原始密码和salt创建密码哈希
                    # 注意：这里简化处理，使用username作为默认密码
                    from werkzeug.security import generate_password_hash
                    username = values[1] if values[1] else 'user'
                    password_hash = generate_password_hash('123456')  # 默认密码
                    
                    cursor.execute('''
                        INSERT OR REPLACE INTO sys_user 
                        (id, username, realname, password_hash, salt, email, phone, 
                         org_code, status, work_no, post, create_by, create_time)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        values[0],  # id
                        username,   # username
                        values[2],  # realname
                        password_hash,  # password_hash
                        values[4],  # salt
                        values[8],  # email
                        values[9],  # phone
                        values[10] if len(values) > 10 else None,  # org_code
                        values[11] if len(values) > 11 else 1,     # status
                        values[20] if len(values) > 20 else None,  # work_no
                        values[21] if len(values) > 21 else None,  # post
                        values[23] if len(values) > 23 else None,  # create_by
                        parse_datetime(values[24]) if len(values) > 24 else datetime.now()  # create_time
                    ))
                    count += 1
                except Exception as e:
                    print(f"   ⚠️ 跳过一条用户记录: {e}")
    
    conn.commit()
    conn.close()
    print(f"✅ 导入用户数据完成: {count} 条")


def import_customers_from_sql(sql_file, db_path='work_report.db'):
    """从SQL文件导入客户数据"""
    print(f"📥 正在导入客户数据...")
    
    with open(sql_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    pattern = r"INSERT INTO `oss_customer` VALUES \((.+?)\);"
    matches = re.findall(pattern, content, re.DOTALL)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    count = 0
    for match in matches:
        rows = re.split(r'\),\s*\(', match)
        for row in rows:
            row = row.strip()
            if row.startswith('('):
                row = row[1:]
            if row.endswith(')'):
                row = row[:-1]
            
            values = parse_values(row)
            if len(values) >= 5:
                try:
                    cursor.execute('''
                        INSERT OR REPLACE INTO oss_customer 
                        (id, name, code, category, industry, source, region, 
                         address, business, customer_owner, create_time)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        values[0],  # id
                        values[1],  # name
                        values[2],  # code
                        values[3],  # category
                        values[4],  # industry
                        values[5],  # source
                        values[9],  # region
                        values[6] if len(values) > 6 else None,   # address
                        values[8] if len(values) > 8 else None,   # business
                        values[15] if len(values) > 15 else None, # customer_owner
                        parse_datetime(values[11]) if len(values) > 11 else datetime.now()  # create_time
                    ))
                    count += 1
                except Exception as e:
                    print(f"   ⚠️ 跳过一条客户记录: {e}")
    
    conn.commit()
    conn.close()
    print(f"✅ 导入客户数据完成: {count} 条")


def import_projects_from_sql(sql_file, db_path='work_report.db'):
    """从SQL文件导入项目数据"""
    print(f"📥 正在导入项目数据...")
    
    with open(sql_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 导入预立项
    pattern = r"INSERT INTO `oss_pre_project` VALUES \((.+?)\);"
    matches = re.findall(pattern, content, re.DOTALL)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    count = 0
    for match in matches:
        rows = re.split(r'\),\s*\(', match)
        for row in rows[:50]:  # 限制数量
            row = row.strip()
            if row.startswith('('):
                row = row[1:]
            if row.endswith(')'):
                row = row[:-1]
            
            values = parse_values(row)
            if len(values) >= 5:
                try:
                    cursor.execute('''
                        INSERT OR REPLACE INTO oss_pre_project 
                        (id, name, code, pre_date, customer_id, salesman, 
                         contract_amount, status, is_project, is_contract, create_time)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        values[0],
                        values[1],
                        values[2],
                        parse_datetime(values[3]),
                        values[4],
                        values[19] if len(values) > 19 else None,
                        values[6] if len(values) > 6 else None,
                        values[27] if len(values) > 27 else None,
                        values[42] if len(values) > 42 else 0,
                        values[43] if len(values) > 43 else 0,
                        parse_datetime(values[22]) if len(values) > 22 else datetime.now()
                    ))
                    count += 1
                except Exception as e:
                    pass
    
    conn.commit()
    
    # 导入正式立项
    pattern = r"INSERT INTO `oss_project` VALUES \((.+?)\);"
    matches = re.findall(pattern, content, re.DOTALL)
    
    count2 = 0
    for match in matches:
        rows = re.split(r'\),\s*\(', match)
        for row in rows[:100]:  # 限制数量
            row = row.strip()
            if row.startswith('('):
                row = row[1:]
            if row.endswith(')'):
                row = row[:-1]
            
            values = parse_values(row)
            if len(values) >= 5:
                try:
                    cursor.execute('''
                        INSERT OR REPLACE INTO oss_project 
                        (id, code, name, start_date, end_date, category, 
                         manager, salesman, status, customer, contract_value, 
                         progress, create_time)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        values[0],
                        values[1],
                        values[2],
                        parse_datetime(values[3]),
                        parse_datetime(values[4]),
                        values[5],
                        values[7],
                        values[17],
                        values[8],
                        values[22],
                        values[14],
                        values[25] if len(values) > 25 else 0,
                        parse_datetime(values[12]) if len(values) > 12 else datetime.now()
                    ))
                    count2 += 1
                except Exception as e:
                    pass
    
    conn.commit()
    conn.close()
    print(f"✅ 导入项目数据完成: 预立项{count}条, 正式立项{count2}条")


def generate_sample_workloads(db_path='work_report.db'):
    """生成示例工作量数据"""
    print(f"📥 正在生成示例工作量数据...")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 获取所有项目和用户
    cursor.execute("SELECT id FROM oss_project LIMIT 20")
    projects = [r[0] for r in cursor.fetchall()]
    
    cursor.execute("SELECT id, username FROM sys_user WHERE status = 1 LIMIT 10")
    users = cursor.fetchall()
    
    import random
    from datetime import timedelta
    
    count = 0
    for project_id in projects:
        for user in users:
            for i in range(5):  # 每个用户在每个项目上报5天
                work_date = datetime.now() - timedelta(days=random.randint(1, 30))
                work_hours = random.choice([4, 6, 8, 8, 8])
                
                cursor.execute('''
                    INSERT INTO oss_workload 
                    (id, project_id, work_date, work_hours, work_content, create_by, create_time)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    str(uuid.uuid4()).replace('-', '')[:32],
                    project_id,
                    work_date.date(),
                    work_hours,
                    f"项目开发工作 - {work_hours}小时",
                    user[0],
                    work_date
                ))
                count += 1
    
    conn.commit()
    conn.close()
    print(f"✅ 生成工作量数据完成: {count} 条")


def main():
    """主函数"""
    db_path = 'instance/work_report.db'
    sql_file = '../sql/sys_user.sql'
    main_sql_file = '../sql/onl_oss_train.sql'
    
    # 确保instance目录存在
    os.makedirs('instance', exist_ok=True)
    
    print("=" * 50)
    print("🚀 开始初始化数据库")
    print("=" * 50)
    
    # 初始化数据库
    init_database(db_path)
    
    # 导入用户数据
    if os.path.exists(sql_file):
        import_users_from_sql(sql_file, db_path)
    else:
        print(f"⚠️ 用户SQL文件不存在: {sql_file}")
    
    # 导入其他数据
    if os.path.exists(main_sql_file):
        import_customers_from_sql(main_sql_file, db_path)
        import_projects_from_sql(main_sql_file, db_path)
    else:
        print(f"⚠️ 主SQL文件不存在: {main_sql_file}")
    
    # 生成示例工作量数据
    generate_sample_workloads(db_path)
    
    print("=" * 50)
    print("✅ 数据库初始化完成！")
    print(f"📁 数据库文件: {os.path.abspath(db_path)}")
    print("=" * 50)


if __name__ == '__main__':
    import uuid
    main()
