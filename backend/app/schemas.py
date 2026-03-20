from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime, date
from models import GenderEnum, RoleEnum, AttendanceStatus, CheckInMethod
class UserBase(BaseModel):
    student_id: str = Field(..., min_length=1, max_length=20, description="学号/工号")
    name: str = Field(..., min_length=1, max_length=50, description="姓名")
    gender: GenderEnum = GenderEnum.male
    department: Optional[str] = None
    class_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    role: RoleEnum = RoleEnum.student
class UserCreate(UserBase):
    pass
class UserUpdate(BaseModel):
    name: Optional[str] = None
    gender: Optional[GenderEnum] = None
    department: Optional[str] = None
    class_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    role: Optional[RoleEnum] = None
    is_active: Optional[bool] = None
class UserResponse(UserBase):
    id: int
    is_active: bool
    face_photo: Optional[str] = None
    has_face: bool = False
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True
    @classmethod
    def from_orm_with_face(cls, obj):
        data = cls.model_validate(obj)
        data.has_face = bool(obj.face_encoding)
        return data
class UserListResponse(BaseModel):
    total: int
    items: List[UserResponse]
class CourseBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    code: Optional[str] = None
    teacher: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
class CourseCreate(CourseBase):
    pass
class CourseUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    teacher: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
class CourseResponse(CourseBase):
    id: int
    is_active: bool
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True
class AttendanceCreate(BaseModel):
    user_id: int
    course_id: Optional[int] = None
    teaching_class: str = ""
    status: AttendanceStatus = AttendanceStatus.present
    check_in_method: CheckInMethod = CheckInMethod.manual
    remark: Optional[str] = None
class AttendanceResponse(BaseModel):
    id: int
    user_id: int
    course_id: Optional[int] = None
    teaching_class: str = ""
    check_in_time: datetime
    check_out_time: Optional[datetime] = None
    status: AttendanceStatus
    confidence: Optional[float] = None
    check_in_method: CheckInMethod
    remark: Optional[str] = None
    user_name: Optional[str] = None
    student_id: Optional[str] = None
    course_name: Optional[str] = None
    class Config:
        from_attributes = True
class AttendanceListResponse(BaseModel):
    total: int
    items: List[AttendanceResponse]
class FaceRegisterRequest(BaseModel):
    user_id: int
    image_base64: str = Field(..., description="Base64编码的图片(含data:image前缀)")
class FaceRecognizeRequest(BaseModel):
    image_base64: str = Field(..., description="Base64编码的摄像头帧")
    course_id: Optional[int] = None
    teaching_class: str = ""
class FaceRecognizeResult(BaseModel):
    success: bool
    user_id: Optional[int] = None
    student_id: Optional[str] = None
    name: Optional[str] = None
    confidence: Optional[float] = None
    status: Optional[AttendanceStatus] = None
    message: str
    already_checked_in: bool = False
class DashboardStats(BaseModel):
    total_users: int
    today_checkins: int
    total_courses: int
    recognition_rate: float
class LoginRequest(BaseModel):
    username: str
    password: str
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    name: str
