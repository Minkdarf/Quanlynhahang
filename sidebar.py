# ╔══════════════════════════════════════════╗
# ║  widgets/sidebar.py — Sidebar & Header  ║
# ╚══════════════════════════════════════════╝

import tkinter as tk
from config import C, NAV_ITEMS, PAGE_TITLES
from data import TABLES


class Sidebar(tk.Frame):
    """
    Sidebar bên trái: logo, đồng hồ, nav buttons, quick stats.
    Gọi on_navigate(page_key) khi user bấm nav.
    """

    def __init__(self, parent, on_navigate, **kwargs):
        super().__init__(parent, bg=C["sidebar"], width=220, **kwargs)
        self.pack_propagate(False)
        self.on_navigate = on_navigate
        self.nav_btns: dict[str, tk.Button] = {}
        self._build()

    # ── Build ────────────────────────────────
    def _build(self):
        self._build_logo()
        self._divider()
        self._build_clock()
        self._divider()
        self._build_nav()
        self._divider()
        self._build_quick_stats()

    def _build_logo(self):
        f = tk.Frame(self, bg=C["sidebar"])
        f.pack(fill="x", pady=(24, 8), padx=16)
        tk.Label(f, text="🍽", font=("Arial", 28), bg=C["sidebar"], fg=C["accent"]).pack()
        tk.Label(f, text="NHÀ HÀNG", font=("Arial", 13, "bold"),
                 bg=C["sidebar"], fg=C["text"]).pack()
        tk.Label(f, text="QUẢN LÝ HỆ THỐNG", font=("Arial", 8),
                 bg=C["sidebar"], fg=C["text2"]).pack()

    def _divider(self):
        tk.Frame(self, bg=C["border"], height=1).pack(fill="x", padx=16, pady=8)

    def _build_clock(self):
        self.clock_lbl = tk.Label(
            self, text="", font=("Courier", 13, "bold"),
            bg=C["sidebar"], fg=C["accent"]
        )
        self.clock_lbl.pack(pady=(0, 4))
        self._tick()

    def _tick(self):
        from datetime import datetime
        self.clock_lbl.config(text=datetime.now().strftime("%H:%M:%S\n%d/%m/%Y"))
        self.after(1000, self._tick)

    def _build_nav(self):
        for key, icon, label in NAV_ITEMS:
            btn = tk.Button(
                self,
                text=f"  {icon}  {label}",
                font=("Arial", 11), anchor="w",
                bg=C["sidebar"], fg=C["text2"],
                activebackground=C["hover"], activeforeground=C["text"],
                relief="flat", bd=0, padx=12, pady=10, cursor="hand2",
                command=lambda k=key: self.on_navigate(k),
            )
            btn.pack(fill="x", padx=8, pady=2)
            self.nav_btns[key] = btn

    def _build_quick_stats(self):
        self.stats_lbl = tk.Label(
            self, text="", font=("Arial", 9),
            bg=C["sidebar"], fg=C["text2"], justify="left"
        )
        self.stats_lbl.pack(padx=16, anchor="w")

    # ── Public API ───────────────────────────
    def set_active(self, key: str):
        """Tô màu nút nav đang active."""
        for k, btn in self.nav_btns.items():
            if k == key:
                btn.config(bg=C["accent"], fg="#000")
            else:
                btn.config(bg=C["sidebar"], fg=C["text2"])

    def refresh_stats(self):
        """Cập nhật quick stats số bàn."""
        free = sum(1 for t in TABLES.values() if t["status"] == "free")
        occ  = sum(1 for t in TABLES.values() if t["status"] == "occupied")
        self.stats_lbl.config(
            text=f"Bàn trống:    {free}\n"
                 f"Bàn có khách: {occ}\n"
                 f"Tổng bàn:     {len(TABLES)}"
        )


class Header(tk.Frame):
    """Thanh tiêu đề trên cùng của content area."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=C["card"], height=56, **kwargs)
        self.pack_propagate(False)

        self.title_lbl = tk.Label(
            self, text="", font=("Arial", 15, "bold"),
            bg=C["card"], fg=C["text"]
        )
        self.title_lbl.pack(side="left", padx=24, pady=14)

        tk.Label(
            self, text="v1.0  |  Nhà Hàng Demo",
            font=("Arial", 9), bg=C["card"], fg=C["text2"]
        ).pack(side="right", padx=24)

    def set_title(self, key: str):
        self.title_lbl.config(text=PAGE_TITLES.get(key, ""))
