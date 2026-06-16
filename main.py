"""
╔══════════════════════════════════════════════════════════╗
║         NHÀ HÀNG QUẢN LÝ - Restaurant Manager           ║
║                                                          ║
║  Cấu trúc dự án:                                         ║
║    main.py             ← Khởi chạy (file này)            ║
║    config.py           ← Màu sắc, cài đặt UI             ║
║    data.py             ← Dữ liệu & nghiệp vụ             ║
║    utils.py            ← Hàm tiện ích                    ║
║    pages/              ← Các trang giao diện             ║
║      tables_page.py    ← Quản lý bàn                     ║
║      order_page.py     ← Gọi món                         ║
║      stats_page.py     ← Thống kê & đồ thị               ║
║      history_page.py   ← Lịch sử hóa đơn                 ║
║    widgets/            ← Thành phần dùng chung           ║
║      sidebar.py        ← Sidebar & Header                 ║
║                                                          ║
║  Cài đặt: pip install matplotlib                         ║
║  Chạy:    python main.py                                 ║
╚══════════════════════════════════════════════════════════╝gitggitgggg     gi
"""

import matplotlib
matplotlib.use("TkAgg")

import tkinter as tk
from config import C, APP_TITLE, APP_GEOMETRY, APP_MIN_SIZE
from widgets import Sidebar, Header
from pages  import TablesPage, OrderPage, StatsPage, HistoryPage


class RestaurantApp(tk.Tk):
    """
    Cửa sổ chính — chỉ chịu trách nhiệm:
    1. Dựng layout (sidebar + header + container)
    2. Tạo và quản lý các trang (pages)
    3. Điều hướng giữa các trang
    """

    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry(APP_GEOMETRY)
        self.minsize(*APP_MIN_SIZE)
        self.configure(bg=C["bg"])
        self._build()

    # ── Layout ───────────────────────────────
    def _build(self):
        # Sidebar (trái)
        self._sidebar = Sidebar(self, on_navigate=self._navigate)
        self._sidebar.pack(side="left", fill="y")

        # Vùng nội dung (phải)
        content = tk.Frame(self, bg=C["bg"])
        content.pack(side="left", fill="both", expand=True)

        # Header
        self._header = Header(content)
        self._header.pack(fill="x")

        # Container chứa tất cả các page
        container = tk.Frame(content, bg=C["bg"])
        container.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        self._pages = self._create_pages(container)

        # Hiển thị trang mặc định
        self._navigate("tables")

    def _create_pages(self, container) -> dict:
        """Khởi tạo toàn bộ các trang — chưa hiển thị."""
        tables = TablesPage(
            container,
            on_goto_order=self._goto_order,
            on_checkout_done=lambda: None,
        )
        order   = OrderPage(container)
        stats   = StatsPage(container)
        history = HistoryPage(container)

        pages = {
            "tables":  tables,
            "order":   order,
            "stats":   stats,
            "history": history,
        }
        # Pack tất cả nhưng ẩn đi
        for page in pages.values():
            page.pack(fill="both", expand=True)
            page.pack_forget()

        return pages

    # ── Điều hướng ───────────────────────────
    def _navigate(self, key: str):
        # Ẩn hết trang cũ
        for page in self._pages.values():
            page.pack_forget()

        # Hiện trang mới
        page = self._pages[key]
        page.pack(fill="both", expand=True)

        # Refresh dữ liệu theo trang
        if key == "tables":
            page.refresh()
        elif key == "stats":
            page.refresh()
        elif key == "history":
            page.refresh()

        # Cập nhật sidebar & header
        self._sidebar.set_active(key)
        self._sidebar.refresh_stats()
        self._header.set_title(key)

    def _goto_order(self, tid: int):
        """Từ trang bàn bấm 'Gọi món' → chuyển sang trang order với bàn đó."""
        self._navigate("order")
        self._pages["order"].load_table(tid)


# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = RestaurantApp()
    app.mainloop()
