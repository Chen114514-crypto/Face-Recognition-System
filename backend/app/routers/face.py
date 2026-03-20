import json
import os
import logging
from datetime import datetime, date
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from models import User, AttendanceRecord, AttendanceStatus, CheckInMethod
from schemas import FaceRegisterRequest, FaceRecognizeRequest, FaceRecognizeResult
from config import settings
from deps import get_current_admin
from utils.face_utils import (
    decode_base64_image,
    extract_face_encoding,
    save_face_photo,
    recognize_face_async,
)
logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/face", tags=["人脸识别"])
@router.post("/register", summary="注册/更新用户人脸")
async def register_face(request: FaceRegisterRequest, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    user = db.query(User).filter(
        User.id == request.user_id, User.admin_id == admin["admin_id"]
    ).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    try:
        image = decode_base64_image(request.image_base64)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"图片格式错误: {str(e)}")
    encoding, message = extract_face_encoding(image)
    if encoding is None:
        raise HTTPException(status_code=422, detail=message)
    photo_filename = f"user_{user.id}_{user.student_id}.jpg"
    try:
        save_face_photo(request.image_base64, photo_filename, settings.FACE_PHOTO_DIR)
        user.face_photo = photo_filename
    except Exception as e:
        logger.warning(f"保存照片失败: {e}")
    user.face_encoding = json.dumps(encoding)
    db.commit()
    return {
        "success": True,
        "message": f"用户 {user.name} 的人脸注册成功",
        "user_id": user.id,
        "student_id": user.student_id,
    }
@router.post("/recognize", response_model=FaceRecognizeResult, summary="人脸识别签到")
async def recognize_and_checkin(request: FaceRecognizeRequest, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    users_with_face = db.query(User).filter(
        User.admin_id == admin["admin_id"],
        User.face_encoding.isnot(None),
        User.is_active == True
    ).all()
    if not users_with_face:
        return FaceRecognizeResult(
            success=False,
            message="系统中暂无已注册人脸，请先注册",
        )
    known_data = []
    for u in users_with_face:
        try:
            encoding = json.loads(u.face_encoding)
            known_data.append((u.id, u.student_id, u.name, encoding))
        except Exception:
            continue
    result = await recognize_face_async(
        request.image_base64,
        known_data,
        threshold=settings.FACE_TOLERANCE,
        workers=settings.WORKERS,
    )
    if not result:
        return FaceRecognizeResult(
            success=False,
            message="未识别到已注册人员，请调整角度后重试",
        )
    user_id = result["user_id"]
    confidence = result["confidence"]
    today = date.today()
    existing = db.query(AttendanceRecord).filter(
        AttendanceRecord.user_id == user_id,
        func.date(AttendanceRecord.check_in_time) == today,
        AttendanceRecord.course_id == request.course_id,
        AttendanceRecord.teaching_class == request.teaching_class,
    ).first()
    if existing:
        return FaceRecognizeResult(
            success=True,
            user_id=user_id,
            student_id=result["student_id"],
            name=result["name"],
            confidence=confidence,
            status=existing.status,
            message=f"您今日已签到（{existing.check_in_time.strftime('%H:%M:%S')}）",
            already_checked_in=True,
        )
    status = AttendanceStatus.present
    if datetime.now().minute > settings.LATE_THRESHOLD_MINUTES:
        pass
    record = AttendanceRecord(
        user_id=user_id,
        course_id=request.course_id,
        teaching_class=request.teaching_class,
        status=status,
        confidence=confidence,
        check_in_method=CheckInMethod.face,
    )
    db.add(record)
    db.commit()
    logger.info(f"签到成功: {result['name']} ({result['student_id']}) 置信度={confidence:.2%}")
    return FaceRecognizeResult(
        success=True,
        user_id=user_id,
        student_id=result["student_id"],
        name=result["name"],
        confidence=confidence,
        status=status,
        message=f"签到成功！欢迎 {result['name']}，置信度 {confidence:.1%}",
        already_checked_in=False,
    )
@router.get("/photo/{user_id}", summary="获取用户人脸照片")
async def get_face_photo(user_id: int, db: Session = Depends(get_db)):
    from fastapi.responses import FileResponse
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.face_photo:
        raise HTTPException(status_code=404, detail="照片不存在")
    photo_path = os.path.join(settings.FACE_PHOTO_DIR, user.face_photo)
    if not os.path.exists(photo_path):
        raise HTTPException(status_code=404, detail="照片文件不存在")
    return FileResponse(photo_path, media_type="image/jpeg")
