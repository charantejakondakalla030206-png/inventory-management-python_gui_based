"""
app.py — PyQt6 GUI for Inventory Management System
Dark minimal UI · Fade-in animation · Row click auto-fill · Full CRUD
Run: python app.py
"""

import sys
from typing import Optional
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QLabel, QLineEdit, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox, QFrame, QGraphicsOpacityEffect,
    QSizePolicy, QSpacerItem
)
from PyQt6.QtCore import (
    Qt, QPropertyAnimation, QEasingCurve, QAbstractAnimation, QTimer
)
from PyQt6.QtGui import QFont, QColor, QPalette, QIcon

import inventory  # local backend


# ══════════════════════════════════════════════
#  PALETTE / TOKENS
# ══════════════════════════════════════════════

BG        = "#0E0E12"       # main background
SURFACE   = "#17171D"       # card / panel surface
BORDER    = "#2A2A35"       # subtle border
ACCENT    = "#7C6BFF"       # primary purple accent
ACCENT2   = "#FF6B9D"       # secondary pink (delete)
ACCENT3   = "#6BFFC8"       # success green
TEXT      = "#E8E8F0"       # primary text
SUBTEXT   = "#7070A0"       # muted text
INPUT_BG  = "#1E1E28"       # input field background
ROW_ALT   = "#141418"       # alternate table row
ROW_SEL   = "#2C2850"       # selected row highlight
WARN      = "#FFB86C"       # warning / low stock


GLOBAL_STYLESHEET = f"""
/* ── Window & Base ── */
QMainWindow, QWidget {{
    background-color: {BG};
    color: {TEXT};
    font-family: "Segoe UI", "SF Pro Display", Ubuntu, sans-serif;
    font-size: 13px;
}}

/* ── Labels ── */
QLabel {{
    color: {TEXT};
    background: transparent;
}}

/* ── Line Edits ── */
QLineEdit {{
    background-color: {INPUT_BG};
    color: {TEXT};
    border: 1.5px solid {BORDER};
    border-radius: 10px;
    padding: 9px 14px;
    font-size: 13px;
    selection-background-color: {ACCENT};
}}
QLineEdit:focus {{
    border: 1.5px solid {ACCENT};
}}
QLineEdit::placeholder {{
    color: {SUBTEXT};
}}

/* ── Buttons base ── */
QPushButton {{
    border-radius: 10px;
    padding: 9px 22px;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.4px;
    border: none;
    cursor: pointer;
}}

/* Add */
QPushButton#btn_add {{
    background-color: {ACCENT};
    color: #FFFFFF;
}}
QPushButton#btn_add:hover  {{ background-color: #9A8DFF; }}
QPushButton#btn_add:pressed{{ background-color: #5C4ECC; }}

/* Update */
QPushButton#btn_update {{
    background-color: {WARN};
    color: #0E0E12;
}}
QPushButton#btn_update:hover  {{ background-color: #FFD09A; }}
QPushButton#btn_update:pressed{{ background-color: #CC8C40; }}

/* Delete */
QPushButton#btn_delete {{
    background-color: {ACCENT2};
    color: #FFFFFF;
}}
QPushButton#btn_delete:hover  {{ background-color: #FF9DBF; }}
QPushButton#btn_delete:pressed{{ background-color: #CC3D6E; }}

/* Search */
QPushButton#btn_search {{
    background-color: {ACCENT3};
    color: #0E0E12;
}}
QPushButton#btn_search:hover  {{ background-color: #9DFFE0; }}
QPushButton#btn_search:pressed{{ background-color: #3DCC96; }}

/* Clear */
QPushButton#btn_clear {{
    background-color: {SURFACE};
    color: {SUBTEXT};
    border: 1.5px solid {BORDER};
}}
QPushButton#btn_clear:hover  {{ color: {TEXT}; border-color: {ACCENT}; }}

/* Low Stock */
QPushButton#btn_lowstock {{
    background-color: {SURFACE};
    color: {WARN};
    border: 1.5px solid {WARN};
}}
QPushButton#btn_lowstock:hover  {{ background-color: #2A2010; }}

/* ── Table ── */
QTableWidget {{
    background-color: {SURFACE};
    alternate-background-color: {ROW_ALT};
    color: {TEXT};
    border: 1.5px solid {BORDER};
    border-radius: 12px;
    gridline-color: {BORDER};
    font-size: 13px;
    outline: none;
}}
QTableWidget::item {{
    padding: 8px 12px;
    border: none;
}}
QTableWidget::item:selected {{
    background-color: {ROW_SEL};
    color: #FFFFFF;
}}
QHeaderView::section {{
    background-color: {BG};
    color: {SUBTEXT};
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    padding: 10px 12px;
    border: none;
    border-bottom: 1.5px solid {BORDER};
}}
QScrollBar:vertical {{
    background: {BG};
    width: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:vertical {{
    background: {BORDER};
    border-radius: 4px;
    min-height: 24px;
}}
QScrollBar::handle:vertical:hover {{ background: {ACCENT}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}

/* ── Message Box ── */
QMessageBox {{
    background-color: {SURFACE};
    color: {TEXT};
}}
QMessageBox QPushButton {{
    background-color: {ACCENT};
    color: #FFF;
    min-width: 80px;
    padding: 8px 18px;
    border-radius: 8px;
}}
"""


