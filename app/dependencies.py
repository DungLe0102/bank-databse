from database import SessionLocal
from contextlib import contextmanager

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
import logging
from fastapi import Request, HTTPException, Depends
from sqlalchemy.orm import Session
import models
import crud
from typing import Optional
import json
# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

async def check_user_role(
    request: Request,
    nhan_vien_id: Optional[str] = None,
    db: Session = Depends(get_db)
) -> models.Nhan_vien:
    # Try to get nhan_vien_id from query parameter
    if nhan_vien_id is None:
        # For POST/PUT requests, try to get nhan_vien_id from body
        if request.method in ["POST", "PUT"]:
            try:
                body = await request.json()
                nhan_vien_id = body.get("nhan_vien_id")
            except json.JSONDecodeError:
                logger.error("Invalid JSON body")
                raise HTTPException(status_code=400, detail="Invalid request body")
    
    if not nhan_vien_id:
        logger.error("No nhan_vien_id provided in query parameter or body")
        raise HTTPException(status_code=401, detail="Chưa đăng nhập hoặc thiếu nhan_vien_id")
    
    # Fetch user from database
    user = crud.get_nhan_vien(db, nhan_vien_id=nhan_vien_id)
    if not user:
        logger.error(f"User not found for nhan_vien_id: {nhan_vien_id}")
        raise HTTPException(status_code=404, detail="Không tìm thấy người dùng")
    
    logger.debug(f"User found: {user.id}, Ma_chuc_vu: {user.Ma_chuc_vu}")
    
    # Check if user has privileged role
    privileged_roles = ["CV001", "CV006", "CV011"]
    if user.Ma_chuc_vu not in privileged_roles:
        # Define allowed routes for non-privileged users
        allowed_prefixes = [
            "/chi-nhanh",
            "/so-tiet-kiem",
            "/khach-hang",
            "/loai-tai-khoan",
            "/loai-tiet-kiem",
            "/thao-tac",
            "/thao-tac-stk",
            "/thao-tac-tk",
            "/loai-tien-te"
        ]
        # Check if the requested path is allowed
        requested_path = request.url.path
        logger.debug(f"Requested path: {requested_path}")
        if not any(requested_path.startswith(prefix) for prefix in allowed_prefixes):
            logger.warning(f"Access denied for user {nhan_vien_id} to path {requested_path}")
            raise HTTPException(status_code=403, detail="Không có quyền truy cập route này")
    
    return user