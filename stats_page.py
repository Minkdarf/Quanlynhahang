# ╔════════════════════════════════════════════╗
# ║  pages/stats_page.py — Thống kê & Đồ thị  ║
# ╚════════════════════════════════════════════╝

import tkinter as tk
import random
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from config import C
import data
from utils import fmt_money


class StatsPage(tk.Frame):
    """
    Trang thống kê gồm:
    - 4 KPI cards (doanh thu, số đơn, bàn phục vụ, đơn trung bình)
    - 4 đồ thị matplotlib: bar, pie, line, donut
    """

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=C["bg"], **kwargs)
        self._kpi_vars: dict[str, tk.Label] = {}
        self._build()

    # ── Build ────────────────────────────────
    def _build(self):
        self._build_kpi_row()
        self._build_charts()
        tk.Button(self, text="🔄 Làm mới đồ thị", font=("Arial", 10),
                  bg=C["card"], fg=C["text2"], relief="flat", padx=12, pady=6,
                  cursor="hand2", command=self.refresh).pack(pady=4)

    def _build_kpi_row(self):
        row = tk.Frame(self, bg=C["bg"])
        row.pack(fill="x", pady=(4, 12))

        kpi_configs = [
            ("revenue_today", "💰 Doanh Thu Hôm Nay", C["accent"]),
            ("orders_today",  "🧾 Tổng Đơn Hôm Nay",  C["green"]),
            ("tables_occ",   "🪑 Bàn Đang Phục Vụ",  C["blue"]),
            ("avg_order",    "📈 Đơn Trung Bình",      C["purple"]),
        ]
        for i, (key, label, color) in enumerate(kpi_configs):
            card = tk.Frame(row, bg=C["card"],
                            highlightthickness=1, highlightbackground=C["border"])
            card.grid(row=0, column=i, padx=6, sticky="nsew")
            row.grid_columnconfigure(i, weight=1)

            tk.Label(card, text=label, font=("Arial", 9),
                     bg=C["card"], fg=C["text2"]).pack(pady=(10, 2))
            lbl = tk.Label(card, text="—", font=("Arial", 18, "bold"),
                           bg=C["card"], fg=color)
            lbl.pack(pady=(0, 10))
            self._kpi_vars[key] = lbl

    def _build_charts(self):
        self._fig = Figure(figsize=(14, 8), dpi=90, facecolor=C["bg"])
        self._fig.subplots_adjust(hspace=0.45, wspace=0.35)

        self._ax_revenue  = self._fig.add_subplot(2, 2, 1)
        self._ax_category = self._fig.add_subplot(2, 2, 2)
        self._ax_orders   = self._fig.add_subplot(2, 2, 3)
        self._ax_status   = self._fig.add_subplot(2, 2, 4)

        charts_frame = tk.Frame(self, bg=C["bg"])
        charts_frame.pack(fill="both", expand=True)

        canvas = FigureCanvasTkAgg(self._fig, master=charts_frame)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=4, pady=4)
        self._canvas = canvas

    # ── Refresh ──────────────────────────────
    def refresh(self):
        """Cập nhật KPI và vẽ lại 4 đồ thị."""
        self._update_kpis()
        self._draw_revenue_bar()
        self._draw_category_pie()
        self._draw_orders_line()
        self._draw_status_donut()
        self._canvas.draw()

    def _update_kpis(self):
        today_rev = data.REVENUE_HISTORY[-1]["revenue"]
        today_ord = data.REVENUE_HISTORY[-1]["orders"]
        occ       = sum(1 for t in data.TABLES.values() if t["status"] == "occupied")
        avg       = today_rev // max(today_ord, 1)

        self._kpi_vars["revenue_today"].config(text=f"{today_rev/1_000_000:.1f}M đ")
        self._kpi_vars["orders_today"].config(text=str(today_ord))
        self._kpi_vars["tables_occ"].config(text=f"{occ}/{len(data.TABLES)}")
        self._kpi_vars["avg_order"].config(text=f"{avg/1000:.0f}K đ")

    # ── Đồ thị 1: Bar — Doanh thu 7 ngày ────
    def _draw_revenue_bar(self):
        ax = self._ax_revenue
        ax.clear()
        ax.set_facecolor(C["card"])
        self._fig.patch.set_facecolor(C["bg"])

        days = [d["date"]                for d in data.REVENUE_HISTORY]
        revs = [d["revenue"] / 1_000_000 for d in data.REVENUE_HISTORY]
        colors = [C["accent"] if i == len(days) - 1 else "#3A5070" for i in range(len(days))]

        bars = ax.bar(days, revs, color=colors, zorder=3)
        ax.set_title("Doanh Thu 7 Ngày (triệu đ)", color=C["text"], fontsize=10, pad=8)
        ax.tick_params(colors=C["text2"], labelsize=8)
        ax.grid(axis="y", color=C["border"], alpha=0.4, zorder=0)
        for spine in ax.spines.values():
            spine.set_edgecolor(C["border"])
        for bar, v in zip(bars, revs):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.05,
                    f"{v:.1f}", ha="center", va="bottom", color=C["text2"], fontsize=7)

    # ── Đồ thị 2: Pie — Phân loại món bán ───
    def _draw_category_pie(self):
        ax = self._ax_category
        ax.clear()
        ax.set_facecolor(C["card"])

        cats      = list(data.MENU_ITEMS.keys())
        quantities = [random.randint(10, 80) for _ in cats]
        colors    = [C["accent"], C["green"], C["blue"], C["purple"], C["red"]]

        _, texts, autotexts = ax.pie(
            quantities, labels=cats, autopct="%1.0f%%",
            colors=colors[:len(cats)],
            textprops={"color": C["text"], "fontsize": 8},
            startangle=140, pctdistance=0.75,
        )
        for at in autotexts:
            at.set_fontsize(7)
            at.set_color(C["bg"])
        ax.set_title("Tỷ Lệ Loại Món Bán", color=C["text"], fontsize=10, pad=8)

    # ── Đồ thị 3: Line — Số đơn 7 ngày ─────
    def _draw_orders_line(self):
        ax = self._ax_orders
        ax.clear()
        ax.set_facecolor(C["card"])

        days   = [d["date"]   for d in data.REVENUE_HISTORY]
        orders = [d["orders"] for d in data.REVENUE_HISTORY]

        ax.plot(days, orders, color=C["green"], linewidth=2.5,
                marker="o", markersize=5, markerfacecolor=C["accent"], zorder=3)
        ax.fill_between(days, orders, alpha=0.12, color=C["green"])
        ax.set_title("Số Đơn Hàng 7 Ngày", color=C["text"], fontsize=10, pad=8)
        ax.tick_params(colors=C["text2"], labelsize=8)
        ax.grid(color=C["border"], alpha=0.3)
        for spine in ax.spines.values():
            spine.set_edgecolor(C["border"])
        for x, y in zip(days, orders):
            ax.annotate(str(y), (x, y), textcoords="offset points",
                        xytext=(0, 6), ha="center", fontsize=7, color=C["text2"])

    # ── Đồ thị 4: Donut — Trạng thái bàn ───
    def _draw_status_donut(self):
        ax = self._ax_status
        ax.clear()
        ax.set_facecolor(C["card"])

        counts = {
            "Trống":     sum(1 for t in data.TABLES.values() if t["status"] == "free"),
            "Có khách":  sum(1 for t in data.TABLES.values() if t["status"] == "occupied"),
            "Đặt trước": sum(1 for t in data.TABLES.values() if t["status"] == "reserved"),
        }
        colors_map = {"Trống": C["green"], "Có khách": C["red"], "Đặt trước": C["blue"]}
        non_zero = {k: v for k, v in counts.items() if v > 0}

        if non_zero:
            ax.pie(
                list(non_zero.values()),
                labels=list(non_zero.keys()),
                autopct="%1.0f%%",
                colors=[colors_map[k] for k in non_zero],
                textprops={"color": C["text"], "fontsize": 8},
                wedgeprops=dict(width=0.55),
                startangle=90,
                pctdistance=0.75,
            )
        occ_c = counts["Có khách"]
        ax.text(0, 0, f"{occ_c}\nbàn\nphục vụ",
                ha="center", va="center", fontsize=9, fontweight="bold", color=C["text"])
        ax.set_title(f"Trạng Thái Bàn (Tổng: {len(data.TABLES)})",
                     color=C["text"], fontsize=10, pad=8)
