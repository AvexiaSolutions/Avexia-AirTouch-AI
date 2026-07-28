import sys
from PyQt5.QtCore import Qt, pyqtSignal, QSize
from PyQt5.QtGui import QIcon, QPixmap, QImage, QPainter, QColor, QFont, QBrush
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QCheckBox, QSlider, QComboBox, QSystemTrayIcon, QMenu, QAction,
    QGroupBox, QMessageBox, QApplication, QTabWidget, QLineEdit,
    QFormLayout
)

from core.config_manager import ConfigManager
from core.autostart import AutoStartManager
from core.service import AIServiceThread

def create_tray_icon_pixmap():
    """Create a futuristic glowing cyan circle tray icon programmatically."""
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    
    # Outer cyan glow
    painter.setBrush(QBrush(QColor(0, 255, 255, 60)))
    painter.setPen(Qt.NoPen)
    painter.drawEllipse(4, 4, 56, 56)
    
    # Inner bright dot
    painter.setBrush(QBrush(QColor(0, 255, 255, 255)))
    painter.drawEllipse(18, 18, 28, 28)
    painter.end()
    return QIcon(pixmap)

class ControlPanelWindow(QWidget):
    """
    4-Tab Pro-Level Glassmorphic Control Panel & System Tray Controller for Avexia AirTouch AI Pro.
    Includes Camera Selector (DroidCam Wi-Fi URL / USB Webcam), Moving Speed, Click Delay,
    Two-Finger Scrolling, and OS Startup toggles.
    """
    def __init__(self, config_manager: ConfigManager, autostart: AutoStartManager, service: AIServiceThread, parent=None):
        super().__init__(parent)
        self.config = config_manager
        self.autostart = autostart
        self.service = service
        self.preview_active = False

        self.setWindowTitle("Avexia AirTouch AI Pro - Neural Control Panel")
        self.setWindowIcon(create_tray_icon_pixmap())
        self.resize(620, 680)
        
        self._init_ui()
        self._init_tray()
        self._apply_stylesheet()
        
        # Connect service signals
        self.service.status_updated.connect(self._on_status_updated)
        self.service.frame_ready.connect(self._on_frame_ready)
        self.service.camera_status.connect(self._on_camera_status)

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(14)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # ----------------------------------------------------------------------
        # 1. Header Area & Master Toggle
        # ----------------------------------------------------------------------
        header_layout = QHBoxLayout()
        title_label = QLabel("AVEXIA AIRTOUCH AI PRO")
        title_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
        title_label.setStyleSheet("color: #00FFFF;")
        
        self.status_badge = QLabel("ACTIVE")
        self.status_badge.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.status_badge.setStyleSheet("background-color: #00AA55; color: #FFFFFF; padding: 5px 12px; border-radius: 6px;")
        
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(self.status_badge)
        main_layout.addLayout(header_layout)

        self.chk_enable_mouse = QCheckBox("Enable AI Mouse Control (Background Daemon)")
        self.chk_enable_mouse.setFont(QFont("Segoe UI", 11, QFont.Bold))
        self.chk_enable_mouse.setChecked(self.config.get("mouse_enabled", True))
        self.chk_enable_mouse.toggled.connect(self._on_mouse_toggled)
        main_layout.addWidget(self.chk_enable_mouse)

        # ----------------------------------------------------------------------
        # 2. 4-Tab Navigation Workspace
        # ----------------------------------------------------------------------
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

        # TAB 1: Camera & Live View
        self.tab_cam = QWidget()
        self._init_tab_camera()
        self.tabs.addTab(self.tab_cam, "🎮 Camera & View")

        # TAB 2: Speed & Calibration
        self.tab_speed = QWidget()
        self._init_tab_speed()
        self.tabs.addTab(self.tab_speed, "⚡ Speed & ROI")

        # TAB 3: Gestures & Click Delay
        self.tab_gestures = QWidget()
        self._init_tab_gestures()
        self.tabs.addTab(self.tab_gestures, "👆 Gestures & Delay")

        # TAB 4: System & Pro Settings
        self.tab_sys = QWidget()
        self._init_tab_system()
        self.tabs.addTab(self.tab_sys, "⚙️ System & Startup")

        # Bottom note
        lbl_info = QLabel("Closing this window keeps Avexia AirTouch AI Pro running silently in the System Tray.")
        lbl_info.setStyleSheet("color: #668899; font-size: 11px;")
        lbl_info.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(lbl_info)

    def _init_tab_camera(self):
        layout = QVBoxLayout(self.tab_cam)
        layout.setSpacing(14)
        
        # Camera Source Selector
        group_cam = QGroupBox("Camera Source Selector (DroidCam / USB / Webcam)")
        form_layout = QFormLayout(group_cam)
        
        self.combo_cam_type = QComboBox()
        self.combo_cam_type.addItems(["INDEX (USB / Built-in Webcam)", "URL (DroidCam Wi-Fi Stream HTTP URL)"])
        idx_type = 1 if self.config.get("camera_type", "INDEX") == "URL" else 0
        self.combo_cam_type.setCurrentIndex(idx_type)
        self.combo_cam_type.currentIndexChanged.connect(self._on_cam_type_changed)
        form_layout.addRow("Source Type:", self.combo_cam_type)

        # Camera Index selector
        self.combo_cam_idx = QComboBox()
        self.combo_cam_idx.addItems(["0 (Default Built-in / FaceTime HD)", "1 (External USB / DroidCam USB)", "2 (Secondary Camera)"])
        self.combo_cam_idx.setCurrentIndex(self.config.get("camera_index", 0))
        form_layout.addRow("Camera Index:", self.combo_cam_idx)

        # DroidCam URL input
        self.txt_cam_url = QLineEdit(self.config.get("camera_url", "http://192.168.1.100:4747/video"))
        form_layout.addRow("DroidCam URL:", self.txt_cam_url)

        # Connect button
        self.btn_connect_cam = QPushButton("Connect / Reconnect Camera")
        self.btn_connect_cam.clicked.connect(self._on_connect_cam_clicked)
        form_layout.addRow("", self.btn_connect_cam)
        
        self.lbl_cam_status = QLabel("Camera Status: Connected")
        self.lbl_cam_status.setStyleSheet("color: #00CC77; font-weight: bold;")
        form_layout.addRow("", self.lbl_cam_status)
        layout.addWidget(group_cam)

        # Live Preview
        preview_group = QGroupBox("Live Camera View (Optional)")
        preview_layout = QVBoxLayout(preview_group)
        
        self.btn_preview = QPushButton("Show Live Camera Preview")
        self.btn_preview.clicked.connect(self._on_toggle_preview)
        preview_layout.addWidget(self.btn_preview)

        self.lbl_preview = QLabel("Live Preview OFF (Headless Daemon Active)")
        self.lbl_preview.setAlignment(Qt.AlignCenter)
        self.lbl_preview.setMinimumHeight(210)
        self.lbl_preview.setStyleSheet("background-color: #080D14; border: 1px dashed #1B3B4B; border-radius: 8px; color: #558899;")
        preview_layout.addWidget(self.lbl_preview)
        layout.addWidget(preview_group)
        layout.addStretch()

    def _init_tab_speed(self):
        layout = QVBoxLayout(self.tab_speed)
        layout.setSpacing(16)

        # Speed group
        speed_group = QGroupBox("Cursor Speed & Precision Tuning")
        speed_layout = QVBoxLayout(speed_group)

        self.lbl_min_alpha = QLabel(f"Precision Aiming Speed (min_alpha): {self.config.get('min_alpha', 0.06):.2f}")
        self.sld_min_alpha = QSlider(Qt.Horizontal)
        self.sld_min_alpha.setRange(2, 25) # 0.02 to 0.25
        self.sld_min_alpha.setValue(int(self.config.get("min_alpha", 0.06) * 100))
        self.sld_min_alpha.valueChanged.connect(self._on_speed_changed)
        speed_layout.addWidget(self.lbl_min_alpha)
        speed_layout.addWidget(self.sld_min_alpha)

        self.lbl_deadzone = QLabel(f"Anti-Jitter Deadzone: {self.config.get('deadzone', 3.0):.1f} px")
        self.sld_deadzone = QSlider(Qt.Horizontal)
        self.sld_deadzone.setRange(10, 60) # 1.0 px to 6.0 px
        self.sld_deadzone.setValue(int(self.config.get("deadzone", 3.0) * 10))
        self.sld_deadzone.valueChanged.connect(self._on_speed_changed)
        speed_layout.addWidget(self.lbl_deadzone)
        speed_layout.addWidget(self.sld_deadzone)
        layout.addWidget(speed_group)

        # ROI Bounding Box calibration
        roi_group = QGroupBox("Tracking Workspace / ROI Calibration")
        roi_layout = QVBoxLayout(roi_group)
        roi_info = QLabel(
            "Select how the camera Tracking Area maps to your screen.\n"
            "Bottom Taskbar Optimized shifts the box upwards so reaching the bottom taskbar is easy."
        )
        roi_info.setStyleSheet("color: #99AAB3; font-size: 11px;")
        roi_layout.addWidget(roi_info)

        self.combo_roi_preset = QComboBox()
        self.combo_roi_preset.addItems([
            "Bottom Taskbar Optimized (Default: Top 80, Bottom 280)",
            "Centered Desktop (Top 100, Bottom 340)",
            "Wide Screen Reach (Top 60, Bottom 380)"
        ])
        self.combo_roi_preset.currentIndexChanged.connect(self._on_roi_preset_changed)
        roi_layout.addWidget(self.combo_roi_preset)
        layout.addWidget(roi_group)
        layout.addStretch()

    def _init_tab_gestures(self):
        layout = QVBoxLayout(self.tab_gestures)
        layout.setSpacing(16)

        # Click delay group
        delay_group = QGroupBox("Click Delay & Sensitivity Calibration")
        delay_layout = QVBoxLayout(delay_group)

        self.lbl_click_delay = QLabel(f"Click Delay before Drag (click_delay): {self.config.get('click_delay', 0.15):.2f}s")
        self.sld_click_delay = QSlider(Qt.Horizontal)
        self.sld_click_delay.setRange(10, 50) # 0.10s to 0.50s
        self.sld_click_delay.setValue(int(self.config.get("click_delay", 0.15) * 100))
        self.sld_click_delay.valueChanged.connect(self._on_gesture_params_changed)
        delay_layout.addWidget(self.lbl_click_delay)
        delay_layout.addWidget(self.sld_click_delay)

        self.lbl_pinch_thresh = QLabel(f"Pinch Sensitivity Distance (threshold): {self.config.get('pinch_threshold', 0.28):.2f}")
        self.sld_pinch_thresh = QSlider(Qt.Horizontal)
        self.sld_pinch_thresh.setRange(18, 40) # 0.18 to 0.40
        self.sld_pinch_thresh.setValue(int(self.config.get("pinch_threshold", 0.28) * 100))
        self.sld_pinch_thresh.valueChanged.connect(self._on_gesture_params_changed)
        delay_layout.addWidget(self.lbl_pinch_thresh)
        delay_layout.addWidget(self.sld_pinch_thresh)
        layout.addWidget(delay_group)

        # Gestures toggle group
        gest_group = QGroupBox("Active AI Gestures")
        gest_layout = QVBoxLayout(gest_group)

        self.chk_left_click = QCheckBox("Left Click (Thumb + Index Tip Short Pinch)")
        self.chk_left_click.setChecked(self.config.get("left_click_enabled", True))
        self.chk_left_click.toggled.connect(self._on_gestures_toggled)
        gest_layout.addWidget(self.chk_left_click)

        self.chk_right_click = QCheckBox("Right Click (Thumb + Middle Tip Pinch)")
        self.chk_right_click.setChecked(self.config.get("right_click_enabled", True))
        self.chk_right_click.toggled.connect(self._on_gestures_toggled)
        gest_layout.addWidget(self.chk_right_click)

        self.chk_drag = QCheckBox("Drag & Drop (Thumb + Index Tip Held Pinch)")
        self.chk_drag.setChecked(self.config.get("drag_enabled", True))
        self.chk_drag.toggled.connect(self._on_gestures_toggled)
        gest_layout.addWidget(self.chk_drag)

        self.chk_scroll = QCheckBox("Two-Finger Vertical Scroll (Index + Middle Extended Move)")
        self.chk_scroll.setChecked(self.config.get("scroll_enabled", True))
        self.chk_scroll.toggled.connect(self._on_gestures_toggled)
        gest_layout.addWidget(self.chk_scroll)
        layout.addWidget(gest_group)
        layout.addStretch()

    def _init_tab_system(self):
        layout = QVBoxLayout(self.tab_sys)
        layout.setSpacing(16)

        sys_group = QGroupBox("System & OS Integration")
        sys_layout = QVBoxLayout(sys_group)
        self.chk_autostart = QCheckBox("Run on System Startup (Auto-start with OS on Boot)")
        self.chk_autostart.setChecked(self.autostart.is_enabled())
        self.chk_autostart.toggled.connect(self._on_autostart_toggled)
        sys_layout.addWidget(self.chk_autostart)
        layout.addWidget(sys_group)

        pro_group = QGroupBox("Factory Settings & Reset")
        pro_layout = QVBoxLayout(pro_group)
        btn_reset = QPushButton("Reset All Pro Settings to Defaults")
        btn_reset.clicked.connect(self._on_reset_clicked)
        pro_layout.addWidget(btn_reset)
        layout.addWidget(pro_group)
        layout.addStretch()

    def _apply_stylesheet(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #0D131E;
                color: #FFFFFF;
                font-family: 'Segoe UI', sans-serif;
            }
            QTabWidget::pane {
                border: 1px solid #1E2D40;
                border-radius: 8px;
                background-color: #0D131E;
            }
            QTabBar::tab {
                background: #141E2D;
                color: #99AAB3;
                padding: 10px 18px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                margin-right: 4px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background: #1B2C42;
                color: #00FFFF;
                border-bottom: 2px solid #00FFFF;
            }
            QGroupBox {
                border: 1px solid #1E2D40;
                border-radius: 10px;
                margin-top: 10px;
                padding-top: 14px;
                font-weight: bold;
                color: #00CCCC;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 14px;
                padding: 0 5px;
            }
            QSlider::groove:horizontal {
                height: 6px;
                background: #182535;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: #00FFFF;
                width: 14px;
                margin-top: -4px;
                margin-bottom: -4px;
                border-radius: 7px;
            }
            QCheckBox {
                font-size: 13px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border-radius: 4px;
                border: 1px solid #00FFFF;
            }
            QCheckBox::indicator:checked {
                background-color: #00FFFF;
            }
            QPushButton {
                background-color: #162638;
                border: 1px solid #00FFFF;
                color: #00FFFF;
                padding: 9px 16px;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #00FFFF;
                color: #0D131E;
            }
            QLineEdit, QComboBox {
                background-color: #141E2D;
                border: 1px solid #1E2D40;
                border-radius: 6px;
                padding: 6px 10px;
                color: #FFFFFF;
            }
        """)

    def _init_tray(self):
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(create_tray_icon_pixmap())
        self.tray_icon.setToolTip("Avexia AirTouch AI Pro - Running in Background")
        
        tray_menu = QMenu(self)
        act_toggle = QAction("Toggle AI Mouse ON/OFF", self)
        act_toggle.triggered.connect(lambda: self.chk_enable_mouse.setChecked(not self.chk_enable_mouse.isChecked()))
        
        act_show = QAction("Open Control Panel...", self)
        act_show.triggered.connect(self.show_normal_and_raise)
        
        act_exit = QAction("Exit Avexia AirTouch AI Pro", self)
        act_exit.triggered.connect(self._exit_app)
        
        tray_menu.addAction(act_toggle)
        tray_menu.addAction(act_show)
        tray_menu.addSeparator()
        tray_menu.addAction(act_exit)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self._on_tray_activated)
        self.tray_icon.show()

    def show_normal_and_raise(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.DoubleClick:
            self.show_normal_and_raise()

    def _on_mouse_toggled(self, checked):
        self.config.set("mouse_enabled", checked)
        self.status_badge.setText("ACTIVE" if checked else "PAUSED")
        self.status_badge.setStyleSheet(
            "background-color: #00AA55; color: #FFFFFF; padding: 5px 12px; border-radius: 6px;"
            if checked else
            "background-color: #AA5500; color: #FFFFFF; padding: 5px 12px; border-radius: 6px;"
        )

    def _on_cam_type_changed(self, index):
        cam_type = "URL" if index == 1 else "INDEX"
        self.config.set("camera_type", cam_type)

    def _on_connect_cam_clicked(self):
        cam_type = "URL" if self.combo_cam_type.currentIndex() == 1 else "INDEX"
        self.config.set("camera_type", cam_type)
        self.config.set("camera_index", self.combo_cam_idx.currentIndex())
        self.config.set("camera_url", self.txt_cam_url.text().strip())
        self.lbl_cam_status.setText("Camera Status: Connecting...")
        self.lbl_cam_status.setStyleSheet("color: #FFCC00; font-weight: bold;")
        self.service.trigger_camera_reconnect()

    def _on_camera_status(self, connected, message):
        color = "#00CC77" if connected else "#FF4444"
        self.lbl_cam_status.setText(f"Camera Status: {message}")
        self.lbl_cam_status.setStyleSheet(f"color: {color}; font-weight: bold;")

    def _on_speed_changed(self):
        min_alpha = self.sld_min_alpha.value() / 100.0
        deadzone = self.sld_deadzone.value() / 10.0
        self.lbl_min_alpha.setText(f"Precision Aiming Speed (min_alpha): {min_alpha:.2f}")
        self.lbl_deadzone.setText(f"Anti-Jitter Deadzone: {deadzone:.1f} px")
        self.config.set("min_alpha", min_alpha)
        self.config.set("deadzone", deadzone)

    def _on_roi_preset_changed(self, idx):
        if idx == 0:
            self.config.set("roi_top", 80)
            self.config.set("roi_bottom", 280)
        elif idx == 1:
            self.config.set("roi_top", 100)
            self.config.set("roi_bottom", 340)
        elif idx == 2:
            self.config.set("roi_top", 60)
            self.config.set("roi_bottom", 380)

    def _on_gesture_params_changed(self):
        click_delay = self.sld_click_delay.value() / 100.0
        pinch_thresh = self.sld_pinch_thresh.value() / 100.0
        self.lbl_click_delay.setText(f"Click Delay before Drag (click_delay): {click_delay:.2f}s")
        self.lbl_pinch_thresh.setText(f"Pinch Sensitivity Distance (threshold): {pinch_thresh:.2f}")
        self.config.set("click_delay", click_delay)
        self.config.set("pinch_threshold", pinch_thresh)

    def _on_gestures_toggled(self):
        self.config.set("left_click_enabled", self.chk_left_click.isChecked())
        self.config.set("right_click_enabled", self.chk_right_click.isChecked())
        self.config.set("drag_enabled", self.chk_drag.isChecked())
        self.config.set("scroll_enabled", self.chk_scroll.isChecked())

    def _on_autostart_toggled(self, checked):
        if checked:
            self.autostart.enable()
        else:
            self.autostart.disable()

    def _on_reset_clicked(self):
        reply = QMessageBox.question(
            self, "Reset Pro Settings",
            "Are you sure you want to reset all Avexia AirTouch AI Pro settings to factory defaults?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.config.reset_to_defaults()
            self.chk_enable_mouse.setChecked(True)
            self.sld_min_alpha.setValue(6)
            self.sld_deadzone.setValue(30)
            self.sld_click_delay.setValue(15)
            self.sld_pinch_thresh.setValue(28)
            self.chk_scroll.setChecked(True)
            QMessageBox.information(self, "Settings Reset", "All settings reset to defaults successfully.")

    def _on_toggle_preview(self):
        self.preview_active = not self.preview_active
        self.service.set_preview_enabled(self.preview_active)
        if self.preview_active:
            self.btn_preview.setText("Hide Live Camera Preview")
        else:
            self.btn_preview.setText("Show Live Camera Preview")
            self.lbl_preview.setText("Live Preview OFF (Headless Daemon Active)")
            self.lbl_preview.clear()

    def _on_status_updated(self, mode, dist_status):
        if not self.chk_enable_mouse.isChecked():
            self.status_badge.setText("PAUSED")
        else:
            self.status_badge.setText(f"{mode} | {dist_status}")

    def _on_frame_ready(self, qimg: QImage):
        if self.preview_active and not qimg.isNull():
            pix = QPixmap.fromImage(qimg).scaled(
                self.lbl_preview.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
            self.lbl_preview.setPixmap(pix)

    def closeEvent(self, event):
        """Minimize to System Tray instead of exiting."""
        event.ignore()
        self.hide()
        self.tray_icon.showMessage(
            "Avexia AirTouch AI Pro",
            "Running in background. Double-click tray icon to open Control Panel.",
            QSystemTrayIcon.Information, 2500
        )

    def _exit_app(self):
        """Complete application shutdown."""
        print("[SYSTEM] Exiting Avexia AirTouch AI Pro from Tray...")
        self.service.stop()
        self.tray_icon.hide()
        QApplication.quit()
