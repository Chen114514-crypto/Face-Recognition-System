from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional
from database import get_db
from models import User
from schemas import UserCreate, UserUpdate, UserResponse, UserListResponse
from deps import get_current_admin
router = APIRouter(prefix="/api/users", tags=["用户管理"])
@router.get("", response_model=UserListResponse, summary="获取当前管理员的用户列表")
def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: Optional[str] = Query(None),
    department: Optional[str] = None,
    role: Optional[str] = None,
    has_face: Optional[bool] = None,
    admin=Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    query = db.query(User).filter(User.admin_id == admin["admin_id"])
    if keyword:
        query = query.filter(
            or_(User.name.contains(keyword), User.student_id.contains(keyword))
        )
    if department:
        query = query.filter(User.department == department)
    if role:
        query = query.filter(User.role == role)
    if has_face is True:
        query = query.filter(User.face_encoding.isnot(None))
    elif has_face is False:
        query = query.filter(User.face_encoding.is_(None))
    total = query.count()
    users = query.order_by(User.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    items = []
    for u in users:
        resp = UserResponse.model_validate(u)
        resp.has_face = bool(u.face_encoding)
        items.append(resp)
    return UserListResponse(total=total, items=items)
@router.post("", response_model=UserResponse, summary="创建用户")
def create_user(user_in: UserCreate, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    existing = db.query(User).filter(
        User.admin_id == admin["admin_id"],
        User.student_id == user_in.student_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"学号 {user_in.student_id} 已存在")
    user = User(**user_in.model_dump(), admin_id=admin["admin_id"])
    db.add(user)
    db.commit()
    db.refresh(user)
    resp = UserResponse.model_validate(user)
    resp.has_face = bool(user.face_encoding)
    return resp
@router.get("/{user_id}", response_model=UserResponse, summary="获取用户详情")
def get_user(user_id: int, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id, User.admin_id == admin["admin_id"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    resp = UserResponse.model_validate(user)
    resp.has_face = bool(user.face_encoding)
    return resp
@router.put("/{user_id}", response_model=UserResponse, summary="更新用户信息")
def update_user(user_id: int, user_in: UserUpdate, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id, User.admin_id == admin["admin_id"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    for field, value in user_in.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    resp = UserResponse.model_validate(user)
    resp.has_face = bool(user.face_encoding)
    return resp
@router.delete("/{user_id}", summary="删除用户")
def delete_user(user_id: int, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id, User.admin_id == admin["admin_id"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    db.delete(user)
    db.commit()
    return {"message": f"用户 {user.name} 已删除"}
@router.delete("/{user_id}/face", summary="清除用户人脸数据")
def clear_face(user_id: int, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id, User.admin_id == admin["admin_id"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    user.face_encoding = None
    user.face_photo = None
    db.commit()
    return {"message": "人脸数据已清除"}
