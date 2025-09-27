from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy.orm import Session
from datetime import date
from database import SessionLocal
from models import So_tiet_kiem, Loai_tiet_kiem
from helper import calculate_saving_amount
import logging
from dependencies import get_db
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


scheduler = AsyncIOScheduler()
# Hàm tính toán số tiền tiết kiệm mới
@scheduler.scheduled_job("interval", days=1)  # Chạy hàng ngày
async def update_saving_amounts():
    db: Session = next(get_db())
    try:
        # Lấy tất cả sổ tiết kiệm đã đến hạn
        today = date.today()
        savings = db.query(So_tiet_kiem).filter(So_tiet_kiem.Ngay_het_han == today).all()

        for saving in savings:
            # Lấy thông tin loại tiết kiệm
            loai_tiet_kiem = db.query(Loai_tiet_kiem).filter(Loai_tiet_kiem.id == saving.Ma_loai_tiet_kiem).first()
            if loai_tiet_kiem:
                # Tính số tiền mới
                new_amount = calculate_saving_amount(
                    so_tien=saving.So_tien,
                    lai_suat=loai_tiet_kiem.Lai_suat,
                    ky_han=loai_tiet_kiem.Ky_han,
                    ngay_mo_so=saving.Ngay_mo_so,
                    ngay_het_han=saving.Ngay_het_han
                )
                # Cập nhật số tiền
                logger.info(f"Cập nhật sổ tiết kiệm {saving.id}: {saving.So_tien} -> {new_amount}")
                saving.So_tien = new_amount
                db.commit()
            else:
                logger.warning(f"Không tìm thấy loại tiết kiệm cho sổ {saving.id}")
    except Exception as e:
        logger.error(f"Lỗi khi cập nhật sổ tiết kiệm: {str(e)}")
    finally:
        db.close()

def start_scheduler():
    scheduler.start()