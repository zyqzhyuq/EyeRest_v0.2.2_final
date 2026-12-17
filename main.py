import sys
import os
import ctypes
import uuid
from ctypes import wintypes

from PySide6.QtCore import Qt, QTimer, QAbstractNativeEventFilter, QSettings
from PySide6.QtGui import QAction, QFont
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QVBoxLayout,
    QSystemTrayIcon,
    QMenu,
    QStyle,
    QInputDialog,
    QMessageBox,
    QCheckBox,
)

APP_NAME = "EyeRest"
WORK_MINUTES_DEFAULT = 25
REST_MINUTES_DEFAULT = 5

LANGUAGES = {
    "zh": {
        "status_running": "运行中", "status_prefix": "状态：", "paused": "计时已手动暂停",
        "working": "距离休息还有 {time}", "resting": "正在休息", "lid_closed": "笔记本已合盖，计时暂停",
        "pause": "暂停计时", "resume": "继续计时", "rest_now": "立即休息",
        "work_time": "设置工作时间", "rest_time": "设置休息时间", "language": "语言 / Language",
        "quit": "退出 EyeRest", "rest_title": "TIME TO REST", "rest_message": "请看看远处，让眼睛放松一下",
        "emergency": "按 Alt + F4 可紧急退出", "lid_pause": "检测到笔记本合盖，休息计时已暂停",
        "work_dialog": "工作时间", "work_prompt": "工作时间（分钟）：", "rest_dialog": "休息时间",
        "rest_prompt": "休息时间（分钟）：", "rest_block_pause": "休息期间不能从托盘暂停；可用 Alt+F4 紧急退出。",
        "rest_ended": "休息界面已提前关闭，工作计时已重新开始。", "tray_unavailable": "当前 Windows 会话没有可用的系统托盘。",
        "lid_warning_title": "合盖检测不可用", "lid_warning": "合盖检测暂不可用；手动暂停功能仍可使用。",
        "autostart": "开机自启动", "welcome_title": "欢迎使用 EyeRest！", "welcome_body": "EyeRest 已在系统托盘运行。工作时间结束后会提醒你休息。", "welcome_no_show": "不再显示启动欢迎窗口", "startup_notice": "EyeRest 已随 Windows 启动并在后台运行。", "autostart_on": "已开启开机自启动", "autostart_off": "已关闭开机自启动", "autostart_error": "无法设置开机自启动：{error}",
    },
    "ja": {
        "status_running": "実行中", "status_prefix": "状態：", "paused": "タイマーは手動で一時停止中",
        "working": "休憩まであと {time}", "resting": "休憩中", "lid_closed": "ノートPCの蓋が閉じているため一時停止中",
        "pause": "タイマーを一時停止", "resume": "タイマーを再開", "rest_now": "今すぐ休憩",
        "work_time": "作業時間を設定", "rest_time": "休憩時間を設定", "language": "言語 / Language",
        "quit": "EyeRest を終了", "rest_title": "休憩時間です", "rest_message": "遠くを見て、目を休ませましょう",
        "emergency": "Alt + F4 で緊急終了できます", "lid_pause": "蓋が閉じているため休憩タイマーを一時停止中",
        "work_dialog": "作業時間", "work_prompt": "作業時間（分）：", "rest_dialog": "休憩時間",
        "rest_prompt": "休憩時間（分）：", "rest_block_pause": "休憩中はトレイから一時停止できません。緊急終了は Alt+F4 を使用してください。",
        "rest_ended": "休憩画面が閉じられました。作業タイマーを再開しました。", "tray_unavailable": "この Windows セッションではシステムトレイを利用できません。",
        "lid_warning_title": "蓋の検出は利用できません", "lid_warning": "蓋の自動検出は現在無効です。手動一時停止は利用できます。",
        "autostart": "Windows 起動時に自動起動", "welcome_title": "EyeRest へようこそ！", "welcome_body": "EyeRest はシステムトレイで実行中です。作業時間が終わると休憩をお知らせします。", "welcome_no_show": "次回からウェルカム画面を表示しない", "startup_notice": "EyeRest は Windows と一緒に起動し、バックグラウンドで実行中です。", "autostart_on": "自動起動を有効にしました", "autostart_off": "自動起動を無効にしました", "autostart_error": "自動起動を設定できません：{error}",
    },
    "en": {
        "status_running": "Running", "status_prefix": "Status: ", "paused": "Timer paused manually",
        "working": "Time until break: {time}", "resting": "Resting", "lid_closed": "Laptop lid closed; timer paused",
        "pause": "Pause timer", "resume": "Resume timer", "rest_now": "Rest now",
        "work_time": "Set work duration", "rest_time": "Set break duration", "language": "Language / 言語",
        "quit": "Quit EyeRest", "rest_title": "TIME TO REST", "rest_message": "Look into the distance and relax your eyes",
        "emergency": "Press Alt + F4 for emergency exit", "lid_pause": "Laptop lid detected closed; break timer paused",
        "work_dialog": "Work duration", "work_prompt": "Work duration (minutes):", "rest_dialog": "Break duration",
        "rest_prompt": "Break duration (minutes):", "rest_block_pause": "The timer cannot be paused from the tray during a break. Press Alt+F4 for emergency exit.",
        "rest_ended": "The break window was closed early. The work timer has restarted.", "tray_unavailable": "The system tray is unavailable in this Windows session.",
        "lid_warning_title": "Lid detection unavailable", "lid_warning": "Automatic lid detection is currently disabled. Manual pause is still available.",
        "autostart": "Start with Windows", "welcome_title": "Welcome to EyeRest!", "welcome_body": "EyeRest is running in the system tray. It will remind you to take a break when your work session ends.", "welcome_no_show": "Do not show this welcome window again", "startup_notice": "EyeRest started with Windows and is running in the background.", "autostart_on": "Startup with Windows enabled", "autostart_off": "Startup with Windows disabled", "autostart_error": "Could not change startup setting: {error}",
    },
}

