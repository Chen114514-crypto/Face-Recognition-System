from fastapi import Header, HTTPException
from jose import jwt, JWTError
from config import settings
def get_current_admin(authorization: str = Header(None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="请先登录")
    token = authorization.split(" ", 1)[1]
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        admin_id = payload.get("admin_id")
        if not admin_id:
            raise HTTPException(status_code=401, detail="Token 无效，请重新登录")
        return {
            "admin_id": int(admin_id),
            "username": payload.get("sub", ""),
            "name": payload.get("name", ""),
            "is_super_admin": payload.get("admin", False),
        }
    except JWTError:
        raise HTTPException(status_code=401, detail="登录已过期，请重新登录")
