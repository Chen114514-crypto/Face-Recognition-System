import logging, uuid, io, base64, random
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from datetime import datetime, timedelta
from database import Base, engine
from sqlalchemy import inspect, text
from config import settings
from routers import users, attendance, face, courses, schedules, enrollments
from models import AdminAccount
from sqlalchemy.orm import Session
from database import SessionLocal
from passlib.context import CryptContext
from jose import jwt
import redis as _redis
_redis_client = _redis.from_url(
    os.getenv("REDIS_URL", "redis://redis:6379/0"),
    decode_responses=True
)
SECRET_KEY = settings.SECRET_KEY
ALGORITHM = "HS256"
def _create_token(admin_id: int, username: str, name: str, is_super_admin: bool) -> str:
    expire = datetime.utcnow() + timedelta(hours=24)
    return jwt.encode(
        {"sub": username, "name": name, "admin": is_super_admin,
         "admin_id": admin_id, "exp": expire},
        SECRET_KEY, algorithm=ALGORITHM
    )
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("===== 人脸识别签到系统启动 =====")
    Base.metadata.create_all(bind=engine)
    logger.info("数据库表初始化完成")
    _ensure_schedule_columns()
    os.makedirs(settings.FACE_PHOTO_DIR, exist_ok=True)
    db: Session = SessionLocal()
    try:
        admin = db.query(AdminAccount).filter(AdminAccount.username == "admin").first()
        if not admin:
            admin = AdminAccount(
                username="admin",
                password_hash=pwd_context.hash("admin123"),
                name="系统管理员",
                is_super_admin=True,
            )
            db.add(admin)
            db.commit()
            logger.info("默认管理员账户已创建 (admin/admin123)")
    finally:
        db.close()
    logger.info(f"人脸识别进程池工作数: {settings.WORKERS}")
    logger.info("服务启动成功，访问 http://localhost:8000/docs 查看API文档")
    yield
    logger.info("===== 服务关闭 =====")
def _ensure_schedule_columns():
    inspector = inspect(engine)
    try:
        s_cols = {c["name"] for c in inspector.get_columns("schedules")}
        with engine.begin() as conn:
            if "week_number" not in s_cols:
                conn.execute(text("ALTER TABLE schedules ADD COLUMN week_number INT NOT NULL DEFAULT 1"))
            if "slot_key" not in s_cols:
                conn.execute(text("ALTER TABLE schedules ADD COLUMN slot_key VARCHAR(20) NULL"))
            if "teaching_class" not in s_cols:
                conn.execute(text("ALTER TABLE schedules ADD COLUMN teaching_class VARCHAR(50) DEFAULT ''"))
    except Exception as e:
        logger.error(f"Migration error on schedules: {e}")
    try:
        e_cols = {c["name"] for c in inspector.get_columns("course_enrollments")}
        with engine.begin() as conn:
            if "teaching_class" not in e_cols:
                conn.execute(text("ALTER TABLE course_enrollments ADD COLUMN teaching_class VARCHAR(50) NOT NULL DEFAULT ''"))
    except Exception as e:
        logger.error(f"Migration error on course_enrollments: {e}")
    try:
        a_cols = {c["name"] for c in inspector.get_columns("attendance_records")}
        with engine.begin() as conn:
            if "teaching_class" not in a_cols:
                conn.execute(text("ALTER TABLE attendance_records ADD COLUMN teaching_class VARCHAR(50) DEFAULT ''"))
    except Exception as e:
        logger.error(f"Migration error on attendance_records: {e}")