# Keep automatic lid detection disabled until the Windows notification values
# are verified on the target laptop. Manual tray pause remains available.
ENABLE_LID_DETECTION = False

# Windows power notification: lid switch state changed.
GUID_LIDSWITCH_STATE_CHANGE = uuid.UUID(
    "{BA3E0F4D-B817-4094-A2D1-D56379E6A0F3}"
)
WM_POWERBROADCAST = 0x0218
PBT_POWERSETTINGCHANGE = 0x8013
DEVICE_NOTIFY_WINDOW_HANDLE = 0x00000000


class GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wintypes.DWORD),
        ("Data2", wintypes.WORD),
        ("Data3", wintypes.WORD),
        ("Data4", ctypes.c_ubyte * 8),
    ]


def uuid_to_guid(value):
    return GUID.from_buffer_copy(value.bytes_le)


class POWERBROADCAST_SETTING(ctypes.Structure):
    # Data is a variable-length field in the Windows structure. We only read
    # its first byte, after checking DataLength.
    _fields_ = [
        ("PowerSetting", GUID),
        ("DataLength", wintypes.DWORD),
        ("Data", ctypes.c_ubyte * 1),
    ]


class MSG(ctypes.Structure):
    _fields_ = [
        ("hwnd", wintypes.HWND),
        ("message", wintypes.UINT),
        ("wParam", wintypes.WPARAM),
        ("lParam", wintypes.LPARAM),
        ("time", wintypes.DWORD),
        ("pt_x", ctypes.c_long),
        ("pt_y", ctypes.c_long),
    ]


