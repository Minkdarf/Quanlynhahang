# ╔═════════════════════════════════════════╗
# ║  pages/tables_page.py — Quản lý bàn    ║
# ╚═════════════════════════════════════════╝

import tkinter as tk
from tkinter import messagebox
from config import C
import data
from utils import fmt_money, elapsed


class TablesPage(tk.Frame):
    """
    Trang quản lý 12 bàn:
    - Hiển thị dạng grid 4 cột
    - Nhận bàn / Đặt trước / Thanh toán / Gọi món
    on_goto_order(tid) : callback khi bấm "Gọi món"
    on_checkout_done() : callback sau khi thanh toán xong
    """

    def __init__(self, parent, on_goto_order, on_checkout_done=None, **kwargs):
        super().__init__(parent, bg=C["bg"], **kwargs)
        self.on_goto_order   = on_goto_order
        self.on_checkout_done = on_checkout_done
        self._build()

    # ── Build ────────────────────────────────
    def _build(self):
        # Legend
        leg = tk.Frame(self, bg=C["bg"])
        leg.pack(fill="x", pady=(8, 4))
        for txt in ["🟢 Trống", "🔴 Có khách", "🔵 Đặt trước"]:
            tk.Label(leg, text=txt, font=("Arial", 10),
                     bg=C["bg"], fg=C["text2"]).pack(side="left", padx=12)

        # Grid
        self.grid_frame = tk.Frame(self, bg=C["bg"])
        self.grid_frame.pack(fill="both", expand=True, pady=8)

    # ── Render ───────────────────────────────
    def refresh(self):
        """Vẽ lại toàn bộ grid bàn."""
        for w in self.grid_frame.winfo_children():
            w.destroy()

        cols = 4
        for idx, (tid, tdata) in enumerate(data.TABLES.items()):
            r, c = divmod(idx, cols)
            self._make_card(tid, tdata, r, c)

    def _make_card(self, tid: int, tdata: dict, row: int, col: int):
        status   = tdata["status"]
        bg_color = {"free": C["table_free"], "occupied": C["table_occ"],
                    "reserved": C["table_res"]}.get(status, C["card"])
        status_emoji = {"free": "✅", "occupied": "🍽", "reserved": "📌"}.get(status, "")
        status_text  = {"free": "Trống", "occupied": "Có khách",
                        "reserved": "Đặt trước"}.get(status, "")
        status_color = {"free": C["green"], "occupied": C["red"],
                        "reserved": C["blue"]}.get(status, C["text2"])

        card = tk.Frame(
            self.grid_frame, bg=bg_color,
            highlightthickness=1, highlightbackground=C["border"],
            cursor="hand2"
        )
        card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
        self.grid_frame.grid_columnconfigure(col, weight=1)
        self.grid_frame.grid_rowconfigure(row, weight=1)

        tk.Label(card, text=f"Bàn {tid}", font=("Arial", 16, "bold"),
                 bg=bg_color, fg=C["text"]).pack(pady=(12, 2))
        tk.Label(card, text=f"👥 {tdata['capacity']} người",
                 font=("Arial", 10), bg=bg_color, fg=C["text2"]).pack()
        tk.Label(card, text=f"{status_emoji} {status_text}",
                 font=("Arial", 10, "bold"), bg=bg_color, fg=status_color).pack(pady=4)

        # Thông tin thêm khi đang phục vụ
        if status == "occupied":
            total      = data.get_table_total(tid)
            items_cnt  = sum(v["qty"] for v in tdata["order"].values())
            tk.Label(card, text=f"🕐 {elapsed(tdata['time'])} | {items_cnt} món",
                     font=("Arial", 9), bg=bg_color, fg=C["text2"]).pack()
            tk.Label(card, text=fmt_money(total),
                     font=("Arial", 12, "bold"), bg=bg_color, fg=C["accent"]).pack(pady=(2, 4))

        # Buttons
        btn_f = tk.Frame(card, bg=bg_color)
        btn_f.pack(pady=(4, 10))
        self._make_buttons(btn_f, tid, status, bg_color)

    def _make_buttons(self, parent, tid: int, status: str, bg_color: str):
        def btn(text, bg, fg, cmd):
            return tk.Button(parent, text=text, font=("Arial", 9, "bold"),
                             bg=bg, fg=fg, relief="flat", padx=8, pady=4,
                             cursor="hand2", command=cmd)

        if status == "free":
            btn("Nhận bàn",  C["green"], "#fff", lambda: self._open(tid)).pack(side="left", padx=3)
            btn("Đặt trước", C["blue"],  "#fff", lambda: self._reserve(tid)).pack(side="left", padx=3)

        elif status == "occupied":
            btn("📋 Gọi món",     C["accent"], "#000", lambda: self.on_goto_order(tid)).pack(side="left", padx=3)
            btn("💳 Thanh toán",  C["red"],    "#fff", lambda: self._checkout(tid)).pack(side="left", padx=3)

        elif status == "reserved":
            btn("Nhận khách", C["green"],  "#fff", lambda: self._open(tid)).pack(side="left", padx=3)
            btn("Huỷ đặt",   C["card2"], C["text2"], lambda: self._free(tid)).pack(side="left", padx=3)

    # ── Actions ──────────────────────────────
    def _open(self, tid: int):
        data.open_table(tid)
        self.refresh()

    def _reserve(self, tid: int):
        data.reserve_table(tid)
        self.refresh()

    def _free(self, tid: int):
        data.free_table(tid)
        self.refresh()

    def _checkout(self, tid: int):
        if not data.TABLES[tid]["order"]:
            messagebox.showinfo("Thông báo", f"Bàn {tid} chưa có món nào!")
            return

        total = data.get_table_total(tid)
        items_text = "\n".join(
            f"  {v['emoji']} {v['name']} x{v['qty']} = {fmt_money(v['price'] * v['qty'])}"
            for v in data.TABLES[tid]["order"].values()
        )
        msg = (
            f"HÓA ĐƠN BÀN {tid}\n{'─'*35}\n"
            f"{items_text}\n{'─'*35}\n"
            f"TỔNG CỘNG: {fmt_money(total)}\n\n"
            f"Xác nhận thanh toán?"
        )
        if messagebox.askyesno("Thanh toán", msg):
            data.checkout_table(tid)
            self.refresh()
            if self.on_checkout_done:
                self.on_checkout_done()
            messagebox.showinfo("✅ Thành công",
                                f"Thanh toán bàn {tid} thành công!\nTổng: {fmt_money(total)}")
