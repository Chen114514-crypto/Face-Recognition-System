from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from typing import Optional
from datetime import date, datetime
from database import get_db
from models import AttendanceRecord, User, Course, AttendanceStatus
from schemas import AttendanceCreate, AttendanceResponse, AttendanceListResponse
from deps import get_current_admin
router = APIRouter(prefix="/api/attendance", tags=["签到记录"])
def _build_response(record: AttendanceRecord) -> AttendanceResponse:
    resp = AttendanceResponse(
        id=record.id,
        user_id=record.user_id,
        course_id=record.course_id,
        teaching_class=record.teaching_class or "",
        check_in_time=record.check_in_time,
        check_out_time=record.check_out_time,
        status=record.status,
        confidence=record.confidence,
        check_in_method=record.check_in_method,
        remark=record.remark,
        user_name=record.user.name if record.user else None,
        student_id=record.user.student_id if record.user else None,
        course_name=record.course.name if record.course else None,
    )
    return resp
@router.get("", response_model=AttendanceListResponse, summary="获取签到记录列表")
def list_attendance(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user_id: Optional[int] = None,
    course_id: Optional[int] = None,
    teaching_class: Optional[str] = Query(None, description="教学班名称"),
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    status: Optional[str] = None,
    keyword: Optional[str] = Query(None, description="按姓名或学号搜索"),
    admin=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    query = db.query(AttendanceRecord).options(
        joinedload(AttendanceRecord.user),
        joinedload(AttendanceRecord.course)
    ).join(User).filter(User.admin_id == admin["admin_id"])  
    if user_id:
        query = query.filter(AttendanceRecord.user_id == user_id)
    if course_id:
        query = query.filter(AttendanceRecord.course_id == course_id)
    if teaching_class:
        query = query.filter(AttendanceRecord.teaching_class == teaching_class)
    if start_date:
        query = query.filter(func.date(AttendanceRecord.check_in_time) >= start_date)
    if end_date:
        query = query.filter(func.date(AttendanceRecord.check_in_time) <= end_date)
    if status:
        query = query.filter(AttendanceRecord.status == status)
    if keyword:
        query = query.join(User).filter(
            (User.name.contains(keyword)) | (User.student_id.contains(keyword))
        )
    total = query.count()
    records = query.order_by(AttendanceRecord.check_in_time.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return AttendanceListResponse(total=total, items=[_build_response(r) for r in records])
@router.post("", response_model=AttendanceResponse, summary="手动创建签到记录")
def create_attendance(att_in: AttendanceCreate, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == att_in.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    record = AttendanceRecord(**att_in.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    record = db.query(AttendanceRecord).options(
        joinedload(AttendanceRecord.user),
        joinedload(AttendanceRecord.course)
    ).filter(AttendanceRecord.id == record.id).first()
    return _build_response(record)
@router.put("/{record_id}/checkout", response_model=AttendanceResponse, summary="签退")
def checkout(record_id: int, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    record = db.query(AttendanceRecord).options(
        joinedload(AttendanceRecord.user),
        joinedload(AttendanceRecord.course)
    ).filter(AttendanceRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="签到记录不存在")
    if record.check_out_time:
        raise HTTPException(status_code=400, detail="已经签退")
    record.check_out_time = datetime.now()
    db.commit()
    db.refresh(record)
    return _build_response(record)
@router.delete("/{record_id}", summary="删除签到记录")
def delete_attendance(record_id: int, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    record = db.query(AttendanceRecord).filter(AttendanceRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="签到记录不存在")
    db.delete(record)
    db.commit()
    return {"message": "签到记录已删除"}
@router.get("/stats/today", summary="今日签到统计")
def today_stats(admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    today = date.today()
    admin_id = admin["admin_id"]
    total_users = db.query(User).filter(User.admin_id == admin_id, User.is_active == True).count()
    today_count = db.query(func.count(func.distinct(AttendanceRecord.user_id))).join(User).filter(
        User.admin_id == admin_id,
        func.date(AttendanceRecord.check_in_time) == today
    ).scalar() or 0
    late_count = db.query(func.count(func.distinct(AttendanceRecord.user_id))).join(User).filter(
        User.admin_id == admin_id,
        func.date(AttendanceRecord.check_in_time) == today,
        AttendanceRecord.status == AttendanceStatus.late
    ).scalar() or 0
    return {
        "total_users": total_users,
        "today_checkins": today_count,
        "today_late": late_count,
        "attendance_rate": round(today_count / total_users * 100, 1) if total_users > 0 else 0
    }