class LidEventFilter(QAbstractNativeEventFilter):
    """Reads Windows WM_POWERBROADCAST lid-state notifications."""

    def __init__(self, callback):
        super().__init__()
        self.callback = callback
        self.target_guid = uuid_to_guid(GUID_LIDSWITCH_STATE_CHANGE)

    def nativeEventFilter(self, event_type, message):
        try:
            # PySide6 exposes the native MSG pointer as an integer-like value.
            address = int(message)
            if not address:
                return False, 0

            msg = ctypes.cast(
                ctypes.c_void_p(address), ctypes.POINTER(MSG)
            ).contents

            if (
                msg.message == WM_POWERBROADCAST
                and msg.wParam == PBT_POWERSETTINGCHANGE
                and msg.lParam
            ):
                setting = ctypes.cast(
                    ctypes.c_void_p(msg.lParam),
                    ctypes.POINTER(POWERBROADCAST_SETTING),
                ).contents

                actual_guid = ctypes.string_at(
                    ctypes.addressof(setting.PowerSetting), ctypes.sizeof(GUID)
                )
                expected_guid = ctypes.string_at(
                    ctypes.addressof(self.target_guid), ctypes.sizeof(GUID)
                )

                if actual_guid == expected_guid and setting.DataLength >= 1:
                    # Microsoft GUID_LIDSWITCH_STATE_CHANGE: 0 = closed, 1 = open.
                    is_closed = (setting.Data[0] == 0)
                    self.callback(is_closed)
        except (ValueError, TypeError, OSError, ctypes.ArgumentError):
            # Never allow malformed/unexpected native messages to crash Qt.
            pass
        except Exception:
            # Native event filters must not leak Python exceptions into Qt.
            pass

        return False, 0


class RestWindow(QWidget):
    def __init__(self, seconds, on_finished, is_lid_closed, translate):
        super().__init__()
        self.remaining = int(seconds)
        self.on_finished = on_finished
        self.is_lid_closed = is_lid_closed
        self.translate = translate
        self.finished_normally = False

        self.setWindowTitle("EyeRest - Rest")
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setStyleSheet("QWidget { background: #101827; color: #f8fafc; } QLabel#subtle { color: #aab6c8; }")

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title = QLabel()
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        self.clock = QLabel()
        self.clock.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.clock.setFont(QFont("Consolas", 64, QFont.Weight.Bold))
        self.message = QLabel()
        self.message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.message.setFont(QFont("Microsoft YaHei", 18))
        self.status = QLabel()
        self.status.setObjectName("subtle")
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.title)
        layout.addSpacing(28)
        layout.addWidget(self.clock)
        layout.addSpacing(20)
        layout.addWidget(self.message)
        layout.addSpacing(28)
        layout.addWidget(self.status)

        self.update_clock()
        self.set_language()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(1000)

    def set_language(self):
        self.title.setText(self.translate("rest_title"))
        self.message.setText(self.translate("rest_message"))
        self.update_lid_state()

    def update_clock(self):
        minutes, seconds = divmod(max(0, self.remaining), 60)
        self.clock.setText(f"{minutes:02d}:{seconds:02d}")

    def update_lid_state(self):
        self.status.setText(self.translate("lid_pause") if self.is_lid_closed() else self.translate("emergency"))

    def tick(self):
        if self.is_lid_closed():
            self.update_lid_state()
            return
        self.remaining -= 1
        self.update_clock()
        if self.remaining <= 0:
            self.finished_normally = True
            self.close()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_F4 and event.modifiers() & Qt.KeyboardModifier.AltModifier:
            self.close()
            return
        super().keyPressEvent(event)

    def closeEvent(self, event):
        self.timer.stop()
        event.accept()
        callback = self.on_finished
        self.on_finished = None
        if callback:
            callback(self.finished_normally)


def startup_command():
    """Return a per-user startup command; use pythonw when running from source."""
    if getattr(sys, "frozen", False):
        return f'"{os.path.abspath(sys.executable)}" --startup'
    python_exe = os.path.abspath(sys.executable)
    pythonw = os.path.join(os.path.dirname(python_exe), "pythonw.exe")
    if os.path.exists(pythonw):
        python_exe = pythonw
    script = os.path.abspath(sys.argv[0])
    return f'"{python_exe}" "{script}" --startup'

