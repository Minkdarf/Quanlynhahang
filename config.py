# ╔══════════════════════════════════════╗
# ║  config.py — Màu sắc & cấu hình UI  ║
# ╚══════════════════════════════════════╝

# ─── Bảng màu theme tối ───────────────────────
C = {
    "bg":         "#0F1117",   # Nền chính
    "sidebar":    "#161B25",   # Sidebar
    "card":       "#1E2535",   # Card mức 1
    "card2":      "#252D40",   # Card mức 2
    "accent":     "#F4A24A",   # Cam chủ đạo
    "accent2":    "#E87040",   # Cam đậm
    "green":      "#2ECC71",   # Xanh lá (trống/thành công)
    "red":        "#E74C3C",   # Đỏ (có khách/nguy hiểm)
    "blue":       "#3498DB",   # Xanh dương (đặt trước/info)
    "purple":     "#9B59B6",   # Tím (thống kê)
    "text":       "#F0F2F5",   # Chữ chính
    "text2":      "#8B95A8",   # Chữ phụ
    "border":     "#2A3347",   # Viền
    "hover":      "#2E3A50",   # Hover
    "table_free": "#1A3A2A",   # Bàn trống
    "table_occ":  "#3A1A1A",   # Bàn có khách
    "table_res":  "#1A2A3A",   # Bàn đặt trước
}

# ─── Cài đặt cửa sổ ──────────────────────────
APP_TITLE    = "🍽  Quản Lý Nhà Hàng"
APP_GEOMETRY = "1400x860"
APP_MIN_SIZE = (1200, 720)

# ─── Điều hướng sidebar ──────────────────────
NAV_ITEMS = [
    ("tables",  "🪑", "Quản Lý Bàn"),
    ("order",   "📋", "Gọi Món"),
    ("stats",   "📊", "Thống Kê"),
    ("history", "🧾", "Lịch Sử"),
]

PAGE_TITLES = {
    "tables":  "🪑  Quản Lý Bàn",
    "order":   "📋  Gọi Món",
    "stats":   "📊  Thống Kê & Đồ Thị",
    "history": "🧾  Lịch Sử Hóa Đơn",
}
