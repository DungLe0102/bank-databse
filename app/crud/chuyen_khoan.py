from sqlalchemy.orm import Session
from fastapi import HTTPException
from models import Chuyen_khoan, Tai_khoan
from schemas import ChuyenKhoanBase, ChuyenKhoan, TaiKhoan


def create_chuyen_khoan(db: Session, chuyen_khoan: ChuyenKhoan):
    # Validate input
    if chuyen_khoan.So_tien <= 0:
        raise HTTPException(status_code=400, detail="Số tiền chuyển phải lớn hơn 0")

    # Check if sender and receiver accounts exist
    tai_khoan_gui = db.query(Tai_khoan).filter(Tai_khoan.id == chuyen_khoan.Ma_tk_gui).first()
    tai_khoan_nhan = db.query(Tai_khoan).filter(Tai_khoan.id == chuyen_khoan.Ma_tk_nhan).first()

    if not tai_khoan_gui:
        raise HTTPException(status_code=404, detail="Tài khoản gửi không tồn tại")
    if not tai_khoan_nhan:
        raise HTTPException(status_code=404, detail="Tài khoản nhận không tồn tại")
    if tai_khoan_gui.id == tai_khoan_nhan.id:
        raise HTTPException(status_code=400, detail="Tài khoản gửi và nhận không được trùng nhau")
    if not tai_khoan_gui.Trang_thai or not tai_khoan_nhan.Trang_thai:
        raise HTTPException(status_code=400, detail="Một trong hai tài khoản đang bị khóa")
    if tai_khoan_gui.So_du < chuyen_khoan.So_tien:
        raise HTTPException(status_code=400, detail="Số dư tài khoản gửi không đủ")

    # Create the transfer record
    db_chuyen_khoan = Chuyen_khoan(
        id=chuyen_khoan.id,
        Ma_tk_gui=chuyen_khoan.Ma_tk_gui,
        Ma_tk_nhan=chuyen_khoan.Ma_tk_nhan,
        So_tien=chuyen_khoan.So_tien,
        Thoi_gian=chuyen_khoan.Thoi_gian,
        Ghi_chu=chuyen_khoan.Ghi_chu
    )

    # Update account balances
    tai_khoan_gui.So_du -= chuyen_khoan.So_tien
    tai_khoan_nhan.So_du += chuyen_khoan.So_tien

    # Add transfer record and update accounts in a transaction
    try:
        db.add(db_chuyen_khoan)
        db.commit()
        db.refresh(db_chuyen_khoan)
        db.refresh(tai_khoan_gui)
        db.refresh(tai_khoan_nhan)
        return db_chuyen_khoan
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Lỗi khi thực hiện chuyển khoản: {str(e)}")

def get_chuyen_khoan(db: Session, chuyen_khoan_id: str = None):
    if chuyen_khoan_id:
        db_chuyen_khoan = db.query(Chuyen_khoan).filter(Chuyen_khoan.id == chuyen_khoan_id).first()
    else:
        raise HTTPException(status_code=400, detail="Cần cung cấp ID hoặc tên chuyển khoản")
    if db_chuyen_khoan is None:
        raise HTTPException(status_code=404, detail="Chuyển khoản không tồn tại")
    return db_chuyen_khoan

def get_all_chuyen_khoan(db: Session):
    """
    Lấy danh sách tất cả chuyển khoản.
    """
    return db.query(Chuyen_khoan).order_by(Chuyen_khoan.id).all()

def delete_chuyen_khoan(db: Session, chuyen_khoan_id: str = None, chuyen_khoan_name: str = None):
    """
    Xóa chuyển khoản theo ID hoặc tên.
    """
    if chuyen_khoan_id:
        db_chuyen_khoan = db.query(Chuyen_khoan).filter(Chuyen_khoan.id == chuyen_khoan_id).first()
    else:
        raise HTTPException(status_code=400, detail="Cần cung cấp ID hoặc tên chuyển khoản")
    if db_chuyen_khoan is None:
        raise HTTPException(status_code=404, detail="Chuyển khoản không tồn tại")
    db.delete(db_chuyen_khoan)
    db.commit()
    return {"message": "Chuyển khoản đã được xóa thành công"}

def update_chuyen_khoan(db: Session, chuyen_khoan_id: str, chuyen_khoan: ChuyenKhoanBase):
    db_chuyen_khoan = db.query(Chuyen_khoan).filter(Chuyen_khoan.id == chuyen_khoan_id).first()
    if db_chuyen_khoan is None:
        raise HTTPException(status_code=404, detail="Chuyển khoản không tồn tại")
    for key, value in chuyen_khoan.model_dump().items():
        setattr(db_chuyen_khoan, key, value)
    db.commit()
    db.refresh(db_chuyen_khoan)
    return db_chuyen_khoan
