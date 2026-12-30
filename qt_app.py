"""APEX 画质配置工具 - PySide6 desktop UI.

Material 3 inspired interface backed by app.py's cross-drive config engine.
"""
from __future__ import annotations

import os
import sys
from typing import Any

from PySide6.QtCore import QByteArray, QSettings, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QDialog, QDoubleSpinBox, QFrame,
    QGridLayout, QHBoxLayout, QLabel, QLineEdit, QMainWindow, QPushButton,
    QScrollArea, QSizePolicy, QSpinBox, QStackedWidget, QTextEdit, QVBoxLayout,
    QWidget,
)

import app as backend  # noqa: E402

LIGHT = {
    "primary": "#6750a4", "on_primary": "#ffffff",
    "primary_container": "#eaddff", "on_primary_container": "#21005d",
    "secondary_container": "#e8def8", "on_secondary_container": "#1d192b",
    "tertiary_container": "#ffd8e4", "on_tertiary_container": "#31111d",
    "surface": "#fef7ff", "lowest": "#ffffff", "low": "#f7f2fa",
    "container": "#f3edf7", "high": "#ece6f0", "highest": "#e6e0e9",
    "on_surface": "#1d1b20", "on_surface_variant": "#49454f",
    "outline": "#79747e", "outline_variant": "#cac4d0",
    "error": "#b3261e", "shadow": "rgba(29,27,32,0.10)",
}
DARK = {
    "primary": "#d0bcff", "on_primary": "#381e72",
    "primary_container": "#4f378b", "on_primary_container": "#eaddff",
    "secondary_container": "#4a4458", "on_secondary_container": "#e8def8",
    "tertiary_container": "#633b48", "on_tertiary_container": "#ffd8e4",
    "surface": "#141218", "lowest": "#0f0d13", "low": "#1d1b20",
    "container": "#211f26", "high": "#2b2930", "highest": "#36343b",
    "on_surface": "#e6e0e9", "on_surface_variant": "#cac4d0",
    "outline": "#938f99", "outline_variant": "#49454f",
    "error": "#f2b8b5", "shadow": "rgba(0,0,0,0.35)",
}

QSS = """
QWidget {{
  font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
  color: {on_surface};
  background: {surface};
}}
QScrollArea, QScrollArea > QWidget, QScrollArea > QWidget > QWidget {{
  background: transparent; border: 0;
}}
QLabel {{ background: transparent; }}
#Rail {{
  background: {low};
  border-right: 1px solid {outline_variant};
}}
#Header {{
  background: {surface};
  border-bottom: 1px solid {outline_variant};
}}
#ActionBar {{
  background: {low};
  border-top: 1px solid {outline_variant};
}}
#Card, #Hero, #Preset, #TuneRow, #ConfigItem, #BackupRow, #FolderRow {{
  background: {low};
  border: 1px solid {outline_variant};
  border-radius: 20px;
}}
#Hero {{
  background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
      stop:0 {primary_container}, stop:0.72 {low}, stop:1 {low});
  border: 1px solid {outline_variant};
  border-radius: 28px;
}}
#DriveBadge {{
  background: {primary}; color: {on_primary};
  border-radius: 18px; font-size: 24px; font-weight: 700;
}}
#Brand {{
  background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #7a5cc4, stop:1 #4f378b);
  border-radius: 16px;
}}
#Chip, #MetaPill, #PathBox {{
  background: {high}; color: {on_surface_variant};
  border-radius: 12px;
}}
#Subtitle {{ font-size: 12px; color: {on_surface_variant}; }}
#ChipDrive {{ background: {primary_container}; color: {on_primary_container}; border-radius: 12px; }}
#ChipWarn {{ background: {tertiary_container}; color: {on_tertiary_container}; border-radius: 12px; }}
#Badge {{ background: {primary_container}; color: {on_primary_container}; border-radius: 9px; font-size: 11px; font-weight: 700; }}
#BadgeMuted {{ background: {highest}; color: {on_surface_variant}; border-radius: 9px; font-size: 11px; }}
#Note {{
  background: {secondary_container}; color: {on_surface_variant};
  border-radius: 12px; font-size: 12px;
}}
#NavBtn {{
  border: 0; border-radius: 16px; color: {on_surface_variant};
  font-size: 11px; font-weight: 600; padding: 8px 2px 6px;
}}
#NavBtn:hover {{ background: {container}; }}
#NavBtn[active="true"] {{ background: {secondary_container}; color: {on_secondary_container}; }}
#IconBtn {{
  border: 0; border-radius: 20px; background: transparent; color: {on_surface_variant};
}}
#IconBtn:hover {{ background: {container}; }}
QPushButton[btn="primary"] {{
  background: {primary}; color: {on_primary}; border: 0; border-radius: 20px;
  padding: 9px 22px; font-size: 13px; font-weight: 700;
}}
QPushButton[btn="primary"]:hover {{ background: {on_primary_container}; color: {primary}; }}
QPushButton[btn="primary"]:disabled {{ background: {highest}; color: {outline}; }}
QPushButton[btn="tonal"] {{
  background: {secondary_container}; color: {on_secondary_container}; border: 0;
  border-radius: 18px; padding: 8px 18px; font-size: 12px; font-weight: 600;
}}
QPushButton[btn="tonal"]:hover {{ background: {high}; }}
QPushButton[btn="outline"] {{
  background: transparent; color: {primary}; border: 1px solid {outline};
  border-radius: 18px; padding: 7px 16px; font-size: 12px; font-weight: 600;
}}
QPushButton[btn="outline"]:hover {{ background: {high}; }}
QPushButton[seg] {{
  background: transparent; color: {on_surface_variant};
  border: 1px solid {outline_variant}; border-radius: 16px;
  padding: 6px 14px; font-size: 12px; font-weight: 600;
}}
QPushButton[seg]:hover {{ background: {container}; }}
QPushButton[seg][on="true"] {{
  background: {primary_container}; color: {on_primary_container};
  border: 1px solid transparent;
}}
QPushButton[cat] {{
  background: {high}; color: {on_surface_variant};
  border: 0; border-radius: 16px; padding: 7px 15px; font-size: 12px; font-weight: 600;
}}
QPushButton[cat][on="true"] {{ background: {secondary_container}; color: {on_secondary_container}; }}
#ResetBtn {{ border: 0; background: transparent; color: {primary}; font-size: 11px; font-weight: 600; }}
#ResetBtn:hover {{ background: {secondary_container}; border-radius: 8px; }}
QCheckBox[switch] {{ spacing: 0; }}
QCheckBox[switch]::indicator {{
  width: 46px; height: 26px; border-radius: 13px;
  background: {highest}; border: 1px solid {outline};
}}
QCheckBox[switch]::indicator:checked {{
  background: {primary}; border: 1px solid {primary};
}}
QComboBox, QLineEdit, QSpinBox, QDoubleSpinBox {{
  background: {high}; color: {on_surface};
  border: 1px solid {outline_variant}; border-radius: 10px;
  padding: 6px 10px; font-size: 12px; selection-background-color: {primary_container};
}}
QComboBox:focus, QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {{
  border: 1px solid {primary};
}}
QComboBox::drop-down {{ border: 0; width: 20px; }}
QTextEdit {{ background: {container}; border: 0; border-radius: 14px; }}
#Toast {{
  background: {highest}; color: {on_surface}; border-radius: 14px;
  font-size: 13px; font-weight: 600; padding: 10px 18px;
}}
#Toast[error="true"] {{ background: {error}; color: #ffffff; }}
#Dialog {{
  background: {low}; border-radius: 28px; border: 1px solid {outline_variant};
}}
QScrollBar:vertical {{ background: transparent; width: 8px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {outline_variant}; border-radius: 4px; min-height: 24px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
"""