# ══════════════════════════════════════════════
#  HELPER WIDGETS
# ══════════════════════════════════════════════

def _label(text: str, size: int = 13, bold: bool = False, color: str = TEXT) -> QLabel:
    lbl = QLabel(text)
    font = QFont()
    font.setPointSize(size)
    font.setBold(bold)
    lbl.setFont(font)
    lbl.setStyleSheet(f"color: {color}; background: transparent;")
    return lbl


def _separator() -> QFrame:
    line = QFrame()
    line.setFrameShape(QFrame.Shape.HLine)
    line.setStyleSheet(f"color: {BORDER}; background: {BORDER};")
    line.setFixedHeight(1)
    return line


# ══════════════════════════════════════════════
#  MAIN WINDOW
# ══════════════════════════════════════════════

class InventoryApp(QMainWindow):

    COLUMNS = ("ID", "Name", "Quantity", "Price (₹)", "Category")

    def __init__(self):
        super().__init__()
        inventory.init_db()

        self.setWindowTitle("Inventory Dashboard")
        self.resize(1080, 700)
        self.setMinimumSize(900, 580)

        self._selected_id = None  # type: Optional[int]
        self._build_ui()
        self._apply_fade_in()
        self._refresh_table()

    # ── UI Construction ──────────────────────

    def _build_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(28, 24, 28, 20)
        root_layout.setSpacing(20)

        # Header
        root_layout.addLayout(self._build_header())
        root_layout.addWidget(_separator())

        # Body: left panel + table
        body = QHBoxLayout()
        body.setSpacing(24)
        body.addLayout(self._build_left_panel(), 1)
        body.addLayout(self._build_table_panel(), 3)
        root_layout.addLayout(body, 1)

        # Status bar area
        root_layout.addWidget(self._build_status_bar())

    def _build_header(self) -> QHBoxLayout:
        h = QHBoxLayout()
        icon_lbl = _label("📦", size=26)
        title    = _label("Inventory Dashboard", size=20, bold=True)
        subtitle = _label("Manage your products with ease", size=11, color=SUBTEXT)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title_col.addWidget(title)
        title_col.addWidget(subtitle)

        h.addWidget(icon_lbl)
        h.addSpacing(10)
        h.addLayout(title_col)
        h.addStretch()

        self.lbl_count = _label("0 products", size=11, color=SUBTEXT)
        h.addWidget(self.lbl_count)
        return h

    def _build_left_panel(self) -> QVBoxLayout:
        panel = QVBoxLayout()
        panel.setSpacing(14)

        # ── FORM SECTION ──
        panel.addWidget(_label("PRODUCT DETAILS", size=10, bold=True, color=SUBTEXT))

        self.inp_name     = self._make_input("Product Name", "e.g. Wireless Mouse")
        self.inp_quantity = self._make_input("Quantity", "e.g. 50")
        self.inp_price    = self._make_input("Price (₹)", "e.g. 1299.00")
        self.inp_category = self._make_input("Category", "e.g. Electronics")

        for w in (self.inp_name, self.inp_quantity, self.inp_price, self.inp_category):
            panel.addWidget(w)

        panel.addSpacing(6)

        # ── CRUD BUTTONS ──
        panel.addWidget(_label("ACTIONS", size=10, bold=True, color=SUBTEXT))

        self.btn_add    = self._make_btn("＋  Add Product",    "btn_add")
        self.btn_update = self._make_btn("✎  Update",          "btn_update")
        self.btn_delete = self._make_btn("✕  Delete",          "btn_delete")
        self.btn_clear  = self._make_btn("↺  Clear Fields",    "btn_clear")

        for btn in (self.btn_add, self.btn_update, self.btn_delete, self.btn_clear):
            panel.addWidget(btn)

        self.btn_add.clicked.connect(self._on_add)
        self.btn_update.clicked.connect(self._on_update)
        self.btn_delete.clicked.connect(self._on_delete)
        self.btn_clear.clicked.connect(self._clear_inputs)

        panel.addStretch()

        # ── LOW STOCK ──
        self.btn_lowstock = self._make_btn("⚠  Low Stock Alert", "btn_lowstock")
        self.btn_lowstock.clicked.connect(self._on_low_stock)
        panel.addWidget(self.btn_lowstock)

        return panel

    def _build_table_panel(self) -> QVBoxLayout:
        col = QVBoxLayout()
        col.setSpacing(12)

        # Search bar
        search_row = QHBoxLayout()
        search_row.setSpacing(10)

        self.inp_search = QLineEdit()
        self.inp_search.setPlaceholderText("🔍  Search by name or category…")
        self.inp_search.returnPressed.connect(self._on_search)
        self.inp_search.textChanged.connect(self._on_search_live)

        self.btn_search = self._make_btn("Search", "btn_search")
        self.btn_search.setFixedWidth(96)
        self.btn_search.clicked.connect(self._on_search)

        search_row.addWidget(self.inp_search)
        search_row.addWidget(self.btn_search)
        col.addLayout(search_row)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(len(self.COLUMNS))
        self.table.setHorizontalHeaderLabels(self.COLUMNS)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(True)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self.table.setColumnWidth(0, 50)
        self.table.setColumnWidth(2, 90)
        self.table.setColumnWidth(3, 110)
        self.table.itemSelectionChanged.connect(self._on_row_selected)

        col.addWidget(self.table)
        return col

    def _build_status_bar(self) -> QLabel:
        self.status_lbl = _label("Ready", size=10, color=SUBTEXT)
        self.status_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        return self.status_lbl

    # ── Widget Factories ─────────────────────

    def _make_input(self, label_text: str, placeholder: str) -> QLineEdit:
        w = QLineEdit()
        w.setPlaceholderText(placeholder)
        w.setFixedHeight(40)
        return w

    def _make_btn(self, text: str, obj_name: str) -> QPushButton:
        btn = QPushButton(text)
        btn.setObjectName(obj_name)
        btn.setFixedHeight(40)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        return btn

    # ── Animation ───────────────────────────

    def _apply_fade_in(self):
        self._opacity_effect = QGraphicsOpacityEffect(self)
        self.centralWidget().setGraphicsEffect(self._opacity_effect)
        self._anim = QPropertyAnimation(self._opacity_effect, b"opacity")
        self._anim.setDuration(600)
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.start(QAbstractAnimation.DeletionPolicy.KeepWhenStopped)

    # ── Table Logic ──────────────────────────

    def _refresh_table(self, rows=None):
        if rows is None:
            rows = inventory.get_all_products()
        self._populate_table(rows)
        self.lbl_count.setText(f"{len(rows)} product{'s' if len(rows) != 1 else ''}")

    def _populate_table(self, rows: list[tuple]):
        self.table.setRowCount(0)
        for row_data in rows:
            r = self.table.rowCount()
            self.table.insertRow(r)
            for col, val in enumerate(row_data):
                text = f"₹ {val:,.2f}" if col == 3 else str(val)
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                # colour low-stock rows
                if col == 2 and isinstance(val, int) and val <= 5:
                    item.setForeground(QColor(WARN))
                self.table.setItem(r, col, item)
            self.table.setRowHeight(r, 40)

    def _on_row_selected(self):
        rows = self.table.selectedItems()
        if not rows:
            return
        row = self.table.currentRow()
        try:
            self._selected_id = int(self.table.item(row, 0).text())
            self.inp_name.setText(self.table.item(row, 1).text())
            self.inp_quantity.setText(self.table.item(row, 2).text())
            # strip the "₹ " prefix
            price_raw = self.table.item(row, 3).text().replace("₹", "").replace(",", "").strip()
            self.inp_price.setText(price_raw)
            self.inp_category.setText(self.table.item(row, 4).text())
        except Exception:
            pass

    # ── CRUD Handlers ────────────────────────

    def _on_add(self):
        data = self._get_inputs()
        if data is None:
            return
        name, qty, price, cat = data
        try:
            inventory.add_product(name, qty, price, cat)
            self._refresh_table()
            self._clear_inputs()
            self._set_status(f"✓ '{name}' added successfully", ACCENT3)
        except Exception as e:
            self._show_error(f"Failed to add product:\n{e}")

    def _on_update(self):
        if self._selected_id is None:
            self._show_warning("Please select a row to update.")
            return
        data = self._get_inputs()
        if data is None:
            return
        name, qty, price, cat = data
        try:
            inventory.update_product(self._selected_id, name, qty, price, cat)
            self._refresh_table()
            self._clear_inputs()
            self._set_status(f"✓ Product #{self._selected_id} updated", ACCENT3)
        except Exception as e:
            self._show_error(f"Failed to update:\n{e}")

    def _on_delete(self):
        if self._selected_id is None:
            self._show_warning("Please select a row to delete.")
            return
        confirm = QMessageBox(self)
        confirm.setWindowTitle("Confirm Delete")
        confirm.setText(f"Delete product #{self._selected_id}?")
        confirm.setIcon(QMessageBox.Icon.Warning)
        confirm.setStandardButtons(
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        confirm.setDefaultButton(QMessageBox.StandardButton.No)
        confirm.setStyleSheet(f"""
            QMessageBox {{ background: {SURFACE}; }}
            QLabel {{ color: {TEXT}; font-size: 13px; }}
            QPushButton {{ background: {ACCENT2}; color: #fff; border-radius: 8px;
                          padding: 7px 20px; font-weight: 600; }}
            QPushButton:hover {{ background: #FF9DBF; }}
        """)
        if confirm.exec() == QMessageBox.StandardButton.Yes:
            try:
                inventory.delete_product(self._selected_id)
                self._refresh_table()
                self._clear_inputs()
                self._set_status(f"✓ Product #{self._selected_id} deleted", ACCENT2)
                self._selected_id = None
            except Exception as e:
                self._show_error(f"Failed to delete:\n{e}")

    def _on_search(self):
        kw = self.inp_search.text().strip()
        rows = inventory.search_products(kw) if kw else inventory.get_all_products()
        self._populate_table(rows)
        self.lbl_count.setText(f"{len(rows)} result{'s' if len(rows) != 1 else ''}")
        self._set_status(f"🔍 Showing {len(rows)} result(s) for '{kw}'" if kw else "Showing all products", SUBTEXT)

    def _on_search_live(self, text: str):
        if not text:
            self._refresh_table()

    def _on_low_stock(self):
        rows = inventory.low_stock_products(threshold=5)
        self._populate_table(rows)
        self.lbl_count.setText(f"{len(rows)} low-stock item{'s' if len(rows) != 1 else ''}")
        self._set_status(f"⚠ {len(rows)} item(s) with qty ≤ 5", WARN)

    # ── Input Utilities ──────────────────────

    def _get_inputs(self):  # returns tuple or None
        name     = self.inp_name.text().strip()
        qty_str  = self.inp_quantity.text().strip()
        price_str= self.inp_price.text().strip()
        category = self.inp_category.text().strip()

        if not name:
            self._show_warning("Product Name cannot be empty.")
            return None
        try:
            qty = int(qty_str)
            if qty < 0:
                raise ValueError
        except ValueError:
            self._show_warning("Quantity must be a non-negative integer.")
            return None
        try:
            price = float(price_str)
            if price < 0:
                raise ValueError
        except ValueError:
            self._show_warning("Price must be a non-negative number.")
            return None

        return name, qty, price, category

    def _clear_inputs(self):
        for w in (self.inp_name, self.inp_quantity, self.inp_price, self.inp_category):
            w.clear()
        self._selected_id = None
        self.table.clearSelection()

    # ── Messaging ────────────────────────────

    def _set_status(self, msg: str, color: str = SUBTEXT):
        self.status_lbl.setText(msg)
        self.status_lbl.setStyleSheet(f"color: {color}; background: transparent; font-size: 11px;")
        QTimer.singleShot(4000, lambda: (
            self.status_lbl.setText("Ready"),
            self.status_lbl.setStyleSheet(f"color: {SUBTEXT}; background: transparent; font-size: 11px;")
        ))

    def _show_warning(self, msg: str):
        dlg = QMessageBox(self)
        dlg.setWindowTitle("Notice")
        dlg.setText(msg)
        dlg.setIcon(QMessageBox.Icon.Warning)
        dlg.setStyleSheet(f"""
            QMessageBox {{ background: {SURFACE}; }}
            QLabel {{ color: {TEXT}; font-size: 13px; }}
            QPushButton {{ background: {ACCENT}; color: #fff; border-radius: 8px;
                          padding: 7px 20px; font-weight: 600; }}
        """)
        dlg.exec()

    def _show_error(self, msg: str):
        dlg = QMessageBox(self)
        dlg.setWindowTitle("Error")
        dlg.setText(msg)
        dlg.setIcon(QMessageBox.Icon.Critical)
        dlg.setStyleSheet(f"""
            QMessageBox {{ background: {SURFACE}; }}
            QLabel {{ color: {ACCENT2}; font-size: 13px; }}
            QPushButton {{ background: {ACCENT2}; color: #fff; border-radius: 8px;
                          padding: 7px 20px; font-weight: 600; }}
        """)
        dlg.exec()


# ══════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Inventory Dashboard")

    # Apply global stylesheet
    app.setStyleSheet(GLOBAL_STYLESHEET)

    window = InventoryApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()