from datetime import date
from decimal import Decimal

def calculate_saving_amount(so_tien: float, lai_suat: float, ky_han: int, ngay_mo_so: date, ngay_het_han: date) -> float:
    """
    Tính số tiền cuối kỳ theo lãi đơn.
    - so_tien: Số tiền ban đầu
    - lai_suat: Lãi suất (%/năm)
    - ky_han: Kỳ hạn (tháng, 0 cho tiết kiệm không kỳ hạn)
    - ngay_mo_so: Ngày mở sổ
    - ngay_het_han: Ngày hết hạn
    """
    so_tien_decimal = Decimal(str(so_tien))
    lai_suat_decimal = Decimal(str(lai_suat)) / 100

    if ky_han == 0:  # Tiết kiệm không kỳ hạn
        days = (ngay_het_han - ngay_mo_so).days
        lai = so_tien_decimal * lai_suat_decimal * Decimal(str(days)) / 365
    else:  # Tiết kiệm có kỳ hạn
        lai = so_tien_decimal * lai_suat_decimal * Decimal(str(ky_han)) / 12

    return float(so_tien_decimal + lai)