-- 人脸识别签到系统数据库初始化脚本
SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

USE attendance_db;

-- 用户表（学生/教职工）
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    admin_id INT NULL COMMENT '所属管理员',
    student_id VARCHAR(20) NOT NULL COMMENT '学号/工号',
    name VARCHAR(50) NOT NULL COMMENT '姓名',
    gender ENUM('male', 'female', 'other') DEFAULT 'male' COMMENT '性别',
    department VARCHAR(100) COMMENT '院系/部门',
    class_name VARCHAR(50) COMMENT '班级',
    phone VARCHAR(20) COMMENT '电话',
    email VARCHAR(100) COMMENT '邮箱',
    role ENUM('student', 'teacher', 'admin') DEFAULT 'student' COMMENT '角色',
    face_encoding TEXT COMMENT '人脸特征编码(JSON)',
    face_photo VARCHAR(255) COMMENT '人脸照片路径',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_student_id (student_id),
    INDEX idx_name (name),
    INDEX idx_department (department),
    INDEX idx_admin_id (admin_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户信息表';

-- 课程/事件表
CREATE TABLE IF NOT EXISTS courses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    admin_id INT NULL COMMENT '所属管理员',
    name VARCHAR(100) NOT NULL COMMENT '课程名称',
    code VARCHAR(20) NULL COMMENT '课程代码',
    teacher VARCHAR(50) COMMENT '教师',
    location VARCHAR(100) COMMENT '地点/教室',
    description TEXT COMMENT '描述',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_courses_admin_id (admin_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='课程表';

-- 课程名单表（预设应出席学生）
CREATE TABLE IF NOT EXISTS course_enrollments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    course_id INT NOT NULL COMMENT '课程ID',
    user_id INT NOT NULL COMMENT '学生ID',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_course_user (course_id, user_id),
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_enrollment_course (course_id),
    INDEX idx_enrollment_user (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='课程名单表';

-- 课程时间表
CREATE TABLE IF NOT EXISTS schedules (
    id INT AUTO_INCREMENT PRIMARY KEY,
    admin_id INT NOT NULL COMMENT '所属管理员',
    course_name VARCHAR(100) NOT NULL COMMENT '课程名称',
    course_id INT NULL,
    week_number INT NOT NULL DEFAULT 1 COMMENT '教学周 1~16',
    slot_key VARCHAR(20) NULL COMMENT '固定时段标识',
    weekday INT NOT NULL COMMENT '星期几 0=周一 6=周日',
    start_time VARCHAR(5) NOT NULL COMMENT '开始时间 HH:MM',
    end_time VARCHAR(5) NOT NULL COMMENT '结束时间 HH:MM',
    location VARCHAR(100) NULL COMMENT '上课地点',
    auto_checkin BOOLEAN DEFAULT TRUE COMMENT '是否自动开启签到',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (admin_id) REFERENCES admin_accounts(id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE SET NULL,
    INDEX idx_schedules_admin_id (admin_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='课程时间表';

-- 签到记录表
CREATE TABLE IF NOT EXISTS attendance_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL COMMENT '用户ID',
    course_id INT COMMENT '课程ID（可为空，表示通用签到）',
    check_in_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '签到时间',
    check_out_time TIMESTAMP NULL COMMENT '签退时间',
    status ENUM('present', 'late', 'absent', 'leave') DEFAULT 'present' COMMENT '出勤状态',
    confidence FLOAT COMMENT '人脸识别置信度',
    check_in_method ENUM('face', 'manual', 'card') DEFAULT 'face' COMMENT '签到方式',
    remark VARCHAR(255) COMMENT '备注',
    date DATE GENERATED ALWAYS AS (DATE(check_in_time)) STORED COMMENT '签到日期',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE SET NULL,
    INDEX idx_user_date (user_id, date),
    INDEX idx_course_date (course_id, date),
    INDEX idx_check_in_time (check_in_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='签到记录表';

-- 管理员账户表
CREATE TABLE IF NOT EXISTS admin_accounts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    phone VARCHAR(20) UNIQUE NULL COMMENT '手机号',
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(50),
    is_super_admin BOOLEAN DEFAULT FALSE,
    last_login TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='管理员账户';

-- 插入默认课程
INSERT INTO courses (name, code, teacher, location) VALUES
('计算机组成原理', 'CS301', '张教授', 'A101'),
('操作系统', 'CS302', '李教授', 'B202'),
('数据结构', 'CS201', '王教授', 'C303');

-- 插入默认管理员（密码: admin123）
INSERT INTO admin_accounts (username, password_hash, name, is_super_admin) VALUES
('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LxDDNcxaGOPLe3HPS', '系统管理员', TRUE);

-- 插入示例用户
INSERT INTO users (student_id, name, gender, department, class_name, role) VALUES
('2022001001', '张三', 'male', '计算机学院', '计科2201', 'student'),
('2022001002', '李四', 'male', '计算机学院', '计科2201', 'student'),
('2022001003', '王五', 'female', '计算机学院', '计科2202', 'student');