def get_autostart_enabled():
    if sys.platform != "win32":
        return False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_READ) as key:
            value, _ = winreg.QueryValueEx(key, APP_NAME)
        return "--startup" in value
    except (OSError, FileNotFoundError):
        return False

def set_autostart_enabled(enabled):
    if sys.platform != "win32":
        raise OSError("Windows only")
    import winreg
    path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, path, 0, winreg.KEY_SET_VALUE) as key:
        if enabled:
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, startup_command())
        else:
            try:
                winreg.DeleteValue(key, APP_NAME)
            except FileNotFoundError:
                pass


class EyeRest:
    def __init__(self, app):
        self.app = app
        self.app.setQuitOnLastWindowClosed(False)
        self.language = "zh"
        self.settings = QSettings("EyeRest", "EyeRest")
        self.is_startup_launch = "--startup" in sys.argv[1:]

        self.work_seconds = WORK_MINUTES_DEFAULT * 60
        self.rest_seconds = REST_MINUTES_DEFAULT * 60
        self.remaining = self.work_seconds
        self.paused_by_user = False
        self.lid_closed = False
        self.resting = False
        self.rest_window = None
        self.quitting = False

        self.power_notification_handle = None
        self.lid_filter = None
        self.notification_window = None
        self.lid_registration_error = None

        # Create the native window before subscribing to Windows power events.
        self.notification_window = QWidget()
        self.notification_window.setWindowTitle("EyeRest power notification host")
        self.notification_window.winId()
        self.register_lid_notifications()

        self.timer = QTimer()
        self.timer.timeout.connect(self.tick)
        self.timer.start(1000)

        self.tray = QSystemTrayIcon(self.app)
        self.tray.setIcon(
            self.app.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon)
        )
        self.tray.setToolTip("EyeRest")

        self.menu = QMenu()
        self.status_action = QAction(self.menu)
        self.status_action.setEnabled(False)
        self.menu.addAction(self.status_action)
        self.menu.addSeparator()
        self.pause_action = QAction(self.menu)
        self.pause_action.triggered.connect(self.toggle_pause)
        self.menu.addAction(self.pause_action)
        self.rest_action = QAction(self.menu)
        self.rest_action.triggered.connect(self.start_rest)
        self.menu.addAction(self.rest_action)
        self.work_time_action = QAction(self.menu)
        self.work_time_action.triggered.connect(self.set_work_time)
        self.menu.addAction(self.work_time_action)
        self.rest_time_action = QAction(self.menu)
        self.rest_time_action.triggered.connect(self.set_rest_time)
        self.menu.addAction(self.rest_time_action)
        self.menu.addSeparator()
        self.language_menu = self.menu.addMenu("")
        self.language_actions = {}
        for code, label in (("zh", "简体中文"), ("ja", "日本語"), ("en", "English")):
            action = QAction(label, self.language_menu)
            action.setCheckable(True)
            action.triggered.connect(lambda checked=False, lang=code: self.set_language(lang))
            self.language_menu.addAction(action)
            self.language_actions[code] = action
        self.menu.addSeparator()
        self.autostart_action = QAction(self.menu)
        self.autostart_action.setCheckable(True)
        self.autostart_action.setChecked(get_autostart_enabled())
        self.autostart_action.toggled.connect(self.toggle_autostart)
        self.menu.addAction(self.autostart_action)
        self.menu.addSeparator()
        self.quit_action = QAction(self.menu)
        self.quit_action.triggered.connect(self.quit)
        self.menu.addAction(self.quit_action)
        self.apply_language()

        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(self.tray_clicked)
        self.tray.show()
        self.refresh_status()
        QTimer.singleShot(450, self.show_launch_message)

        # Show warnings only after the tray icon exists.
        if self.lid_registration_error:
            self.tray_message("合盖检测不可用", self.lid_registration_error)

    def show_launch_message(self):
        if self.quitting:
            return
        if self.is_startup_launch:
            self.tray_message(APP_NAME, self.t("startup_notice"))
            return
        if not self.settings.value("show_welcome", True, type=bool):
            return

        box = QMessageBox()
        box.setWindowTitle(APP_NAME)
        box.setIcon(QMessageBox.Icon.Information)
        box.setText(self.t("welcome_title"))
        box.setInformativeText(self.t("welcome_body"))
        checkbox = QCheckBox(self.t("welcome_no_show"))
        box.setCheckBox(checkbox)
        box.setStandardButtons(QMessageBox.StandardButton.Ok)
        box.exec()
        if checkbox.isChecked():
            self.settings.setValue("show_welcome", False)

    def toggle_autostart(self, enabled):
        try:
            set_autostart_enabled(enabled)
            self.tray_message(APP_NAME, self.t("autostart_on" if enabled else "autostart_off"))
        except Exception as exc:
            self.autostart_action.blockSignals(True)
            self.autostart_action.setChecked(not enabled)
            self.autostart_action.blockSignals(False)
            self.tray_message(APP_NAME, self.t("autostart_error").format(error=exc))

    def t(self, key):
        return LANGUAGES[self.language][key]

    def set_language(self, language):
        if language not in LANGUAGES:
            return
        self.language = language
        self.apply_language()
        if self.rest_window is not None:
            self.rest_window.set_language()

    def apply_language(self):
        self.status_action.setText(self.t("status_prefix") + self.get_status())
        self.pause_action.setText(self.t("resume") if self.paused_by_user else self.t("pause"))
        self.rest_action.setText(self.t("rest_now"))
        self.work_time_action.setText(self.t("work_time"))
        self.rest_time_action.setText(self.t("rest_time"))
        self.language_menu.setTitle(self.t("language"))
        self.quit_action.setText(self.t("quit"))
        self.autostart_action.setText(self.t("autostart"))
        for code, action in self.language_actions.items():
            action.setChecked(code == self.language)
        self.tray.setToolTip("EyeRest")

    def register_lid_notifications(self):
        if not ENABLE_LID_DETECTION:
            self.lid_registration_error = None
            return

        if sys.platform != "win32":
            self.lid_registration_error = "合盖通知仅支持 Windows。"
            return

        try:
            user32 = ctypes.WinDLL("user32", use_last_error=True)
            register = user32.RegisterPowerSettingNotification
            register.restype = wintypes.HANDLE
            register.argtypes = [
                wintypes.HANDLE,
                ctypes.POINTER(GUID),
                wintypes.DWORD,
            ]

            guid = uuid_to_guid(GUID_LIDSWITCH_STATE_CHANGE)
            hwnd = wintypes.HWND(int(self.notification_window.winId()))
            handle = register(hwnd, ctypes.byref(guid), DEVICE_NOTIFY_WINDOW_HANDLE)

            if not handle:
                error_code = ctypes.get_last_error()
                self.lid_registration_error = (
                    "Windows 未能注册合盖通知。"
                    f" Windows 错误代码：{error_code}。"
                    "部分设备或固件可能不提供合盖状态通知。"
                )
                return

            self.power_notification_handle = handle
            self.lid_filter = LidEventFilter(self.on_lid_changed)
            self.app.installNativeEventFilter(self.lid_filter)
        except Exception as exc:
            self.lid_registration_error = f"合盖检测初始化失败：{exc}"
            self.cleanup_power_notifications()

    def on_lid_changed(self, is_closed):
        if self.quitting:
            return
        self.lid_closed = bool(is_closed)
        self.refresh_status()
        if self.rest_window:
            self.rest_window.update_lid_state()

    def cleanup_power_notifications(self):
        if self.lid_filter is not None:
            try:
                self.app.removeNativeEventFilter(self.lid_filter)
            except Exception:
                pass
            self.lid_filter = None

        if self.power_notification_handle:
            try:
                user32 = ctypes.WinDLL("user32", use_last_error=True)
                unregister = user32.UnregisterPowerSettingNotification
                unregister.restype = wintypes.BOOL
                unregister.argtypes = [wintypes.HANDLE]
                unregister(self.power_notification_handle)
            except Exception:
                pass
            self.power_notification_handle = None

        if self.notification_window is not None:
            try:
                self.notification_window.close()
                self.notification_window.deleteLater()
            except Exception:
                pass
            self.notification_window = None

    def tray_message(self, title, message):
        self.tray.showMessage(
            title,
            message,
            QSystemTrayIcon.MessageIcon.Information,
            3000,
        )

    def tray_clicked(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.tray_message(APP_NAME, self.get_status())

    def get_status(self):
        if self.lid_closed:
            return self.t("lid_closed")
        if self.resting:
            return self.t("resting")
        if self.paused_by_user:
            return self.t("paused")
        minutes, seconds = divmod(max(0, self.remaining), 60)
        return self.t("working").format(time=f"{minutes:02d}:{seconds:02d}")

    def refresh_status(self):
        if hasattr(self, "status_action"):
            self.status_action.setText(self.t("status_prefix") + self.get_status())

    def tick(self):
        if self.lid_closed or self.paused_by_user:
            self.refresh_status()
            return
        if self.resting:
            # RestWindow owns the rest countdown.
            return

        self.remaining -= 1
        if self.remaining <= 0:
            self.start_rest()
        self.refresh_status()

    def toggle_pause(self):
        if self.resting:
            self.tray_message(
                APP_NAME,
                self.t("rest_block_pause"),
            )
            return

        self.paused_by_user = not self.paused_by_user
        self.pause_action.setText(self.t("resume") if self.paused_by_user else self.t("pause"))
        self.refresh_status()

    def start_rest(self):
        if self.resting or self.lid_closed or self.quitting:
            return

        self.resting = True
        self.rest_window = RestWindow(
            self.rest_seconds,
            self.end_rest,
            lambda: self.lid_closed,
            self.t,
        )
        self.rest_window.showFullScreen()
        self.rest_window.raise_()
        self.rest_window.activateWindow()
        self.refresh_status()

    def end_rest(self, completed):
        self.resting = False
        self.rest_window = None
        self.remaining = self.work_seconds
        self.refresh_status()

        if not completed and not self.quitting:
            self.tray_message(
                APP_NAME,
                self.t("rest_ended"),
            )

    def set_work_time(self):
        value, ok = QInputDialog.getInt(
            None,
            self.t("work_dialog"),
            self.t("work_prompt"),
            self.work_seconds // 60,
            1,
            240,
        )
        if ok:
            self.work_seconds = value * 60
            self.remaining = self.work_seconds
            self.refresh_status()

    def set_rest_time(self):
        value, ok = QInputDialog.getInt(
            None,
            self.t("rest_dialog"),
            self.t("rest_prompt"),
            self.rest_seconds // 60,
            1,
            60,
        )
        if ok:
            self.rest_seconds = value * 60
            self.refresh_status()

    def quit(self):
        if self.quitting:
            return
        self.quitting = True
        self.timer.stop()

        if self.rest_window is not None:
            window = self.rest_window
            self.rest_window = None
            window.close()

        self.cleanup_power_notifications()
        self.tray.hide()
        self.app.quit()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)

    if not QSystemTrayIcon.isSystemTrayAvailable():
        QMessageBox.critical(
            None,
            APP_NAME,
            LANGUAGES["zh"]["tray_unavailable"],
        )
        return 1

    program = EyeRest(app)
    # Keep a strong reference for the full Qt event-loop lifetime.
    app._eyerest_program = program
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