app = FastAPI(
    title="人脸识别签到系统",
    description="基于人脸识别的门禁签到系统 API",
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(users.router)
app.include_router(attendance.router)
app.include_router(face.router)
app.include_router(courses.router)
app.include_router(schedules.router)
app.include_router(enrollments.router)
@app.get("/", summary="健康检查")
def root():
    return {
        "service": "人脸识别签到系统",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }
@app.get("/api/stats", summary="获取当前管理员的统计数据")
def get_stats(authorization: str = Header(None)):
    from database import SessionLocal
    from models import User, AttendanceRecord
    from sqlalchemy import func
    from datetime import date
    from deps import get_current_admin
    from fastapi import Request
    admin_info = get_current_admin(authorization)
    admin_id = admin_info["admin_id"]
    db = SessionLocal()
    try:
        total_users = db.query(User).filter(
            User.admin_id == admin_id, User.is_active == True
        ).count()
        face_registered = db.query(User).filter(
            User.admin_id == admin_id,
            User.face_encoding.isnot(None), User.is_active == True
        ).count()
        today = date.today()
        today_checkins = db.query(func.count(func.distinct(AttendanceRecord.user_id))).join(User).filter(
            User.admin_id == admin_id,
            func.date(AttendanceRecord.check_in_time) == today
        ).scalar() or 0
        total_checkins = db.query(AttendanceRecord).join(User).filter(
            User.admin_id == admin_id
        ).count()
        return {
            "total_users": total_users,
            "face_registered": face_registered,
            "today_checkins": today_checkins,
            "total_checkins": total_checkins,
            "registration_rate": round(face_registered / total_users * 100, 1) if total_users > 0 else 0,
        }
    finally:
        db.close()
@app.get("/api/auth/captcha", summary="获取图形验证码")
def get_captcha():
    from captcha.image import ImageCaptcha
    chars = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
    code = ''.join(random.choices(chars, k=4))
    captcha_key = str(uuid.uuid4())
    _redis_client.setex(f"captcha:{captcha_key}", 300, code)   
    image = ImageCaptcha(width=150, height=50)
    buf = io.BytesIO()
    image.write(code, buf)
    img_b64 = base64.b64encode(buf.getvalue()).decode()
    return {
        "captcha_key": captcha_key,
        "captcha_image": f"data:image/png;base64,{img_b64}"
    }
def _verify_captcha(captcha_key: str, captcha_code: str):
    stored = _redis_client.get(f"captcha:{captcha_key}")
    if not stored or stored.upper() != captcha_code.strip().upper():
        raise HTTPException(status_code=400, detail="验证码错误或已过期，请刷新重试")
    _redis_client.delete(f"captcha:{captcha_key}")
def _find_admin(db, identifier: str):
    if identifier.isdigit() and len(identifier) == 11 and identifier.startswith('1'):
        return db.query(AdminAccount).filter(AdminAccount.phone == identifier).first()
    return db.query(AdminAccount).filter(AdminAccount.username == identifier).first()
@app.post("/api/auth/login", summary="管理员登录（用户名/手机号 + 密码）")
def login(request: dict):
    _verify_captcha(request.get("captcha_key", ""), request.get("captcha_code", ""))
    db = SessionLocal()
    try:
        identifier = request.get("identifier", "").strip()   
        password = request.get("password", "")
        admin = _find_admin(db, identifier)
        if not admin or not pwd_context.verify(password, admin.password_hash):
            raise HTTPException(status_code=401, detail="账号或密码错误")
        admin.last_login = datetime.now()
        db.commit()
        token = _create_token(admin.id, admin.username, admin.name, admin.is_super_admin)
        return {
            "success": True,
            "name": admin.name,
            "username": admin.username,
            "phone": admin.phone,
            "is_super_admin": admin.is_super_admin,
            "token": token,
        }
    finally:
        db.close()
@app.post("/api/auth/register", summary="注册管理员账号（手机号 + 密码）")
def register(request: dict):
    _verify_captcha(request.get("captcha_key", ""), request.get("captcha_code", ""))
    phone = request.get("phone", "").strip()
    username = request.get("username", "").strip()
    password = request.get("password", "")
    name = request.get("name", "").strip()
    if not phone or not phone.isdigit() or len(phone) != 11 or not phone.startswith('1'):
        raise HTTPException(status_code=400, detail="请输入有效的11位手机号")
    if not password or len(password) < 6:
        raise HTTPException(status_code=400, detail="密码至少需要6位")
    if not username:
        username = phone
    db = SessionLocal()
    try:
        if db.query(AdminAccount).filter(AdminAccount.phone == phone).first():
            raise HTTPException(status_code=400, detail="该手机号已注册")
        if db.query(AdminAccount).filter(AdminAccount.username == username).first():
            raise HTTPException(status_code=400, detail="用户名已存在，请换一个")
        account = AdminAccount(
            username=username,
            phone=phone,
            password_hash=pwd_context.hash(password),
            name=name or username,
            is_super_admin=False,
        )
        db.add(account)
        db.commit()
        return {"success": True, "message": "注册成功，请使用手机号登录"}
    finally:
        db.close()

@app.get("/api/auth/me", summary="获取当前登录管理员信息")
def get_me(authorization: str = Header(None)):
    from database import SessionLocal
    from deps import get_current_admin
    admin_info = get_current_admin(authorization)
    db = SessionLocal()
    try:
        admin = db.query(AdminAccount).filter(AdminAccount.id == admin_info["admin_id"]).first()
        if not admin:
            raise HTTPException(status_code=404, detail="管理员不存在")
        return {
            "id": admin.id,
            "username": admin.username,
            "name": admin.name,
            "phone": admin.phone,
            "is_super_admin": admin.is_super_admin,
            "created_at": admin.created_at,
            "last_login": admin.last_login
        }
    finally:
        db.close()

@app.put("/api/auth/me", summary="修改个人信息")
def update_me(request: dict, authorization: str = Header(None)):
    from database import SessionLocal
    from deps import get_current_admin
    admin_info = get_current_admin(authorization)
    db = SessionLocal()
    try:
        admin = db.query(AdminAccount).filter(AdminAccount.id == admin_info["admin_id"]).first()
        if not admin:
            raise HTTPException(status_code=404, detail="管理员不存在")
        
        name = request.get("name", "").strip()
        phone = request.get("phone", "").strip()
        
        if not name:
            raise HTTPException(status_code=400, detail="姓名不能为空")
        
        if phone and phone != admin.phone:
            if db.query(AdminAccount).filter(AdminAccount.phone == phone).first():
                raise HTTPException(status_code=400, detail="该手机号已被其他账号使用")
            admin.phone = phone
            
        admin.name = name
        db.commit()
        return {"success": True, "message": "个人资料已更新"}
    finally:
        db.close()

@app.put("/api/auth/password", summary="修改密码")
def update_password(request: dict, authorization: str = Header(None)):
    from database import SessionLocal
    from deps import get_current_admin
    admin_info = get_current_admin(authorization)
    db = SessionLocal()
    try:
        admin = db.query(AdminAccount).filter(AdminAccount.id == admin_info["admin_id"]).first()
        if not admin:
            raise HTTPException(status_code=404, detail="管理员不存在")
            
        old_password = request.get("old_password", "")
        new_password = request.get("new_password", "")
        
        if not pwd_context.verify(old_password, admin.password_hash):
            raise HTTPException(status_code=400, detail="原密码错误")
            
        if len(new_password) < 6:
            raise HTTPException(status_code=400, detail="新密码至少需要6位")
            
        admin.password_hash = pwd_context.hash(new_password)
        db.commit()
        return {"success": True, "message": "密码修改成功，请重新登录"}
    finally:
        db.close()
