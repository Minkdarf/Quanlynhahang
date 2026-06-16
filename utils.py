# ╔═══════════════════════════════════════╗
# ║  utils.py — Hàm tiện ích dùng chung  ║
# ╚═══════════════════════════════════════╝

from datetime import datetime


def fmt_money(amount: int | float) -> str:
    """Định dạng số tiền: 185000 → '185.000đ'."""
    return f"{amount:,.0f}đ".replace(",", ".")


def fmt_time(dt: datetime | None) -> str:
    """Định dạng giờ: datetime → 'HH:MM', None → '--:--'."""
    if dt is None:
        return "--:--"
    return dt.strftime("%H:%M")


def elapsed(dt: datetime | None) -> str:
    """
    Tính thời gian đã trôi qua từ dt đến hiện tại.
    Trả về chuỗi dạng '15 phút' hoặc '1g05p'.
    """
    if dt is None:
        return ""
    mins = int((datetime.now() - dt).total_seconds() / 60)
    if mins < 60:
        return f"{mins} phút"
    h = mins // 60
    m = mins % 60
    return f"{h}g{m:02d}p"


def make_scrollable(parent, bg: str):
    """
    Tạo frame cuộn dọc bên trong parent.
    Trả về (outer_frame, inner_frame) để thêm widget vào inner_frame.
    """
    import tkinter as tk
    from tkinter import ttk

    outer = tk.Frame(parent, bg=bg)
    canvas = tk.Canvas(outer, bg=bg, highlightthickness=0)
    sb = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
    inner = tk.Frame(canvas, bg=bg)

    inner.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )
    canvas.create_window((0, 0), window=inner, anchor="nw")
    canvas.configure(yscrollcommand=sb.set)

    canvas.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")
    return outer, inner