SVG = {
    "home": '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M9 21v-6h6v6"/>',
    "tune": '<line x1="4" y1="7" x2="20" y2="7"/><line x1="4" y1="12" x2="20" y2="12"/><line x1="4" y1="17" x2="20" y2="17"/><circle cx="9" cy="7" r="2"/><circle cx="15" cy="12" r="2"/><circle cx="10" cy="17" r="2"/>',
    "files": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7Z"/><path d="M3 11h18"/>',
    "theme": '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z"/>',
    "speed": '<path d="M12 14l4-4"/><path d="M4.5 17a9 9 0 1 1 15 0"/><path d="M12 14l-2-5"/>',
    "balance": '<path d="M12 3v18"/><path d="M5 8h14"/><path d="M7 8l-3 6h6L7 8Z"/><path d="M17 8l-3 6h6l-3-6Z"/>',
    "low": '<path d="M4 18l5-6 4 4 7-9"/><path d="M4 20h16"/>',
    "high": '<path d="M12 2l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17l-5.9 3 1.2-6.5L2.5 8.9 9.1 8 12 2Z"/>',
    "check": '<path d="M5 13l4 4L19 7"/>',
}
PRESET_ICONS = {"competitive": "speed", "balanced": "balance", "low": "low", "high": "high"}
PRESET_BARS = {"competitive": (62, 96), "balanced": (48, 84), "low": (22, 100), "high": (98, 46)}


def svg_pixmap(name: str, size: int, color: str, filled: bool = False) -> QPixmap:
    body = SVG[name]
    if filled:
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="{color}">{body}</svg>'
    else:
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{body}</svg>'
    renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
    pix = QPixmap(size, size)
    pix.fill(Qt.transparent)
    painter = QPainter(pix)
    renderer.render(painter)
    painter.end()
    return pix


def icon_of(name: str, size: int, color: str, filled: bool = False) -> QIcon:
    return QIcon(svg_pixmap(name, size, color, filled))


def hline() -> QFrame:
    f = QFrame()
    f.setFixedHeight(1)
    f.setStyleSheet("background: palette(midlight); border: 0;")
    return f


def section_title(title: str, hint: str = "") -> QWidget:
    w = QWidget()
    row = QHBoxLayout(w)
    row.setContentsMargins(0, 8, 0, 10)
    t = QLabel(title)
    t.setStyleSheet("font-size: 15px; font-weight: 700;")
    row.addWidget(t)
    row.addStretch(1)
    if hint:
        h = QLabel(hint)
        h.setObjectName("Chip")
        h.setStyleSheet("font-size: 11px; padding: 4px 10px;")
        row.addWidget(h)
    return w


class ClickableCard(QFrame):
    clicked = Signal()

    def mouseReleaseEvent(self, event):  # noqa: N802
        if event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mouseReleaseEvent(event)


