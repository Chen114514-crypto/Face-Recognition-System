from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from typing import List, Optional
from datetime import date
from database import get_db
from models import CourseEnrollment, Course, User, AttendanceRecord
from deps import get_current_admin
router = APIRouter(prefix="/api/courses", tags=["课程名单"])
@router.get("/{course_id}/enrollments", summary="获取课程名单")
def list_enrollments(
    course_id: int, 
    teaching_class: str = Query(default="", description="教学班名称"),
    admin=Depends(get_current_admin), 
    db: Session = Depends(get_db)
):
    course = db.query(Course).filter(
        Course.id == course_id, Course.admin_id == admin["admin_id"]
    ).first()
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在")
    enrollments = db.query(CourseEnrollment).options(
        joinedload(CourseEnrollment.user)
    ).filter(
        CourseEnrollment.course_id == course_id,
        CourseEnrollment.teaching_class == teaching_class
    ).all()
    return [
        {
            "enrollment_id": e.id,
            "user_id": e.user_id,
            "name": e.user.name,
            "student_id": e.user.student_id,
            "department": e.user.department,
            "class_name": e.user.class_name,
            "has_face": bool(e.user.face_encoding),
        }
        for e in enrollments
    ]
@router.post("/{course_id}/enrollments", summary="批量添加课程名单")
def add_enrollments(course_id: int, body: dict, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    course = db.query(Course).filter(
        Course.id == course_id, Course.admin_id == admin["admin_id"]
    ).first()
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在")
    user_ids = body.get("user_ids", [])
    teaching_class = body.get("teaching_class", "")
    added = 0
    for uid in user_ids:
        exists = db.query(CourseEnrollment).filter(
            CourseEnrollment.course_id == course_id,
            CourseEnrollment.teaching_class == teaching_class,
            CourseEnrollment.user_id == uid
        ).first()
        if not exists:
            db.add(CourseEnrollment(course_id=course_id, teaching_class=teaching_class, user_id=uid))
            added += 1
    db.commit()
    return {"message": f"已添加 {added} 名学生", "added": added}
@router.delete("/{course_id}/enrollments/{user_id}", summary="从课程名单移除学生")
def remove_enrollment(
    course_id: int, 
    user_id: int, 
    teaching_class: str = Query(default=""),
    admin=Depends(get_current_admin), 
    db: Session = Depends(get_db)
):
    course = db.query(Course).filter(
        Course.id == course_id, Course.admin_id == admin["admin_id"]
    ).first()
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在")
    enrollment = db.query(CourseEnrollment).filter(
        CourseEnrollment.course_id == course_id,
        CourseEnrollment.teaching_class == teaching_class,
        CourseEnrollment.user_id == user_id
    ).first()
    if not enrollment:
        raise HTTPException(status_code=404, detail="该学生不在名单中")
    db.delete(enrollment)
    db.commit()
    return {"message": "已移除"}
@router.get("/{course_id}/attendance-rate", summary="获取课程出勤率")
def course_attendance_rate(
    course_id: int,
    target_date: Optional[date] = None,
    teaching_class: str = Query(default=""),
    admin=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    course = db.query(Course).filter(
        Course.id == course_id, Course.admin_id == admin["admin_id"]
    ).first()
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在")
    check_date = target_date or date.today()
    enrollments = db.query(CourseEnrollment).options(
        joinedload(CourseEnrollment.user)
    ).filter(
        CourseEnrollment.course_id == course_id,
        CourseEnrollment.teaching_class == teaching_class
    ).all()
    enrolled_user_ids = {e.user_id for e in enrollments}
    enrolled_count = len(enrolled_user_ids)
    checked_records = db.query(AttendanceRecord).filter(
        AttendanceRecord.course_id == course_id,
        AttendanceRecord.teaching_class == teaching_class,
        func.date(AttendanceRecord.check_in_time) == check_date,
        AttendanceRecord.user_id.in_(enrolled_user_ids)
    ).all() if enrolled_user_ids else []
    checked_user_ids = {r.user_id for r in checked_records}
    checked_in_count = len(checked_user_ids)
    enrollment_map = {e.user_id: e.user for e in enrollments}
    checked_in_users = [
        {"user_id": uid, "name": enrollment_map[uid].name, "student_id": enrollment_map[uid].student_id}
        for uid in checked_user_ids if uid in enrollment_map
    ]
    absent_users = [
        {"user_id": uid, "name": enrollment_map[uid].name, "student_id": enrollment_map[uid].student_id}
        for uid in enrolled_user_ids if uid not in checked_user_ids
    ]
    return {
        "course_id": course_id,
        "course_name": course.name,
        "date": str(check_date),
        "enrolled_count": enrolled_count,
        "checked_in_count": checked_in_count,
        "attendance_rate": round(checked_in_count / enrolled_count * 100, 1) if enrolled_count > 0 else 0,
        "checked_in_users": checked_in_users,
        "absent_users": absent_users,
    }
