# ╔═════════════════════════════════════════════╗
# ║  pages/history_page.py — Lịch sử hóa đơn  ║
# ╚═════════════════════════════════════════════╝

import tkinter as tk
from tkinter import messagebox
from config import C
import data
from utils import fmt_money, make_scrollable


class HistoryPage(tk.Frame):
    """
    Trang lịch sử hóa đơn đã thanh toán hôm nay.
    Hiển thị dạng bảng có thể cuộn, bấm Chi tiết để xem đơn.
    """

    COLUMNS = [
        ("#",         40),
        ("Bàn",       60),
        ("Giờ",      130),
        ("Số món",    80),
        ("Tổng tiền", 140),
        ("",           70),   # cột nút Chi tiết
    ]

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=C["bg"], **kwargs)
        self._build()

    # ── Build ────────────────────────────────
    def _build(self):
        tk.Label(self, text="Lịch sử hóa đơn hôm nay",
                 font=("Arial", 13, "bold"),
                 bg=C["bg"], fg=C["text"]).pack(pady=(8, 4))

        self._build_header_row()
        self._build_scroll_area()

    def _build_header_row(self):
        hdr = tk.Frame(self, bg=C["card"])
        hdr.pack(fill="x", padx=8, pady=(0, 4))
        for label, w in self.COLUMNS:
            tk.Label(hdr, text=label, font=("Arial", 10, "bold"),
                     width=w // 8, bg=C["card"], fg=C["text2"],
                     anchor="center").pack(side="left", padx=4, pady=8)

    def _build_scroll_area(self):
        outer, self._inner = make_scrollable(self, C["bg"])
        outer.pack(fill="both", expand=True, padx=8)

    # ── Refresh ──────────────────────────────
    def refresh(self):
        for w in self._inner.winfo_children():
            w.destroy()

        if not data.COMPLETED_ORDERS:
            tk.Label(self._inner, text="Chưa có hóa đơn nào hôm nay 📭",
                     font=("Arial", 12), bg=C["bg"], fg=C["text2"]).pack(pady=40)
            return

        for i, rec in enumerate(reversed(data.COMPLETED_ORDERS), 1):
            self._make_row(i, rec)

    def _make_row(self, idx: int, rec: dict):
        items_cnt = sum(v["qty"] for v in rec["items"].values())
        row_bg    = C["card"] if idx % 2 == 0 else C["card2"]

        row = tk.Frame(self._inner, bg=row_bg,
                       highlightthickness=1, highlightbackground=C["border"])
        row.pack(fill="x", pady=2, padx=4)

        cells = [
            (str(idx),              40,  C["text2"]),
            (f"Bàn {rec['table']}", 60,  C["text"]),
            (rec["time"],          130,  C["text2"]),
            (f"{items_cnt} món",    80,  C["text2"]),
            (fmt_money(rec["total"]), 140, C["accent"]),
        ]
        for text, w, fg in cells:
            tk.Label(row, text=text, font=("Arial", 10), width=w // 8,
                     bg=row_bg, fg=fg, anchor="center").pack(side="left", padx=4, pady=8)

        tk.Button(row, text="Chi tiết", font=("Arial", 8),
                  bg=C["border"], fg=C["text2"], relief="flat", padx=6, cursor="hand2",
                  command=lambda r=rec: self._show_detail(r)).pack(side="right", padx=8, pady=6)

    def _show_detail(self, rec: dict):
        lines = [
            f"{'─'*40}",
            f"  HÓA ĐƠN BÀN {rec['table']}",
            f"  {rec['time']}",
            f"{'─'*40}",
        ]
        for v in rec["items"].values():
            lines.append(f"  {v.get('emoji','•')} {v['name']}")
            lines.append(f"     {fmt_money(v['price'])} x {v['qty']} = {fmt_money(v['price']*v['qty'])}")
        lines += [f"{'─'*40}", f"  TỔNG: {fmt_money(rec['total'])}", f"{'─'*40}"]
        messagebox.showinfo("Chi tiết hóa đơn", "\n".join(lines))
