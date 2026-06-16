# ╔═════════════════════════════════════════╗
# ║  pages/order_page.py — Gọi món         ║
# ╚═════════════════════════════════════════╝

import tkinter as tk
from tkinter import ttk, messagebox
from config import C
import data
from utils import fmt_money, make_scrollable


class OrderPage(tk.Frame):
    """
    Trang gọi món:
    - Bên trái: thực đơn theo danh mục (tab)
    - Bên phải: đơn hàng của bàn đang chọn
    """

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=C["bg"], **kwargs)
        self._sel_cat: str = list(data.MENU_ITEMS.keys())[0]
        self._sel_table: int = 1
        self._build()

    # ── Build ────────────────────────────────
    def _build(self):
        self._build_topbar()
        body = tk.Frame(self, bg=C["bg"])
        body.pack(fill="both", expand=True)
        self._build_menu_panel(body)
        self._build_order_panel(body)

    def _build_topbar(self):
        bar = tk.Frame(self, bg=C["card"], height=52)
        bar.pack(fill="x", pady=(0, 12))
        bar.pack_propagate(False)

        tk.Label(bar, text="Chọn bàn:", font=("Arial", 11),
                 bg=C["card"], fg=C["text2"]).pack(side="left", padx=16, pady=14)

        self._table_var = tk.StringVar(value="1")
        self._table_combo = ttk.Combobox(
            bar, textvariable=self._table_var,
            values=[str(i) for i in data.TABLES],
            width=6, font=("Arial", 11), state="readonly"
        )
        self._table_combo.pack(side="left", pady=14)
        self._table_combo.bind("<<ComboboxSelected>>",
                               lambda e: self.load_table(int(self._table_var.get())))

        self._status_lbl = tk.Label(bar, text="", font=("Arial", 10),
                                    bg=C["card"], fg=C["text2"])
        self._status_lbl.pack(side="left", padx=16)

        tk.Button(bar, text="💳 Thanh toán", font=("Arial", 10, "bold"),
                  bg=C["red"], fg="#fff", relief="flat", padx=10, pady=6, cursor="hand2",
                  command=self._checkout).pack(side="right", padx=12, pady=8)
        tk.Button(bar, text="🧾 Xem hóa đơn", font=("Arial", 10, "bold"),
                  bg=C["accent"], fg="#000", relief="flat", padx=10, pady=6, cursor="hand2",
                  command=self._show_bill).pack(side="right", padx=4, pady=8)

    # ── Menu (trái) ──────────────────────────
    def _build_menu_panel(self, parent):
        panel = tk.Frame(parent, bg=C["sidebar"])
        panel.pack(side="left", fill="both", expand=True)

        tk.Label(panel, text="THỰC ĐƠN", font=("Arial", 12, "bold"),
                 bg=C["sidebar"], fg=C["accent"]).pack(pady=(12, 4))

        # Category tabs
        self._cat_btns: dict[str, tk.Button] = {}
        cat_bar = tk.Frame(panel, bg=C["sidebar"])
        cat_bar.pack(fill="x", padx=8, pady=4)
        for cat in data.MENU_ITEMS:
            btn = tk.Button(cat_bar, text=cat, font=("Arial", 9),
                            bg=C["card"], fg=C["text2"], relief="flat",
                            padx=8, pady=5, cursor="hand2",
                            command=lambda c=cat: self._switch_cat(c))
            btn.pack(side="left", padx=3)
            self._cat_btns[cat] = btn

        # Scroll area
        scroll_outer, self._menu_inner = make_scrollable(panel, C["sidebar"])
        scroll_outer.pack(fill="both", expand=True, padx=8, pady=4)

        self._switch_cat(self._sel_cat)

    def _switch_cat(self, cat: str):
        self._sel_cat = cat
        for c, btn in self._cat_btns.items():
            btn.config(bg=C["accent"] if c == cat else C["card"],
                       fg="#000" if c == cat else C["text2"])
        self._render_menu()

    def _render_menu(self):
        for w in self._menu_inner.winfo_children():
            w.destroy()
        for item in data.MENU_ITEMS.get(self._sel_cat, []):
            self._make_menu_row(item)

    def _make_menu_row(self, item: dict):
        row = tk.Frame(self._menu_inner, bg=C["card"],
                       highlightthickness=1, highlightbackground=C["border"])
        row.pack(fill="x", pady=3, padx=4)

        tk.Label(row, text=item["emoji"], font=("Arial", 18),
                 bg=C["card"]).pack(side="left", padx=10, pady=8)

        info = tk.Frame(row, bg=C["card"])
        info.pack(side="left", fill="x", expand=True)
        tk.Label(info, text=item["name"], font=("Arial", 10, "bold"),
                 bg=C["card"], fg=C["text"], anchor="w").pack(anchor="w")
        tk.Label(info, text=fmt_money(item["price"]),
                 font=("Arial", 9), bg=C["card"], fg=C["accent"], anchor="w").pack(anchor="w")

        tk.Button(row, text="＋", font=("Arial", 14, "bold"),
                  bg=C["green"], fg="#fff", relief="flat", width=3, cursor="hand2",
                  command=lambda i=item: self._add_item(i)).pack(side="right", padx=10, pady=8)

    # ── Order panel (phải) ───────────────────
    def _build_order_panel(self, parent):
        panel = tk.Frame(parent, bg=C["card"], width=340)
        panel.pack(side="right", fill="y")
        panel.pack_propagate(False)

        tk.Label(panel, text="ĐƠN HÀNG", font=("Arial", 12, "bold"),
                 bg=C["card"], fg=C["accent"]).pack(pady=(12, 2))

        self._order_title = tk.Label(panel, text="Bàn: --",
                                     font=("Arial", 10), bg=C["card"], fg=C["text2"])
        self._order_title.pack()

        # Scroll area
        scroll_outer, self._order_inner = make_scrollable(panel, C["card"])
        scroll_outer.pack(fill="both", expand=True, padx=8, pady=4)

        # Total
        total_f = tk.Frame(panel, bg=C["card2"])
        total_f.pack(fill="x", padx=8, pady=4)
        tk.Label(total_f, text="Tổng cộng:", font=("Arial", 11),
                 bg=C["card2"], fg=C["text2"]).pack(side="left", padx=8, pady=8)
        self._total_lbl = tk.Label(total_f, text="0đ", font=("Arial", 14, "bold"),
                                   bg=C["card2"], fg=C["accent"])
        self._total_lbl.pack(side="right", padx=8)

        # Ghi chú
        tk.Label(panel, text="Ghi chú:", font=("Arial", 10),
                 bg=C["card"], fg=C["text2"]).pack(anchor="w", padx=12, pady=(4, 0))
        self._note = tk.Entry(panel, font=("Arial", 10),
                              bg=C["card2"], fg=C["text"], insertbackground=C["text"],
                              relief="flat", bd=6)
        self._note.pack(fill="x", padx=12, pady=(0, 8))

    # ── Public API ───────────────────────────
    def load_table(self, tid: int):
        """Tải đơn hàng của bàn tid vào panel."""
        self._sel_table = tid
        self._table_var.set(str(tid))
        status_map = {"free": "⬜ Trống", "occupied": "🍽 Có khách", "reserved": "📌 Đặt trước"}
        self._status_lbl.config(
            text=f"Bàn {tid}: {status_map.get(data.TABLES[tid]['status'], '')}"
        )
        self._order_title.config(
            text=f"Bàn {tid}  |  👥 {data.TABLES[tid]['capacity']} người"
        )
        self._refresh_order()

    # ── Internal ─────────────────────────────
    def _add_item(self, item: dict):
        data.add_item_to_table(self._sel_table, item)
        self._refresh_order()

    def _refresh_order(self):
        for w in self._order_inner.winfo_children():
            w.destroy()
        order = data.TABLES[self._sel_table]["order"]
        for key, v in order.items():
            self._make_order_row(key, v)
        total = data.get_table_total(self._sel_table)
        self._total_lbl.config(text=fmt_money(total))

    def _make_order_row(self, key: str, v: dict):
        row = tk.Frame(self._order_inner, bg=C["card"])
        row.pack(fill="x", padx=4, pady=2)

        tk.Label(row, text=v["emoji"], font=("Arial", 14), bg=C["card"]).pack(side="left", padx=4)

        info = tk.Frame(row, bg=C["card"])
        info.pack(side="left", fill="x", expand=True)
        tk.Label(info, text=v["name"], font=("Arial", 9, "bold"),
                 bg=C["card"], fg=C["text"], anchor="w", wraplength=130).pack(anchor="w")
        sub = v["price"] * v["qty"]
        tk.Label(info, text=f"{fmt_money(v['price'])} x {v['qty']} = {fmt_money(sub)}",
                 font=("Arial", 8), bg=C["card"], fg=C["accent"]).pack(anchor="w")

        ctrl = tk.Frame(row, bg=C["card"])
        ctrl.pack(side="right")

        def _btn(text, bg, cmd, width=2):
            return tk.Button(ctrl, text=text, font=("Arial", 10, "bold"),
                             bg=bg, fg=C["text"], relief="flat", width=width,
                             cursor="hand2", command=cmd)

        _btn("－", C["card2"], lambda k=key: self._dec(k)).pack(side="left")
        tk.Label(ctrl, text=str(v["qty"]), font=("Arial", 10, "bold"),
                 bg=C["card"], fg=C["text"], width=2).pack(side="left")
        _btn("＋", C["card2"], lambda k=key: self._inc(k)).pack(side="left")
        tk.Button(ctrl, text="✕", font=("Arial", 9),
                  bg=C["red"], fg="#fff", relief="flat", width=2, cursor="hand2",
                  command=lambda k=key: self._del(k)).pack(side="left", padx=(4, 0))

    def _inc(self, key: str):
        data.change_qty(self._sel_table, key, +1)
        self._refresh_order()

    def _dec(self, key: str):
        data.change_qty(self._sel_table, key, -1)
        self._refresh_order()

    def _del(self, key: str):
        data.remove_item_from_table(self._sel_table, key)
        self._refresh_order()

    def _show_bill(self):
        order = data.TABLES[self._sel_table]["order"]
        if not order:
            messagebox.showinfo("Hóa đơn", f"Bàn {self._sel_table} chưa có món nào.")
            return
        total = data.get_table_total(self._sel_table)
        lines = [f"{'─'*38}", f"  HÓA ĐƠN BÀN {self._sel_table}", f"{'─'*38}"]
        for v in order.values():
            lines.append(f"  {v['emoji']} {v['name']}")
            lines.append(f"     {fmt_money(v['price'])} x {v['qty']} = {fmt_money(v['price']*v['qty'])}")
        lines += [f"{'─'*38}", f"  TỔNG CỘNG: {fmt_money(total)}", f"{'─'*38}"]
        messagebox.showinfo("Xem hóa đơn", "\n".join(lines))

    def _checkout(self):
        tid = self._sel_table
        if not data.TABLES[tid]["order"]:
            messagebox.showinfo("Thông báo", f"Bàn {tid} chưa có món nào!")
            return
        total = data.get_table_total(tid)
        items_text = "\n".join(
            f"  {v['emoji']} {v['name']} x{v['qty']} = {fmt_money(v['price']*v['qty'])}"
            for v in data.TABLES[tid]["order"].values()
        )
        msg = (f"HÓA ĐƠN BÀN {tid}\n{'─'*35}\n{items_text}\n{'─'*35}\n"
               f"TỔNG CỘNG: {fmt_money(total)}\n\nXác nhận thanh toán?")
        if messagebox.askyesno("Thanh toán", msg):
            data.checkout_table(tid)
            self.load_table(tid)
            messagebox.showinfo("✅ Thành công",
                                f"Thanh toán bàn {tid} thành công!\nTổng: {fmt_money(total)}")
