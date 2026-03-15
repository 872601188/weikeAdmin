# Project Overview

This project contains MySQL database export files for an enterprise **Work Reporting System** (报工系统). It serves as a database backup/schema repository for a business management platform used by a consulting/IT services company.

## Database Information

| Property | Value |
|----------|-------|
| **Database Type** | MySQL 5.7.36 |
| **Database Name** | db_work |
| **Character Set** | utf8mb4 / utf8 |
| **Export Tool** | Navicat Premium |
| **Source Host** | Tencent Cloud MySQL (bj-cdb-1dgjxju0.sql.tencentcdb.com:59643) |

## File Structure

```
sql/
├── onl_oss_train.sql    # Main database dump (~26MB, 77,223 lines)
│                        # Contains 41 tables with schema and data
└── sys_user.sql         # User table export (~90KB, 298 lines)
                         # Contains system user accounts
```

## Database Schema

The database contains **42 tables** organized into the following functional modules:

### 1. User Management (用户管理)
| Table | Description |
|-------|-------------|
| `sys_user` | System user accounts with authentication info |

### 2. Training Management (培训管理)
| Table | Description |
|-------|-------------|
| `onl_oss_train` | Training class/course records (课程班期) |
| `oss_train` | Training records |
| `oss_staff_cultivate` | Staff cultivation/development records |

### 3. Project Management (项目管理)
| Table | Description |
|-------|-------------|
| `oss_project` | Main project information |
| `oss_pre_project` | Pre-project/initial project records (预立项) |
| `oss_project_baseline_change` | Project baseline change records |
| `oss_project_collection_amount` | Project collection amounts |
| `oss_project_datum` | Project documentation |
| `oss_project_ending` | Project closure records |
| `oss_project_flow` | Project workflow/approval flow |
| `oss_project_log` | Project activity logs |
| `oss_project_members` | Project member assignments |
| `oss_project_profit` | Project profitability data |
| `oss_project_sales` | Project sales information |
| `oss_project_transfer` | Project transfer records |
| `oss_project_weekly` | Weekly project reports |

### 4. Task Management (任务管理)
| Table | Description |
|-------|-------------|
| `oss_task` | Task records |
| `oss_task_flow` | Task workflow/approval flow |
| `oss_ledger_task` | Ledger tasks (台账任务) |
| `oss_ledger_task_config` | Ledger task configurations |
| `oss_ledger_task_estimate` | Ledger task estimations |
| `oss_ledger_task_record` | Ledger task records |
| `oss_ledger_task_report` | Ledger task reports |

### 5. Pre-sales Resource Management (售前资源管理)
| Table | Description |
|-------|-------------|
| `oss_apply_resources` | Pre-sales resource applications |

### 6. Customer Relationship Management (CRM)
| Table | Description |
|-------|-------------|
| `oss_customer` | Customer information |
| `oss_custom_contact` | Customer contacts |
| `oss_customer_communicate_log` | Customer communication logs |
| `oss_customer_transfer` | Customer transfer records |
| `oss_market_clue` | Marketing leads/clues |
| `oss_market_followup` | Marketing follow-up records |

### 7. Financial Management (财务管理)
| Table | Description |
|-------|-------------|
| `oss_contract` | Contract records |
| `oss_invoice` | Invoice records |
| `oss_invoice_detail` | Invoice line items |
| `oss_cooperation_costs` | Cooperation/partnership costs |
| `oss_workload` | Workload records |

### 8. Calendar & Scheduling (日程管理)
| Table | Description |
|-------|-------------|
| `oss_calendar` | Personal calendars |
| `oss_depart_calendar` | Department calendars |

### 9. Hardware & Asset Management (硬件资产管理)
| Table | Description |
|-------|-------------|
| `oss_device_info` | Device information |
| `oss_hardware_inquiry` | Hardware inquiry records |
| `oss_hardware_inquiry_detail` | Hardware inquiry details |
| `oss_file_manager` | File management records |

## Common Table Fields

Most tables follow a consistent schema pattern with these standard audit fields:

| Field | Type | Description |
|-------|------|-------------|
| `id` | varchar(32/36) | Primary key (UUID format) |
| `create_by` | varchar(50) | Creator username |
| `create_time` | datetime | Creation timestamp |
| `update_by` | varchar(50) | Last updater username |
| `update_time` | datetime | Last update timestamp |
| `sys_org_code` | varchar(64) | Organization/department code |

## Key Business Entities

### User Roles (based on sys_user data)
- **admin** - System administrator
- **root** - Root user (研发主管 - R&D Manager)
- **expert** - Consulting expert (咨询专家)
- **sale** - Sales manager (销售经理)
- Various employees with roles like:
  - 大客户经理 (Key Account Manager)
  - 高级咨询师 (Senior Consultant)
  - 造价审核师 (Cost Auditor)
  - 咨询师 (Consultant)
  - 研发工程师 (R&D Engineer)

### Organization Codes
- `A05` - Consulting/Cost Department
- `A06` - Sales Department
- `A07` - R&D/Technical Department
- `A10` - Innovation/Development Department

## Usage Notes

### Importing the Database

```bash
# Import using MySQL CLI
mysql -u username -p db_name < sql/onl_oss_train.sql
mysql -u username -p db_name < sql/sys_user.sql

# Or using source command in MySQL client
source sql/onl_oss_train.sql;
source sql/sys_user.sql;
```

### Character Set Handling
The SQL files use `utf8` and `utf8mb4` character sets. Ensure your MySQL server supports these encodings.

### Foreign Key Checks
The export files include `SET FOREIGN_KEY_CHECKS = 0;` at the beginning to allow importing tables in any order.

## Security Considerations

⚠️ **IMPORTANT**: This repository contains production database exports with sensitive information:

1. **Password Hashes**: The `sys_user` table contains MD5 password hashes with salt values
2. **Personal Information**: Employee names, emails, phone numbers are present
3. **Business Data**: Customer information, project details, financial data

### Recommended Practices
- Do not commit unencrypted database dumps to public repositories
- Rotate passwords after importing to non-production environments
- Sanitize sensitive data before using for development/testing
- Restrict access to this repository to authorized personnel only

## Development Workflow

Since this is a database backup repository:

1. **Schema Changes**: Modify table structures in the SQL files directly
2. **Data Updates**: Update INSERT statements or add new ones
3. **Version Control**: Track schema evolution through Git commits
4. **Restoration**: Use these files to restore database state

## Technology Stack Context

Based on the table structure and naming conventions, this database likely supports:
- **Backend**: Java Spring Boot (JeecgBoot framework indicators present)
- **Frontend**: Vue.js / Ant Design
- **Workflow**: Activiti or similar workflow engine
- **Integration**: WeCom (企业微信) for approval workflows
- **Deployment**: Tencent Cloud infrastructure

## Contact & Organization

Based on email domains in user data:
- Company: CSBMK (csbmk.com) / MingDeWK (mingdewk.com) / KexinShendu (kexinshendu.com)
- Business: IT consulting, cost auditing, project management services
