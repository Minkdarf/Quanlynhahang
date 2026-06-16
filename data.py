# ╔══════════════════════════════════════════╗
# ║  data.py — Dữ liệu nhà hàng (trung tâm) ║
# ╚══════════════════════════════════════════╝

from datetime import datetime, timedelta
import random

# ─── THỰC ĐƠN ────────────────────────────────
MENU_ITEMS = {
    "Khai vị": [
        {"name": "Gỏi cuốn tôm thịt",   "price": 65000,  "emoji": "🥗"},
        {"name": "Chả giò hải sản",      "price": 75000,  "emoji": "🍤"},
        {"name": "Súp cua bắp",          "price": 55000,  "emoji": "🍲"},
        {"name": "Tôm hấp bia",          "price": 120000, "emoji": "🦐"},
        {"name": "Mực chiên giòn",       "price": 95000,  "emoji": "🦑"},
    ],
    "Món chính": [
        {"name": "Bò lúc lắc",           "price": 185000, "emoji": "🥩"},
        {"name": "Cá hồi áp chảo",       "price": 220000, "emoji": "🐟"},
        {"name": "Gà nướng muối ớt",     "price": 155000, "emoji": "🍗"},
        {"name": "Lẩu thái hải sản",     "price": 350000, "emoji": "🫕"},
        {"name": "Sườn bò nướng BBQ",    "price": 280000, "emoji": "🍖"},
        {"name": "Mực hấp gừng hành",    "price": 195000, "emoji": "🦑"},
        {"name": "Cua rang me",          "price": 320000, "emoji": "🦀"},
    ],
    "Cơm & Mì": [
        {"name": "Cơm chiên dương châu", "price": 75000,  "emoji": "🍚"},
        {"name": "Cơm chiên hải sản",    "price": 95000,  "emoji": "🍛"},
        {"name": "Mì xào bò",            "price": 85000,  "emoji": "🍜"},
        {"name": "Phở bò tái",           "price": 70000,  "emoji": "🍜"},
        {"name": "Bún bò Huế",           "price": 65000,  "emoji": "🍜"},
    ],
    "Đồ uống": [
        {"name": "Bia Tiger 330ml",      "price": 35000,  "emoji": "🍺"},
        {"name": "Nước ngọt Pepsi",      "price": 25000,  "emoji": "🥤"},
        {"name": "Nước ép cam",          "price": 45000,  "emoji": "🍊"},
        {"name": "Trà đào cam sả",       "price": 55000,  "emoji": "🍵"},
        {"name": "Rượu vang đỏ (ly)",    "price": 95000,  "emoji": "🍷"},
        {"name": "Cocktail Mojito",      "price": 85000,  "emoji": "🍹"},
    ],
    "Tráng miệng": [
        {"name": "Bánh flan caramel",    "price": 35000,  "emoji": "🍮"},
        {"name": "Kem dừa",              "price": 45000,  "emoji": "🍨"},
        {"name": "Chè khúc bạch",        "price": 55000,  "emoji": "🍡"},
        {"name": "Bánh tiramisu",        "price": 75000,  "emoji": "🎂"},
    ],
}

# ─── BÀN ─────────────────────────────────────
# Cấu trúc mỗi bàn:
#   capacity : số người tối đa
#   status   : "free" | "occupied" | "reserved"
#   order    : {tên_món: {name, price, qty, emoji}}
#   note     : ghi chú
#   time     : datetime khi bàn bắt đầu phục vụ
TABLES: dict = {}

def _init_tables():
    """Khởi tạo 12 bàn: 4×2 người, 4×4 người, 4×8 người."""
    for i in range(1, 5):
        TABLES[i] = {"capacity": 2, "status": "free", "order": {}, "note": "", "time": None}
    for i in range(5, 9):
        TABLES[i] = {"capacity": 4, "status": "free", "order": {}, "note": "", "time": None}
    for i in range(9, 13):
        TABLES[i] = {"capacity": 8, "status": "free", "order": {}, "note": "", "time": None}

_init_tables()

# ─── LỊCH SỬ DOANH THU (7 ngày) ─────────────
def gen_revenue_data() -> list[dict]:
    """Tạo dữ liệu doanh thu mẫu cho 7 ngày gần nhất."""
    base = datetime.now()
    return [
        {
            "date":    (base - timedelta(days=6 - i)).strftime("%d/%m"),
            "revenue": random.randint(3_500_000, 12_000_000),
            "orders":  random.randint(20, 60),
        }
        for i in range(7)
    ]

REVENUE_HISTORY: list[dict] = gen_revenue_data()

# ─── HÓA ĐƠN ĐÃ THANH TOÁN HÔM NAY ─────────
COMPLETED_ORDERS: list[dict] = []


# ─── API THAO TÁC DỮ LIỆU ────────────────────

def open_table(tid: int) -> None:
    """Mở bàn — chuyển trạng thái sang occupied."""
    TABLES[tid]["status"] = "occupied"
    TABLES[tid]["time"]   = datetime.now()

def reserve_table(tid: int) -> None:
    """Đặt trước bàn."""
    TABLES[tid]["status"] = "reserved"

def free_table(tid: int) -> None:
    """Giải phóng bàn — xoá đơn hàng, reset trạng thái."""
    TABLES[tid]["status"] = "free"
    TABLES[tid]["order"]  = {}
    TABLES[tid]["time"]   = None
    TABLES[tid]["note"]   = ""

def add_item_to_table(tid: int, item: dict) -> None:
    """Thêm món vào đơn hàng của bàn."""
    if TABLES[tid]["status"] == "free":
        open_table(tid)
    key = item["name"]
    if key in TABLES[tid]["order"]:
        TABLES[tid]["order"][key]["qty"] += 1
    else:
        TABLES[tid]["order"][key] = {
            "name":  item["name"],
            "price": item["price"],
            "qty":   1,
            "emoji": item.get("emoji", "•"),
        }

def remove_item_from_table(tid: int, key: str) -> None:
    TABLES[tid]["order"].pop(key, None)

def change_qty(tid: int, key: str, delta: int) -> None:
    """Thay đổi số lượng món; xoá nếu về 0."""
    order = TABLES[tid]["order"]
    if key not in order:
        return
    order[key]["qty"] += delta
    if order[key]["qty"] <= 0:
        remove_item_from_table(tid, key)

def get_table_total(tid: int) -> int:
    return sum(v["price"] * v["qty"] for v in TABLES[tid]["order"].values())

def checkout_table(tid: int) -> dict:
    """
    Thanh toán bàn:
    - Lưu vào COMPLETED_ORDERS
    - Cộng doanh thu hôm nay
    - Giải phóng bàn
    Trả về bản ghi hóa đơn vừa tạo.
    """
    total = get_table_total(tid)
    record = {
        "table": tid,
        "time":  datetime.now().strftime("%H:%M %d/%m/%Y"),
        "items": dict(TABLES[tid]["order"]),
        "total": total,
    }
    COMPLETED_ORDERS.append(record)
    REVENUE_HISTORY[-1]["revenue"] += total
    REVENUE_HISTORY[-1]["orders"]  += 1
    free_table(tid)
    return record
