from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from models import Schedule, WEEKDAY_NAMES, Course
from deps import get_current_admin
from datetime import datetime
from typing import Optional, Tuple
router = APIRouter(prefix="/api/schedules", tags=["课表管理"])
PRESET_SLOTS = {
    "AM1": {"label": "第一节大课", "start_time": "08:30", "end_time": "10:05"},
    "AM2": {"label": "第二节大课", "start_time": "10:20", "end_time": "11:55"},
    "PM1": {"label": "下午第一节", "start_time": "14:30", "end_time": "16:05"},
    "PM2": {"label": "下午第二节", "start_time": "16:20", "end_time": "17:55"},
    "EV1": {"label": "晚课标准", "start_time": "19:30", "end_time": "20:55"},
    "EV2": {"label": "晚课延长", "start_time": "19:30", "end_time": "21:45"},
}
def _resolve_slot_time(data: dict) -> Tuple[str, str]:
    slot_key = data.get("slot_key")
    if slot_key in PRESET_SLOTS:
        slot = PRESET_SLOTS[slot_key]
        return slot["start_time"], slot["end_time"]
    start_time = data.get("start_time")
    end_time = data.get("end_time")
    if not start_time or not end_time:
        raise HTTPException(400, "请填写开始时间和结束时间，或选择预设时段")
    return start_time, end_time
def _resolve_course(data: dict, admin_id: int, db: Session) -> Tuple[Optional[int], str]:
    course_id = data.get("course_id")
    if course_id:
        course = db.query(Course).filter(
            Course.id == int(course_id),
            Course.admin_id == admin_id,
            Course.is_active == True,
        ).first()
        if not course:
            raise HTTPException(404, "课程不存在")
        return course.id, course.name
    return None, data.get("course_name", "未命名课程")
def _to_dict(s: Schedule) -> dict:
    return {
        "id": s.id,
        "course_name": s.course_name,
        "course_id": s.course_id,
        "teaching_class": s.teaching_class or "",
        "week_number": s.week_number,
        "slot_key": s.slot_key,
        "weekday": s.weekday,
        "weekday_name": WEEKDAY_NAMES[s.weekday] if 0 <= s.weekday <= 6 else "",
        "start_time": s.start_time,
        "end_time": s.end_time,
        "location": s.location or "",
        "auto_checkin": s.auto_checkin,
        "is_active": s.is_active,
    }