class SegGroup(QFrame):
    changed = Signal(str)

    def __init__(self, options: list[tuple[str, str]], parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        self.buttons: dict[str, QPushButton] = {}
        for value, label in options:
            b = QPushButton(label)
            b.setProperty("seg", True)
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, v=value: self.set_value(v, emit=True))
            lay.addWidget(b)
            self.buttons[value] = b
        lay.addStretch(1)
        self._value = ""

    def set_value(self, value: str, emit: bool = False):
        self._value = value
        for k, b in self.buttons.items():
            b.setProperty("on", "true" if k == value else "false")
            b.style().unpolish(b)
            b.style().polish(b)
        if emit:
            self.changed.emit(value)

    def value(self) -> str:
        return self._value


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("APEX 画质配置工具")
        self.resize(1120, 760)
        self.setMinimumSize(960, 640)
        icon_path = backend.resource_path("ui/app_icon.ico")
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))
        self.settings = QSettings("ApexConfigStudio", "UI")
        self.dark = bool(self.settings.value("dark", False, type=bool))
        self.api = backend.Api()
        self.state: dict[str, Any] = {}
        self.selected_preset = "competitive"
        self.quick: dict[str, Any] = {"width": None, "height": None, "display": "keep", "vsync": "keep", "dvs": "keep"}
        self.tune_overrides: dict[str, str] = {}
        self.tune_category = "显示与画面"
        self.tune_search = ""
        self.target_override: str | None = None
        self.apply_all = False

        self._build_shell()
        self.apply_theme()
        self.refresh()

    # ---- shell ----
    def _build_shell(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # rail
        rail = QFrame()
        rail.setObjectName("Rail")
        rail.setFixedWidth(92)
        rlay = QVBoxLayout(rail)
        rlay.setAlignment(Qt.AlignHCenter | Qt.AlignTop)
        rlay.setContentsMargins(6, 20, 6, 16)
        rlay.setSpacing(10)
        brand = QFrame()
        brand.setObjectName("Brand")
        brand.setFixedSize(52, 52)
        bl = QVBoxLayout(brand)
        bl.setContentsMargins(0, 0, 0, 0)
        self.brand_lbl = QLabel()
        self.brand_lbl.setAlignment(Qt.AlignCenter)
        bl.addWidget(self.brand_lbl)
        rlay.addWidget(brand)
        rlay.addSpacing(16)
        self.nav_btns = {}
        for key, label, ico in [("home", "快速配置", "home"), ("tune", "精细调校", "tune"), ("files", "路径与备份", "files")]:
            b = QPushButton()
            b.setObjectName("NavBtn")
            b.setProperty("active", "true" if key == "home" else "false")
            b.setCursor(Qt.PointingHandCursor)
            b.setFixedWidth(76)
            b.clicked.connect(lambda _=False, k=key: self.switch_page(k))
            self.nav_btns[key] = (b, label, ico)
            rlay.addWidget(b)
        rlay.addStretch(1)
        self.theme_btn = QPushButton()
        self.theme_btn.setObjectName("IconBtn")
        self.theme_btn.setFixedSize(42, 42)
        self.theme_btn.setCursor(Qt.PointingHandCursor)
        self.theme_btn.clicked.connect(self.toggle_theme)
        rlay.addWidget(self.theme_btn)
        root.addWidget(rail)

        # main column
        col = QWidget()
        vbox = QVBoxLayout(col)
        vbox.setContentsMargins(0, 0, 0, 0)
        vbox.setSpacing(0)

        header = QFrame()
        header.setObjectName("Header")
        header.setFixedHeight(72)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(28, 0, 28, 0)
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        h1 = QLabel("APEX 画质配置工具")
        h1.setStyleSheet("font-size: 20px; font-weight: 700;")
        sub = QLabel("跨盘自动定位 · 预设与精细调校 · 写入前自动备份")
        sub.setObjectName("Subtitle")
        title_box.addWidget(h1)
        title_box.addWidget(sub)
        hl.addLayout(title_box)
        hl.addStretch(1)
        self.drive_chip = QLabel("检测中")
        self.drive_chip.setObjectName("ChipDrive")
        self.drive_chip.setContentsMargins(12, 6, 12, 6)
        hl.addWidget(self.drive_chip)
        self.process_chip = QLabel("Apex 运行中")
        self.process_chip.setObjectName("ChipWarn")
        self.process_chip.setContentsMargins(12, 6, 12, 6)
        self.process_chip.hide()
        hl.addWidget(self.process_chip)
        vbox.addWidget(header)

        self.stack = QStackedWidget()
        self.page_home = QScrollArea()
        self.page_tune = QScrollArea()
        self.page_files = QScrollArea()
        for sa in (self.page_home, self.page_tune, self.page_files):
            sa.setWidgetResizable(True)
            sa.setFrameShape(QFrame.NoFrame)
            sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.stack.addWidget(self.page_home)
        self.stack.addWidget(self.page_tune)
        self.stack.addWidget(self.page_files)
        vbox.addWidget(self.stack, 1)

        bar = QFrame()
        bar.setObjectName("ActionBar")
        bar.setFixedHeight(68)
        bl2 = QHBoxLayout(bar)
        bl2.setContentsMargins(28, 0, 28, 0)
        self.bar_summary = QLabel("选择预设后即可预览变更")
        self.bar_summary.setStyleSheet("font-size: 12px;")
        bl2.addWidget(self.bar_summary)
        bl2.addStretch(1)
        self.preview_btn = QPushButton("预览变更")
        self.preview_btn.setProperty("btn", "tonal")
        self.preview_btn.setCursor(Qt.PointingHandCursor)
        self.preview_btn.clicked.connect(self.show_preview)
        bl2.addWidget(self.preview_btn)
        self.apply_btn = QPushButton("✓  应用配置")
        self.apply_btn.setProperty("btn", "primary")
        self.apply_btn.setCursor(Qt.PointingHandCursor)
        self.apply_btn.clicked.connect(self.confirm_apply)
        bl2.addWidget(self.apply_btn)
        vbox.addWidget(bar)
        root.addWidget(col, 1)

        self.toast_lbl = QLabel(central)
        self.toast_lbl.setObjectName("Toast")
        self.toast_lbl.setAlignment(Qt.AlignCenter)
        self.toast_lbl.hide()
        self.toast_timer = QTimer(self)
        self.toast_timer.setSingleShot(True)
        self.toast_timer.timeout.connect(self.toast_lbl.hide)

    def palette(self) -> dict[str, str]:
        return DARK if self.dark else LIGHT

    def apply_theme(self):
        p = self.palette()
        QApplication.instance().setStyleSheet(QSS.format(**p))
        for key, (btn, label, ico) in self.nav_btns.items():
            active = btn.property("active") == "true"
            btn.setIcon(icon_of(ico, 22, p["on_secondary_container"] if active else p["on_surface_variant"]))
            btn.setText(label)
            btn.setIconSize(QSize(22, 22))
        self.theme_btn.setIcon(icon_of("theme", 21, p["on_surface_variant"]))
        # brand apex chevron
        brand_svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><path d="M16 3L29 27H22.2L16 15.2L9.8 27H3L16 3Z" fill="white"/><path d="M11.3 22H20.7L18.4 26H13.6L11.3 22Z" fill="#FFD8E4"/></svg>'
        r = QSvgRenderer(QByteArray(brand_svg.encode()))
        pix = QPixmap(32, 32)
        pix.fill(Qt.transparent)
        pa = QPainter(pix)
        r.render(pa)
        pa.end()
        self.brand_lbl.setPixmap(pix)

    def toggle_theme(self):
        self.dark = not self.dark
        self.settings.setValue("dark", self.dark)
        self.apply_theme()
        self.build_home()
        self.build_tune()
        self.build_files()

    def switch_page(self, key: str):
        p = self.palette()
        for k, (btn, label, ico) in self.nav_btns.items():
            btn.setProperty("active", "true" if k == key else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)
            btn.setIcon(icon_of(ico, 22, p["on_secondary_container"] if k == key else p["on_surface_variant"]))
        idx = {"home": 0, "tune": 1, "files": 2}[key]
        self.stack.setCurrentIndex(idx)

    def toast(self, msg: str, error: bool = False):
        self.toast_lbl.setProperty("error", "true" if error else "false")
        self.toast_lbl.setText(("✕  " if error else "✓  ") + msg)
        self.toast_lbl.style().unpolish(self.toast_lbl)
        self.toast_lbl.style().polish(self.toast_lbl)
        self.toast_lbl.adjustSize()
        x = (self.width() - self.toast_lbl.width()) // 2
        y = self.height() - self.toast_lbl.height() - 84
        self.toast_lbl.move(max(12, x), max(12, y))
        self.toast_lbl.raise_()
        self.toast_lbl.show()
        self.toast_timer.start(3800)

    # ---- data ----
    def refresh(self):
        self.state = self.api.get_state()
        if not self.state.get("ok"):
            self.toast(self.state.get("error", "读取配置失败"), True)
            return
        cfg = self.active_config()
        if cfg:
            self.drive_chip.setText(f"生效配置在 {cfg['drive']} 盘")
            self.process_chip.setVisible(bool(self.state["apexRunning"]))
        else:
            self.drive_chip.setText("未找到配置")
        self.build_home()
        self.build_tune()
        self.build_files()
        self.update_bar()

    def active_config(self) -> dict[str, Any] | None:
        configs = self.state.get("configs", [])
        if self.target_override:
            for c in configs:
                if c["path"] == self.target_override:
                    return c
        return configs[0] if configs else None

    def active_path(self) -> str | None:
        cfg = self.active_config()
        return cfg["path"] if cfg else self.state.get("activePath")

    def desired_values(self) -> dict[str, str]:
        vals = dict(self.state.get("presets", {}).get(self.selected_preset, {}))
        if self.quick["width"]:
            vals["setting.defaultres"] = str(self.quick["width"])
            vals["setting.last_display_width"] = str(self.quick["width"])
        if self.quick["height"]:
            vals["setting.defaultresheight"] = str(self.quick["height"])
            vals["setting.last_display_height"] = str(self.quick["height"])
        if self.quick["display"] == "fullscreen":
            vals.update({"setting.fullscreen": "1", "setting.nowindowborder": "1"})
        elif self.quick["display"] == "borderless":
            vals.update({"setting.fullscreen": "0", "setting.nowindowborder": "1"})
        elif self.quick["display"] == "windowed":
            vals.update({"setting.fullscreen": "0", "setting.nowindowborder": "0"})
        if self.quick["vsync"] != "keep":
            vals["setting.mat_vsync_mode"] = self.quick["vsync"]
            vals["setting.mat_backbuffer_count"] = "2" if self.quick["vsync"] == "2" else "1"
        if self.quick["dvs"] != "keep":
            vals["setting.dvs_enable"] = self.quick["dvs"]
        vals.update(self.tune_overrides)
        return vals

    def calc_changes(self) -> list[dict[str, str]]:
        cur = self.state.get("values", {})
        return [
            {"key": k, "old": str(cur.get(k, "(缺失)")), "new": str(v)}
            for k, v in sorted(self.desired_values().items())
            if str(cur.get(k, "(缺失)")) != str(v)
        ]

    def update_bar(self):
        n = len(self.calc_changes())
        target_drive = self.active_config()["drive"] if self.active_config() else "无"
        suffix = f" · 同步写入 {len(self.state['configs'])} 份配置" if self.apply_all and self.state.get("configs") else ""
        self.bar_summary.setText(f"目标：{target_drive} 盘 · 预计变更 {n} 项{suffix}")
        enabled = bool(n and self.active_path())
        self.apply_btn.setEnabled(enabled)
        self.preview_btn.setEnabled(enabled)

    # ---- page builders ----
    def _page_container(self, scroll: QScrollArea) -> tuple[QWidget, QVBoxLayout]:
        inner = QWidget()
        lay = QVBoxLayout(inner)
        lay.setContentsMargins(28, 20, 28, 28)
        lay.setSpacing(4)
        lay.addStretch(1)
        scroll.setWidget(inner)
        # remove trailing stretch by rebuilding? keep stretch at end; insert widgets before it
        return inner, lay

    def _insert_before_stretch(self, lay: QVBoxLayout, w: QWidget):
        lay.insertWidget(lay.count() - 1, w)

    def build_home(self):
        p = self.palette()
        inner, lay = self._page_container(self.page_home)
        cfg = self.active_config()

        self._insert_before_stretch(lay, section_title("当前生效配置", "由 Windows 注册表自动定位"))

        hero = QFrame()
        hero.setObjectName("Hero")
        hl = QVBoxLayout(hero)
        hl.setContentsMargins(24, 22, 24, 20)
        hl.setSpacing(12)
        top = QHBoxLayout()
        badge = QLabel(cfg["drive"] if cfg else "?")
        badge.setObjectName("DriveBadge")
        badge.setFixedSize(62, 62)
        badge.setAlignment(Qt.AlignCenter)
        top.addWidget(badge)
        info = QVBoxLayout()
        info.setSpacing(5)
        lbl = QLabel("ACTIVE VIDEOCONFIG")
        lbl.setStyleSheet("font-size: 11px; font-weight: 700; letter-spacing: 1px; color: " + p["on_primary_container"] + ";")
        info.addWidget(lbl)
        ttl = QLabel(f"{cfg['drive']} 盘 · Respawn / Apex / local" if cfg else "未找到配置文件")
        ttl.setStyleSheet("font-size: 19px; font-weight: 700;")
        info.addWidget(ttl)
        path_lbl = QLabel(cfg["path"] if cfg else "请先启动一次 Apex Legends 生成配置文件")
        path_lbl.setObjectName("PathBox")
        path_lbl.setWordWrap(True)
        path_lbl.setContentsMargins(10, 7, 10, 7)
        info.addWidget(path_lbl)
        top.addLayout(info, 1)
        acts = QVBoxLayout()
        acts.setSpacing(8)
        open_btn = QPushButton("打开目录")
        open_btn.setProperty("btn", "tonal")
        open_btn.setCursor(Qt.PointingHandCursor)
        open_btn.clicked.connect(lambda: self.api.open_folder(self.active_path() or ""))
        acts.addWidget(open_btn)
        bk_btn = QPushButton("立即备份")
        bk_btn.setProperty("btn", "outline")
        bk_btn.setCursor(Qt.PointingHandCursor)
        bk_btn.clicked.connect(self.create_backup)
        acts.addWidget(bk_btn)
        acts.addStretch(1)
        top.addLayout(acts)
        hl.addLayout(top)

        meta = QHBoxLayout()
        meta.setSpacing(10)
        for k, v in ([("videoconfig.txt 修改", cfg["videoConfigTime"]), ("settings.cfg 修改（游戏写入）", cfg["settingsCfgTime"]), ("文件属性", "只读保护" if cfg["readOnly"] else "可写"), ("已发现副本", f"{len(self.state['configs'])} 份")] if cfg else []):
            pill = QVBoxLayout()
            pill.setSpacing(2)
            a = QLabel(k)
            a.setStyleSheet("font-size: 11px;")
            b = QLabel(v)
            b.setStyleSheet("font-size: 12px; font-weight: 700;")
            box = QFrame()
            box.setObjectName("MetaPill")
            box.setContentsMargins(12, 8, 12, 8)
            bl = QVBoxLayout(box)
            bl.setContentsMargins(12, 8, 12, 8)
            bl.setSpacing(2)
            bl.addWidget(a)
            bl.addWidget(b)
            meta.addWidget(box)
        meta.addStretch(1)
        hl.addLayout(meta)

        reg = next((x for x in self.state["savedGamesFolders"] if cfg and x["path"].lower().startswith(cfg["drive"].lower())), None)
        note = QLabel(
            f"已通过注册表 FOLDERID_SavedGames 解析到 {reg['path']}（{reg['source']}），游戏存档与画质配置随该目录落在 {cfg['drive']} 盘；按 settings.cfg / psoCache.pso 的最新写入时间选出当前生效副本。"
            if (reg and cfg) else "按 settings.cfg / psoCache.pso 的最新写入时间选出当前生效副本。"
        )
        note.setObjectName("Note")
        note.setWordWrap(True)
        note.setContentsMargins(12, 9, 12, 9)
        hl.addWidget(note)
        self._insert_before_stretch(lay, hero)

        self._insert_before_stretch(lay, section_title("一键画质预设", "选择后可在下方微调，确认再写入"))
        grid = QGridLayout()
        grid.setSpacing(14)
        for idx, meta_p in enumerate(self.state["presetMeta"]):
            pid = meta_p["id"]
            card = ClickableCard()
            card.setObjectName("Preset")
            card.setCursor(Qt.PointingHandCursor)
            selected = pid == self.selected_preset
            card.setStyleSheet(
                f"#Preset {{ background: {p['primary_container'] if selected else p['low']}; border: 2px solid {p['primary'] if selected else 'transparent'}; border-radius: 20px; }}"
            )
            cl = QVBoxLayout(card)
            cl.setContentsMargins(18, 16, 18, 16)
            cl.setSpacing(10)
            head = QHBoxLayout()
            icon_lbl = QLabel()
            icon_lbl.setPixmap(svg_pixmap(PRESET_ICONS[pid], 22, p["on_primary_container"]))
            icon_lbl.setFixedSize(38, 38)
            head.addWidget(icon_lbl)
            nm = QLabel(meta_p["name"] + ("  ✓" if selected else ""))
            nm.setStyleSheet("font-size: 15px; font-weight: 700;")
            head.addWidget(nm)
            head.addStretch(1)
            tag = QLabel(meta_p["tag"])
            tag.setObjectName("Badge")
            tag.setContentsMargins(9, 4, 9, 4)
            head.addWidget(tag)
            cl.addLayout(head)
            desc = QLabel(meta_p["desc"])
            desc.setWordWrap(True)
            desc.setStyleSheet("font-size: 12px; color: " + p["on_surface_variant"] + ";")
            cl.addWidget(desc)
            for label, pct in zip(("画面表现", "帧数倾向"), PRESET_BARS[pid]):
                bar_head = QHBoxLayout()
                a = QLabel(label)
                a.setStyleSheet("font-size: 10px; color: " + p["on_surface_variant"] + ";")
                b = QLabel(f"{pct}%")
                b.setStyleSheet("font-size: 10px; color: " + p["on_surface_variant"] + ";")
                bar_head.addWidget(a)
                bar_head.addStretch(1)
                bar_head.addWidget(b)
                cl.addLayout(bar_head)
                track = QFrame()
                track.setFixedHeight(5)
                track.setStyleSheet(f"background: {p['highest']}; border-radius: 3px;")
                fill = QFrame(track)
                fill.setFixedHeight(5)
                fill.setFixedWidth(int(260 * pct / 100))
                fill.setStyleSheet(f"background: {p['primary']}; border-radius: 3px;")
                cl.addWidget(track)
            card.clicked.connect(lambda _=False, x=pid: self.select_preset(x))
            grid.addWidget(card, idx // 2, idx % 2)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        pre = QWidget()
        pre.setLayout(grid)
        self._insert_before_stretch(lay, pre)

        self._insert_before_stretch(lay, section_title("常用快捷选项"))
        opts = QFrame()
        opts.setObjectName("Card")
        ol = QVBoxLayout(opts)
        ol.setContentsMargins(22, 20, 22, 20)
        ol.setSpacing(14)
        row1 = QHBoxLayout()
        row1.setSpacing(20)
        res_lbl = QVBoxLayout()
        res_lbl.addWidget(QLabel("渲染分辨率"))
        res_lbl.addStretch(1)
        rw = QWidget()
        rw.setLayout(res_lbl)
        rw.setFixedWidth(100)
        row1.addWidget(rw)
        res_seg = SegGroup([("1280x720", "1280×720"), ("1920x1080", "1920×1080"), ("2560x1440", "2560×1440"), ("custom", "自定义")])
        cur_res = f"{self.state['values'].get('setting.defaultres','')}x{self.state['values'].get('setting.defaultresheight','')}"
        res_seg.set_value("custom" if self.quick["width"] else (cur_res if cur_res in res_seg.buttons else ""))
        res_seg.changed.connect(self.on_res_changed)
        row1.addWidget(res_seg, 1)
        ol.addLayout(row1)

        self.custom_res_row = QHBoxLayout()
        self.custom_res_row.setContentsMargins(100, 0, 0, 0)
        self.custom_res_row.addWidget(QLabel("宽"))
        self.w_input = QSpinBox()
        self.w_input.setRange(640, 7680)
        self.w_input.setValue(int(self.quick["width"] or self.state["values"].get("setting.defaultres", 1920)))
        self.custom_res_row.addWidget(self.w_input)
        self.custom_res_row.addWidget(QLabel("×"))
        self.h_input = QSpinBox()
        self.h_input.setRange(480, 4320)
        self.h_input.setValue(int(self.quick["height"] or self.state["values"].get("setting.defaultresheight", 1080)))
        self.custom_res_row.addWidget(self.h_input)
        self.custom_res_row.addStretch(1)
        self.w_input.valueChanged.connect(self.on_custom_res)
        self.h_input.valueChanged.connect(self.on_custom_res)
        self.custom_res_row.setEnabled(self.quick["width"] is not None)
        ol.addLayout(self.custom_res_row)

        for label, key, options in [
            ("显示模式", "display", [("keep", "保持"), ("fullscreen", "全屏"), ("borderless", "无边框窗口"), ("windowed", "窗口")]),
            ("垂直同步 (V-Sync)", "vsync", [("keep", "保持"), ("0", "关闭"), ("1", "双重缓冲"), ("2", "三重缓冲")]),
            ("自适应分辨率", "dvs", [("keep", "保持"), ("0", "关闭"), ("1", "开启")]),
        ]:
            row = QHBoxLayout()
            row.setSpacing(20)
            lb = QLabel(label)
            lb.setFixedWidth(100)
            row.addWidget(lb)
            seg = SegGroup(options)
            seg.set_value(self.quick[key])
            seg.changed.connect(lambda v, k=key: self.on_quick_changed(k, v))
            row.addWidget(seg, 1)
            ol.addLayout(row)

        sw_row = QHBoxLayout()
        all_cb = QCheckBox("同步应用到全部已发现副本（应用后会询问是否设为只读）")
        all_cb.setProperty("switch", True)
        all_cb.setChecked(self.apply_all)
        all_cb.stateChanged.connect(lambda s: self.on_apply_all_changed(bool(s)))
        sw_row.addWidget(all_cb)
        sw_row.addStretch(1)
        ol.addLayout(sw_row)
        self._insert_before_stretch(lay, opts)

    def build_tune(self):
        p = self.palette()
        inner, lay = self._page_container(self.page_tune)
        self._insert_before_stretch(lay, section_title("逐项精细调校", f"共 {len(self.state['settingDefs'])} 项可调 · 当前修改 {len(self.tune_overrides)} 项"))
        cats = list(dict.fromkeys(d["group"] for d in self.state["settingDefs"]))
        tab_row = QHBoxLayout()
        tab_row.setSpacing(8)
        for c in cats:
            b = QPushButton(c)
            b.setProperty("cat", True)
            b.setProperty("on", "true" if c == self.tune_category else "false")
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, x=c: self.set_tune_category(x))
            tab_row.addWidget(b)
        self.tune_search_box = QLineEdit(self.tune_search)
        self.tune_search_box.setPlaceholderText("搜索设置项或 key…")
        self.tune_search_box.setFixedWidth(220)
        self.tune_search_box.textChanged.connect(self.on_tune_search)
        tab_row.addStretch(1)
        tab_row.addWidget(self.tune_search_box)
        tw = QWidget()
        tw.setLayout(tab_row)
        self._insert_before_stretch(lay, tw)

        desired = self.desired_values()
        rows = [d for d in self.state["settingDefs"] if d["group"] == self.tune_category and (not self.tune_search or self.tune_search.lower() in d["label"].lower() or self.tune_search.lower() in d["key"].lower())]
        for d in rows:
            key = d["key"]
            cur = str(self.state["values"].get(key, ""))
            val = str(self.tune_overrides.get(key, cur))
            modified = key in self.tune_overrides and self.tune_overrides[key] != cur
            row = QFrame()
            row.setObjectName("TuneRow")
            row.setStyleSheet(f"#TuneRow {{ background: {p['primary_container'] if modified else p['low']}; border: 1px solid {p['primary'] if modified else p['outline_variant']}; border-radius: 16px; }}" if modified else "")
            rl = QHBoxLayout(row)
            rl.setContentsMargins(16, 11, 16, 11)
            info = QVBoxLayout()
            info.setSpacing(2)
            nm = QLabel(("●  " if modified else "") + d["label"] + "   ")
            nm.setStyleSheet("font-size: 13px; font-weight: 700;")
            k_lbl = QLabel(key.replace("setting.", ""))
            k_lbl.setStyleSheet("font-size: 11px; color: " + p["outline"] + ";")
            top = QHBoxLayout()
            top.addWidget(nm)
            top.addWidget(k_lbl)
            top.addStretch(1)
            info.addLayout(top)
            hint = QLabel(d["hint"])
            hint.setStyleSheet("font-size: 11px; color: " + p["on_surface_variant"] + ";")
            info.addWidget(hint)
            rl.addLayout(info, 1)

            ctrl: QWidget
            if d["type"] == "select":
                cb = QComboBox()
                opts = list(d["options"])
                if not any(v == val for v, _ in opts) and val != "":
                    opts.append((val, val + " (当前)"))
                for v, label in opts:
                    cb.addItem(label, v)
                idx = next((i for i, (v, _) in enumerate(opts) if v == val), 0)
                cb.setCurrentIndex(idx)
                cb.setFixedWidth(188)
                cb.currentIndexChanged.connect(lambda i, k=key, widget=cb: self.on_tune_edit(k, widget.currentData()))
                ctrl = cb
            else:
                is_float = d.get("step", 1) != 1
                sb = QDoubleSpinBox() if is_float else QSpinBox()
                sb.setRange(d.get("min", 0), d.get("max", 999999))
                sb.setSingleStep(d.get("step", 1))
                if is_float:
                    sb.setDecimals(2)
                sb.setValue(float(val) if val else 0)
                sb.setFixedWidth(188)
                sb.valueChanged.connect(lambda v, k=key: self.on_tune_edit(k, str(int(v)) if float(v).is_integer() else str(v)))
                ctrl = sb
            rl.addWidget(ctrl)
            reset = QPushButton("还原")
            reset.setObjectName("ResetBtn")
            reset.setCursor(Qt.PointingHandCursor)
            reset.setVisible(modified)
            reset.clicked.connect(lambda _=False, k=key: self.reset_tune(k))
            rl.addWidget(reset)
            self._insert_before_stretch(lay, row)
        if not rows:
            self._insert_before_stretch(lay, QLabel("没有匹配的设置项"))

    def build_files(self):
        p = self.palette()
        inner, lay = self._page_container(self.page_files)
        self._insert_before_stretch(lay, section_title("Saved Games 已知文件夹", "决定配置文件落在哪个盘"))
        fcard = QFrame()
        fcard.setObjectName("Card")
        fl = QVBoxLayout(fcard)
        fl.setContentsMargins(18, 14, 18, 14)
        fl.setSpacing(8)
        for f in self.state["savedGamesFolders"]:
            r = QHBoxLayout()
            code = QLabel(f["path"])
            code.setStyleSheet("font: 12px Consolas, monospace;")
            src = QLabel(f["source"])
            src.setStyleSheet("font-size: 11px; color: " + p["on_surface_variant"] + ";")
            r.addWidget(code)
            r.addStretch(1)
            r.addWidget(src)
            fl.addLayout(r)
        self._insert_before_stretch(lay, fcard)

        self._insert_before_stretch(lay, section_title("已发现的配置文件", "按游戏实际写入时间判定生效副本"))
        for c in self.state["configs"]:
            item = QFrame()
            item.setObjectName("ConfigItem")
            if c["path"] == self.active_path():
                item.setStyleSheet(f"#ConfigItem {{ background: {p['low']}; border: 2px solid {p['primary']}; border-radius: 18px; }}")
            il = QHBoxLayout(item)
            il.setContentsMargins(16, 12, 16, 12)
            drv = QLabel(c["drive"])
            drv.setObjectName("DriveBadge")
            drv.setFixedSize(44, 44)
            drv.setAlignment(Qt.AlignCenter)
            drv.setStyleSheet(f"background: {p['primary'] if c['path'] == self.active_path() else p['highest']}; color: {p['on_primary'] if c['path'] == self.active_path() else p['on_surface']}; border-radius: 14px; font-size: 16px; font-weight: 700;")
            il.addWidget(drv)
            body = QVBoxLayout()
            body.setSpacing(4)
            path = QLabel(c["path"])
            path.setWordWrap(True)
            path.setStyleSheet("font: 12px Consolas, monospace; font-weight: 600;")
            body.addWidget(path)
            sub = QLabel(f"videoconfig: {c['videoConfigTime']}   |   settings.cfg: {c['settingsCfgTime']}")
            sub.setStyleSheet("font-size: 11px; color: " + p["on_surface_variant"] + ";")
            body.addWidget(sub)
            il.addLayout(body, 1)
            tag = QLabel("当前生效" if c["path"] == self.active_path() else "旧副本")
            tag.setObjectName("Badge" if c["path"] == self.active_path() else "BadgeMuted")
            tag.setContentsMargins(8, 3, 8, 3)
            il.addWidget(tag)
            if c["readOnly"]:
                ro = QLabel("只读")
                ro.setObjectName("BadgeMuted")
                ro.setContentsMargins(8, 3, 8, 3)
                il.addWidget(ro)
            sel_btn = QPushButton("选用" if c["path"] != self.active_path() else "已选用")
            sel_btn.setProperty("btn", "outline")
            sel_btn.setCursor(Qt.PointingHandCursor)
            sel_btn.clicked.connect(lambda _=False, cp=c["path"]: self.select_target(cp))
            il.addWidget(sel_btn)
            open_btn = QPushButton("打开")
            open_btn.setProperty("btn", "tonal")
            open_btn.setCursor(Qt.PointingHandCursor)
            open_btn.clicked.connect(lambda _=False, cp=c["path"]: self.api.open_folder(cp))
            il.addWidget(open_btn)
            self._insert_before_stretch(lay, item)

        title = section_title("备份与恢复")
        self._insert_before_stretch(lay, title)
        bk = QPushButton("立即备份当前配置")
        bk.setProperty("btn", "outline")
        bk.setCursor(Qt.PointingHandCursor)
        bk.clicked.connect(self.create_backup)
        bl = QHBoxLayout()
        bl.addWidget(bk)
        bl.addStretch(1)
        bw = QWidget()
        bw.setLayout(bl)
        self._insert_before_stretch(lay, bw)
        for b in self.state["backups"]:
            row = QFrame()
            row.setObjectName("BackupRow")
            rl = QHBoxLayout(row)
            rl.setContentsMargins(14, 9, 14, 9)
            nm = QLabel(b["name"])
            nm.setStyleSheet("font: 12px Consolas, monospace;")
            rl.addWidget(nm, 1)
            tm = QLabel(b["time"])
            tm.setObjectName("BadgeMuted")
            tm.setContentsMargins(8, 3, 8, 3)
            rl.addWidget(tm)
            rb = QPushButton("恢复此备份")
            rb.setProperty("btn", "tonal")
            rb.setCursor(Qt.PointingHandCursor)
            rb.clicked.connect(lambda _=False, bp=b["path"]: self.confirm_restore(bp))
            rl.addWidget(rb)
            self._insert_before_stretch(lay, row)
        if not self.state["backups"]:
            self._insert_before_stretch(lay, QLabel("还没有备份，应用设置时会自动创建"))

    # ---- actions ----
    def select_preset(self, pid: str):
        self.selected_preset = pid
        self.tune_overrides = {}
        self.build_home()
        self.build_tune()
        self.update_bar()

    def on_quick_changed(self, key: str, value: str):
        self.quick[key] = value
        self.update_bar()
        self.build_tune()

    def on_res_changed(self, value: str):
        if value == "custom":
            self.quick["width"] = self.w_input.value()
            self.quick["height"] = self.h_input.value()
            self.custom_res_row.setEnabled(True)
        elif value == "keep" or not value:
            self.quick["width"] = self.quick["height"] = None
            self.custom_res_row.setEnabled(False)
        else:
            w, h = value.split("x")
            self.quick["width"], self.quick["height"] = int(w), int(h)
            self.w_input.setValue(int(w))
            self.h_input.setValue(int(h))
            self.custom_res_row.setEnabled(False)
        self.update_bar()

    def on_custom_res(self):
        if self.quick["width"] is not None:
            self.quick["width"] = self.w_input.value()
            self.quick["height"] = self.h_input.value()
            self.update_bar()

    def on_apply_all_changed(self, checked: bool):
        self.apply_all = checked
        self.update_bar()

    def set_tune_category(self, cat: str):
        self.tune_category = cat
        self.build_tune()

    def on_tune_search(self, text: str):
        self.tune_search = text
        self.build_tune()

    def on_tune_edit(self, key: str, value: str):
        cur = str(self.state["values"].get(key, ""))
        if str(value) == cur:
            self.tune_overrides.pop(key, None)
        else:
            self.tune_overrides[key] = str(value)
        self.build_tune()
        self.update_bar()

    def reset_tune(self, key: str):
        self.tune_overrides.pop(key, None)
        self.build_tune()
        self.update_bar()

    def select_target(self, path: str):
        self.target_override = path
        self.refresh()
        self.toast("已切换目标配置文件")

    def create_backup(self):
        r = self.api.create_backup(self.active_path())
        if r.get("ok"):
            self.toast("备份已创建：" + os.path.basename(r["backup"]))
            self.refresh()
        else:
            self.toast(r.get("error", "备份失败"), True)

    def _show_diff_dialog(self, title: str, msg: str, changes: list[dict[str, str]], ok_text: str, on_ok):
        dlg = QDialog(self)
        dlg.setObjectName("Dialog")
        dlg.setWindowTitle(title)
        dlg.resize(620, 440)
        vl = QVBoxLayout(dlg)
        vl.setContentsMargins(26, 24, 26, 22)
        vl.setSpacing(12)
        h = QLabel(title)
        h.setStyleSheet("font-size: 19px; font-weight: 700;")
        vl.addWidget(h)
        m = QLabel(msg)
        m.setWordWrap(True)
        m.setStyleSheet("font-size: 13px; color: " + self.palette()["on_surface_variant"] + ";")
        vl.addWidget(m)
        p = self.palette()
        rows = "".join(
            f'<tr><td style="padding:5px 8px;color:{p["on_surface_variant"]}">{c["key"].replace("setting.", "")}</td>'
            f'<td style="padding:5px 8px;color:{p["error"]};text-decoration:line-through">{c["old"]}</td>'
            f'<td style="padding:5px 4px;color:{p["outline"]}">→</td>'
            f'<td style="padding:5px 8px;color:{p["primary"]};font-weight:700">{c["new"]}</td></tr>'
            for c in changes
        )
        te = QTextEdit()
        te.setReadOnly(True)
        te.setHtml(f'<table width="100%" style="font:12px Consolas,monospace;border-collapse:collapse">{rows or "<tr><td>没有需要变更的项目</td></tr>"}</table>')
        vl.addWidget(te, 1)
        btns = QHBoxLayout()
        btns.addStretch(1)
        cancel = QPushButton("取消")
        cancel.setProperty("btn", "tonal")
        cancel.clicked.connect(dlg.reject)
        btns.addWidget(cancel)
        ok = QPushButton(ok_text)
        ok.setProperty("btn", "primary")
        ok.clicked.connect(lambda: (dlg.accept(), on_ok()))
        btns.addWidget(ok)
        vl.addLayout(btns)
        dlg.exec()

    def show_preview(self):
        changes = self.calc_changes()
        if not changes:
            self.toast("没有需要变更的项目")
            return
        self._show_diff_dialog("变更预览", "以下是本次即将写入的配置项（尚未应用）：", changes, "知道了", lambda: None)

    def confirm_apply(self):
        changes = self.calc_changes()
        if not changes:
            self.toast("没有需要变更的项目")
            return
        targets = len(self.state["configs"]) if self.apply_all else 1
        msg = f"将写入 {targets} 份 videoconfig.txt，共 {len(changes)} 项变更。写入前会自动生成时间戳备份，可随时在「路径与备份」中恢复。"
        self._show_diff_dialog("确认应用画质配置", msg, changes, "确认写入", self.do_apply)

    def _ask_readonly(self, currently_ro: bool) -> bool | None:
        """Ask after applying whether to change the read-only attribute.

        Returns True (read-only), False (writable), or None (leave unchanged).
        """
        dlg = QDialog(self)
        dlg.setObjectName("Dialog")
        dlg.setWindowTitle("文件属性")
        dlg.resize(480, 220)
        vl = QVBoxLayout(dlg)
        vl.setContentsMargins(26, 24, 26, 22)
        vl.setSpacing(12)
        h = QLabel("是否更改文件属性为只读？")
        h.setStyleSheet("font-size: 19px; font-weight: 700;")
        vl.addWidget(h)
        msg = (
            "配置已应用成功。当前文件为只读属性，是否保持只读？\n选择「取消只读」后，游戏或游戏内设置可覆盖此文件。"
            if currently_ro else
            "配置已应用成功。是否将配置文件设为只读？\n设为只读可防止游戏退出时覆盖画质设置；以后想在游戏内调整时需先取消只读。"
        )
        m = QLabel(msg)
        m.setWordWrap(True)
        m.setStyleSheet("font-size: 13px; color: " + self.palette()["on_surface_variant"] + ";")
        vl.addWidget(m)
        vl.addStretch(1)
        row = QHBoxLayout()
        row.setSpacing(8)
        row.addStretch(1)
        later = QPushButton("暂不修改")
        later.setProperty("btn", "outline")
        later.clicked.connect(dlg.reject)
        no = QPushButton("取消只读" if currently_ro else "保持可写")
        no.setProperty("btn", "tonal")
        no.clicked.connect(lambda: dlg.done(2))
        yes = QPushButton("保持只读" if currently_ro else "设为只读")
        yes.setProperty("btn", "primary")
        yes.clicked.connect(lambda: dlg.done(1))
        row.addWidget(later)
        row.addWidget(no)
        row.addWidget(yes)
        vl.addLayout(row)
        code = dlg.exec()
        if code == 1:
            return True
        if code == 2:
            return False
        return None

    def do_apply(self):
        all_paths = [c["path"] for c in self.state["configs"]]
        applied_paths = all_paths if self.apply_all else [self.active_path()]
        applied_states = [bool(c["readOnly"]) for c in self.state["configs"] if c["path"] in applied_paths]
        currently_ro = bool(applied_states and sum(applied_states) >= (len(applied_states) + 1) // 2)
        payload = {
            "preset": None,
            "values": self.desired_values(),
            "readOnly": None,  # keep original attribute during write; ask afterwards
            "applyAll": self.apply_all,
            "allPaths": all_paths,
            "path": self.active_path(),
        }
        r = self.api.apply(payload)
        if not r.get("ok"):
            self.toast(r.get("error", "写入失败"), True)
            return
        self.toast(f"已应用 {r['totalChanges']} 项设置，并自动备份")
        self.tune_overrides = {}
        self.refresh()
        choice = self._ask_readonly(currently_ro)
        if choice is None:
            return
        res = self.api.set_read_only_state({"paths": applied_paths, "readOnly": choice})
        if res.get("ok"):
            self.toast("已设为只读" if choice else "已取消只读（可写）")
        else:
            self.toast(res.get("error", "修改文件属性失败"), True)
        self.refresh()

    def confirm_restore(self, backup_path: str):
        def do_restore():
            cur = self.api.create_backup(self.active_path())
            r = self.api.restore_backup({"backup": backup_path, "target": self.active_path()})
            if r.get("ok"):
                self.toast("已恢复备份：" + os.path.basename(backup_path))
                self.refresh()
            else:
                self.toast(r.get("error", "恢复失败"), True)
        self._show_diff_dialog("恢复备份", "将用所选备份覆盖当前生效的 videoconfig.txt，恢复前会再自动备份当前配置。", [], "确认恢复", do_restore)


def main():
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app_qt = QApplication(sys.argv)
    app_qt.setAttribute(Qt.AA_DontCreateNativeWidgetSiblings)
    win = MainWindow()
    win.show()
    sys.exit(app_qt.exec())


if __name__ == "__main__":
    main()
