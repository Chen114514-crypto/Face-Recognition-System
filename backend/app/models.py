from sqlalchemy import Column, Integer, String, Float, Boolean, Text, Enum, ForeignKey, DateTime, Date
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from database import Base
class GenderEnum(str, enum.Enum):
    male = "male"
    female = "female"
    other = "other"
class RoleEnum(str, enum.Enum):
    student = "student"
    teacher = "teacher"
    admin = "admin"
class AttendanceStatus(str, enum.Enum):
    present = "present"
    late = "late"
    absent = "absent"
    leave = "leave"
class CheckInMethod(str, enum.Enum):
    face = "face"
    manual = "manual"
    card = "card"
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    admin_id = Column(Integer, ForeignKey("admin_accounts.id", ondelete="SET NULL"), nullable=True, index=True, comment="所属管理员")
    student_id = Column(String(20), nullable=False, index=True, comment="学号/工号")
    name = Column(String(50), nullable=False, comment="姓名")
    gender = Column(Enum(GenderEnum), default=GenderEnum.male, comment="性别")
    department = Column(String(100), comment="院系/部门")
    class_name = Column(String(50), comment="班级")
    phone = Column(String(20), comment="电话")
    email = Column(String(100), comment="邮箱")
    role = Column(Enum(RoleEnum), default=RoleEnum.student, comment="角色")
    face_encoding = Column(Text, comment="人脸特征编码JSON")
    face_photo = Column(String(255), comment="照片路径")
    is_active = Column(Boolean, default=True, comment="是否启用")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    attendance_records = relationship("AttendanceRecord", back_populates="user", cascade="all, delete-orphan")
class Course(Base):
    __tablename__ = "courses"
    id = Column(Integer, primary_key=True, index=True)
    admin_id = Column(Integer, ForeignKey("admin_accounts.id", ondelete="CASCADE"), nullable=True, index=True, comment="所属管理员")
    name = Column(String(100), nullable=False, comment="课程名称")
    code = Column(String(20), nullable=True, comment="课程代码")
    teacher = Column(String(50), comment="教师")
    location = Column(String(100), comment="地点")
    description = Column(Text, comment="描述")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    attendance_records = relationship("AttendanceRecord", back_populates="course")
class AttendanceRecord(Base):
    __tablename__ = "attendance_records"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="SET NULL"), nullable=True)
    teaching_class = Column(String(50), nullable=True, default="", comment="教学班名称")
    check_in_time = Column(DateTime(timezone=True), server_default=func.now(), comment="签到时间")
    check_out_time = Column(DateTime(timezone=True), nullable=True, comment="签退时间")
    status = Column(Enum(AttendanceStatus), default=AttendanceStatus.present, comment="出勤状态")
    confidence = Column(Float, comment="识别置信度")
    check_in_method = Column(Enum(CheckInMethod), default=CheckInMethod.face, comment="签到方式")
    remark = Column(String(255), comment="备注")
    user = relationship("User", back_populates="attendance_records")
    course = relationship("Course", back_populates="attendance_records")
WEEKDAY_NAMES = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
class Schedule(Base):
    __tablename__ = "schedules"
    id = Column(Integer, primary_key=True, index=True)
    admin_id = Column(Integer, ForeignKey("admin_accounts.id", ondelete="CASCADE"), nullable=False, index=True)
    course_name = Column(String(100), nullable=False, comment="课程名称")
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="SET NULL"), nullable=True)
    teaching_class = Column(String(50), nullable=True, default="", comment="教学班名称")
    week_number = Column(Integer, nullable=False, default=1, comment="教学周 1~16")
    slot_key = Column(String(20), nullable=True, comment="预设时段标识")
    weekday = Column(Integer, nullable=False, comment="星期几 0=周一 6=周日")
    start_time = Column(String(5), nullable=False, comment="开始时间 HH:MM")
    end_time = Column(String(5), nullable=False, comment="结束时间 HH:MM")
    location = Column(String(100), nullable=True, comment="上课地点")
    auto_checkin = Column(Boolean, default=True, comment="是否在时间段内自动开启签到")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    course = relationship("Course")
class CourseEnrollment(Base):
    __tablename__ = "course_enrollments"
    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    teaching_class = Column(String(50), nullable=False, default="", index=True, comment="教学班名称")
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    course = relationship("Course")
    user = relationship("User")
class AdminAccount(Base):
    __tablename__ = "admin_accounts"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    phone = Column(String(20), unique=True, nullable=True, index=True, comment="手机号")
    password_hash = Column(String(255), nullable=False)
    name = Column(String(50))
    is_super_admin = Column(Boolean, default=False)
    last_login = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
