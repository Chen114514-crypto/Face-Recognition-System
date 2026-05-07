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
    admin_id = Column(Integer, ForeignKey("admin_accounts.id", ondelete="SET NULL"), nullable=True, index=True)
    student_id = Column(String(20), nullable=False, index=True)
    name = Column(String(50), nullable=False)
    gender = Column(Enum(GenderEnum), default=GenderEnum.male)
    department = Column(String(100))
    class_name = Column(String(50))
    phone = Column(String(20))
    email = Column(String(100))
    role = Column(Enum(RoleEnum), default=RoleEnum.student)
    face_encoding = Column(Text)
    face_photo = Column(String(255))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    attendance_records = relationship("AttendanceRecord", back_populates="user", cascade="all, delete-orphan")
class Course(Base):
    __tablename__ = "courses"
    id = Column(Integer, primary_key=True, index=True)
    admin_id = Column(Integer, ForeignKey("admin_accounts.id", ondelete="CASCADE"), nullable=True, index=True)
    name = Column(String(100), nullable=False)
    code = Column(String(20), nullable=True)
    teacher = Column(String(50))
    location = Column(String(100))
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    attendance_records = relationship("AttendanceRecord", back_populates="course")
class AttendanceRecord(Base):
    __tablename__ = "attendance_records"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="SET NULL"), nullable=True)
    teaching_class = Column(String(50), nullable=True, default="")
    check_in_time = Column(DateTime(timezone=True), server_default=func.now())
    check_out_time = Column(DateTime(timezone=True), nullable=True)
    status = Column(Enum(AttendanceStatus), default=AttendanceStatus.present)
    confidence = Column(Float)
    check_in_method = Column(Enum(CheckInMethod), default=CheckInMethod.face)
    remark = Column(String(255))
    user = relationship("User", back_populates="attendance_records")
    course = relationship("Course", back_populates="attendance_records")
WEEKDAY_NAMES = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
class Schedule(Base):
    __tablename__ = "schedules"
    id = Column(Integer, primary_key=True, index=True)
    admin_id = Column(Integer, ForeignKey("admin_accounts.id", ondelete="CASCADE"), nullable=False, index=True)
    course_name = Column(String(100), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="SET NULL"), nullable=True)
    teaching_class = Column(String(50), nullable=True, default="")
    week_number = Column(Integer, nullable=False, default=1)
    slot_key = Column(String(20), nullable=True)
    weekday = Column(Integer, nullable=False)
    start_time = Column(String(5), nullable=False)
    end_time = Column(String(5), nullable=False)
    location = Column(String(100), nullable=True)
    auto_checkin = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    course = relationship("Course")
class CourseEnrollment(Base):
    __tablename__ = "course_enrollments"
    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    teaching_class = Column(String(50), nullable=False, default="", index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    course = relationship("Course")
    user = relationship("User")
class AdminAccount(Base):
    __tablename__ = "admin_accounts"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    phone = Column(String(20), unique=True, nullable=True, index=True)
    password_hash = Column(String(255), nullable=False)
    name = Column(String(50))
    is_super_admin = Column(Boolean, default=False)
    last_login = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
