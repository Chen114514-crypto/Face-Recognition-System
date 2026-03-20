from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Course
from schemas import CourseCreate, CourseUpdate, CourseResponse
from deps import get_current_admin
from typing import List
router = APIRouter(prefix="/api/courses", tags=["课程管理"])
@router.get("", response_model=List[CourseResponse], summary="获取当前管理员的课程列表")
def list_courses(admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    return db.query(Course).filter(
        Course.admin_id == admin["admin_id"], Course.is_active == True
    ).all()
@router.post("", response_model=CourseResponse, summary="创建课程")
def create_course(course_in: CourseCreate, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    course = Course(**course_in.model_dump(), admin_id=admin["admin_id"])
    db.add(course)
    db.commit()
    db.refresh(course)
    return course
@router.put("/{course_id}", response_model=CourseResponse, summary="更新课程")
def update_course(course_id: int, course_in: CourseUpdate, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    course = db.query(Course).filter(
        Course.id == course_id, Course.admin_id == admin["admin_id"]
    ).first()
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在")
    for field, value in course_in.model_dump(exclude_unset=True).items():
        setattr(course, field, value)
    db.commit()
    db.refresh(course)
    return course
@router.delete("/{course_id}", summary="删除课程")
def delete_course(course_id: int, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    course = db.query(Course).filter(
        Course.id == course_id, Course.admin_id == admin["admin_id"]
    ).first()
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在")
    course.is_active = False
    db.commit()
    return {"message": f"课程 {course.name} 已删除"}