@router.get("", summary="获取我的全部课表")
def list_schedules(
    week_number: Optional[int] = Query(default=None, ge=1, le=16),
    admin=Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    query = db.query(Schedule).filter(
        Schedule.admin_id == admin["admin_id"],
        Schedule.is_active == True,
    )
    if week_number:
        query = query.filter(Schedule.week_number == week_number)
    rows = query.order_by(Schedule.week_number, Schedule.weekday, Schedule.start_time).all()
    return [_to_dict(r) for r in rows]
@router.get("/current", summary="查询当前时间段是否有课（用于自动签到）")
def get_current_schedule(admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    now = datetime.now()
    weekday = now.weekday()          
    current_time = now.strftime("%H:%M")
    schedule = db.query(Schedule).filter(
        Schedule.admin_id == admin["admin_id"],
        Schedule.weekday == weekday,
        Schedule.week_number == 1,
        Schedule.start_time <= current_time,
        Schedule.end_time >= current_time,
        Schedule.is_active == True,
    ).first()
    if not schedule:
        return {"active": False}
    return {"active": True, **_to_dict(schedule)}
@router.post("", summary="新建课表条目")
def create_schedule(data: dict, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    weekday = data.get("weekday")
    if weekday is None or not (0 <= int(weekday) <= 6):
        raise HTTPException(400, "weekday 须为 0（周一）~ 6（周日）")
    week_number = int(data.get("week_number", 1))
    if not (1 <= week_number <= 16):
        raise HTTPException(400, "week_number 须为 1~16")
    start_time, end_time = _resolve_slot_time(data)
    if start_time >= end_time:
        raise HTTPException(400, "开始时间必须早于结束时间")
    course_id, course_name = _resolve_course(data, admin["admin_id"], db)
    schedule = Schedule(
        admin_id=admin["admin_id"],
        course_name=course_name,
        course_id=course_id,
        teaching_class=data.get("teaching_class", ""),
        week_number=week_number,
        slot_key=data.get("slot_key"),
        weekday=int(weekday),
        start_time=start_time,
        end_time=end_time,
        location=data.get("location", ""),
        auto_checkin=data.get("auto_checkin", True),
    )
    db.add(schedule)
    db.commit()
    db.refresh(schedule)
    return _to_dict(schedule)
@router.put("/{schedule_id}", summary="修改课表条目")
def update_schedule(schedule_id: int, data: dict, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    schedule = db.query(Schedule).filter(
        Schedule.id == schedule_id,
        Schedule.admin_id == admin["admin_id"],
    ).first()
    if not schedule:
        raise HTTPException(404, "课表条目不存在")
    if "course_id" in data or "course_name" in data:
        course_id, course_name = _resolve_course(data, admin["admin_id"], db)
        schedule.course_id = course_id
        schedule.course_name = course_name
    for field in ["week_number", "slot_key", "weekday", "start_time", "end_time", "location", "auto_checkin", "teaching_class"]:
        if field in data and data[field] is not None:
            setattr(schedule, field, data[field])
    if schedule.start_time >= schedule.end_time:
        raise HTTPException(400, "开始时间必须早于结束时间")
    db.commit()
    db.refresh(schedule)
    return _to_dict(schedule)
@router.post("/upsert", summary="按周+星期+时段创建/更新课表格子")
def upsert_schedule(data: dict, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    week_number = int(data.get("week_number", 1))
    weekday = int(data.get("weekday", -1))
    slot_key = data.get("slot_key")
    if not (1 <= week_number <= 16):
        raise HTTPException(400, "week_number 须为 1~16")
    if not (0 <= weekday <= 6):
        raise HTTPException(400, "weekday 须为 0~6")
    if slot_key not in PRESET_SLOTS:
        raise HTTPException(400, "slot_key 不合法")
    exists = db.query(Schedule).filter(
        Schedule.admin_id == admin["admin_id"],
        Schedule.week_number == week_number,
        Schedule.weekday == weekday,
        Schedule.slot_key == slot_key,
        Schedule.is_active == True,
    ).first()
    course_id = data.get("course_id")
    if not course_id:
        if exists:
            exists.is_active = False
            db.commit()
        return {"message": "已清空该时段"}
    course_id, course_name = _resolve_course(data, admin["admin_id"], db)
    slot = PRESET_SLOTS[slot_key]
    if exists:
        exists.course_id = course_id
        exists.course_name = course_name
        exists.teaching_class = data.get("teaching_class", "")
        exists.location = data.get("location", "")
        exists.auto_checkin = data.get("auto_checkin", True)
        exists.start_time = slot["start_time"]
        exists.end_time = slot["end_time"]
        db.commit()
        db.refresh(exists)
        return _to_dict(exists)
    row = Schedule(
        admin_id=admin["admin_id"],
        course_id=course_id,
        course_name=course_name,
        teaching_class=data.get("teaching_class", ""),
        week_number=week_number,
        weekday=weekday,
        slot_key=slot_key,
        start_time=slot["start_time"],
        end_time=slot["end_time"],
        location=data.get("location", ""),
        auto_checkin=data.get("auto_checkin", True),
        is_active=True,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return _to_dict(row)
@router.post("/batch-set", summary="将某周的课表批量应用到周区间")
def batch_set_schedule(data: dict, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    week_start = int(data.get("week_start", 1))
    week_end = int(data.get("week_end", 1))
    source_week = int(data.get("source_week", week_start))
    entries = data.get("entries", [])
    if not (1 <= week_start <= week_end <= 16):
        raise HTTPException(400, "周区间须在 1~16 且开始周不大于结束周")
    if not (1 <= source_week <= 16):
        raise HTTPException(400, "source_week 须为 1~16")
    keys = {(int(e["weekday"]), e["slot_key"]) for e in entries if e.get("course_id") and e.get("slot_key") in PRESET_SLOTS}
    for week in range(week_start, week_end + 1):
        if not keys:
            continue
        for weekday, slot_key in keys:
            old = db.query(Schedule).filter(
                Schedule.admin_id == admin["admin_id"],
                Schedule.week_number == week,
                Schedule.weekday == weekday,
                Schedule.slot_key == slot_key,
                Schedule.is_active == True,
            ).first()
            if old:
                old.is_active = False
    for week in range(week_start, week_end + 1):
        for e in entries:
            course_id = e.get("course_id")
            slot_key = e.get("slot_key")
            if not course_id or slot_key not in PRESET_SLOTS:
                continue
            course_id, course_name = _resolve_course({"course_id": course_id}, admin["admin_id"], db)
            slot = PRESET_SLOTS[slot_key]
            db.add(Schedule(
                admin_id=admin["admin_id"],
                course_id=course_id,
                course_name=course_name,
                teaching_class=e.get("teaching_class", ""),
                week_number=week,
                weekday=int(e["weekday"]),
                slot_key=slot_key,
                start_time=slot["start_time"],
                end_time=slot["end_time"],
                location=e.get("location", ""),
                auto_checkin=e.get("auto_checkin", True),
                is_active=True,
            ))
    db.commit()
    return {"message": f"已应用到第 {week_start}~{week_end} 周"}
@router.get("/preset-slots", summary="获取学校固定时段")
def get_preset_slots():
    return PRESET_SLOTS
@router.delete("/{schedule_id}", summary="删除课表条目")
def delete_schedule(schedule_id: int, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    schedule = db.query(Schedule).filter(
        Schedule.id == schedule_id,
        Schedule.admin_id == admin["admin_id"],
    ).first()
    if not schedule:
        raise HTTPException(404, "课表条目不存在")
    schedule.is_active = False
    db.commit()
    return {"message": "已删除"}
