-- ==========================================
-- User CRUD 验证 SQL 脚本
-- 在 SQLite 数据库上执行验证
-- ==========================================

-- 1. 查看用户表结构
PRAGMA table_info(sys_user);

-- 2. 查看当前用户列表（READ测试）
SELECT id, username, realname, email, status, create_time 
FROM sys_user 
LIMIT 10;

-- 3. 创建测试用户（CREATE测试）
INSERT INTO sys_user (id, username, realname, email, phone, org_code, status, create_time)
VALUES ('test001', 'test_crud', 'CRUD测试用户', 'test@example.com', '13800138000', 'A07', 1, datetime('now'));

-- 4. 验证创建成功
SELECT * FROM sys_user WHERE username = 'test_crud';

-- 5. 更新测试用户（UPDATE测试）
UPDATE sys_user 
SET realname = 'CRUD测试用户-已更新', 
    email = 'updated@example.com',
    update_time = datetime('now')
WHERE username = 'test_crud';

-- 6. 验证更新成功
SELECT id, username, realname, email, update_time 
FROM sys_user 
WHERE username = 'test_crud';

-- 7. 软删除测试用户（DELETE测试）
UPDATE sys_user SET status = 0 WHERE username = 'test_crud';

-- 8. 验证删除（状态变为0）
SELECT id, username, realname, status 
FROM sys_user 
WHERE username = 'test_crud';

-- 9. 清理测试数据
DELETE FROM sys_user WHERE username = 'test_crud';

-- 10. 验证清理
SELECT COUNT(*) as count FROM sys_user WHERE username = 'test_crud';
