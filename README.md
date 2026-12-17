# EyeRest v0.2.2 Final

A lightweight Windows eye-rest reminder that runs in the system tray.  
界面支持简体中文、日本語和 English。

## Features

- 25-minute work / 5-minute break by default.
- Configurable work and break durations.
- Full-screen break reminder.
- `Alt + F4` remains available as an emergency exit.
- Pause and resume from the system tray.
- Interface language: Simplified Chinese, Japanese, and English.
- Optional Windows sign-in startup for the current user (no administrator rights required).
- Welcome dialog on manual launch; a short notification on Windows startup.
- Option to hide the welcome dialog on future manual launches.
- Automatic laptop-lid detection is disabled by default because it has not yet been verified across target devices.

## Requirements

- Windows 10 or Windows 11 (64-bit).
- Python 3.12 (64-bit) to build from source.
- Internet connection for the first build, so Python packages can be installed.

End users who download a prebuilt executable from **GitHub Releases** do not need to install Python.

## Build from source

1. Install Python 3.12 (64-bit). Make sure the Python Launcher (`py`) is installed.
2. Download or clone this repository.
3. Open the project folder.
4. Double-click `build_exe.bat`.

The script creates a local `.venv`, installs dependencies, and runs a clean PyInstaller build.

The executable will be created at:

```text
dist/EyeRest_v0.2.2_final.exe
```

You can also build manually:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m PyInstaller --noconfirm --clean EyeRest.spec
```

## Run

1. Start `EyeRest_v0.2.2_final.exe`.
2. The app appears in the Windows notification area (system tray).
3. Right-click the tray icon to pause/resume, start a break, change durations, switch language, configure startup, or quit.

If the tray icon is hidden, open the notification-area overflow menu (the `^` icon) in the Windows taskbar.

## Start with Windows

Use the **Start with Windows / Windows 起動時に自動起動 / 开机自启动** item in the tray menu.

This setting writes an entry to the current Windows user's `Run` registry key (`HKEY_CURRENT_USER`). It does not require administrator privileges. Disable the option from the same tray menu to remove the entry.

## Data and privacy

- The app does not require an online account or a network connection to perform its core functions.
- The app stores the welcome-window preference using local Qt application settings.
- Enabling startup creates a local per-user Windows startup registry entry.
- No analytics or telemetry are intentionally included.

## Safety and control

EyeRest is a reminder, not a system lock. It does not intentionally disable the keyboard or prevent normal emergency exit. `Alt + F4` can close the break window.

## Project structure

```text
EyeRest_v0.2.2_final/
├── main.py
├── requirements.txt
├── EyeRest.spec
├── build_exe.bat
├── README.md
├── LICENSE
└── .gitignore
```

## Release packaging

For GitHub:

- Commit the source files in the project root.
- Do not commit `.venv/`, `build/`, `dist/`, `__pycache__/`, or `.pyc` files.
- Publish the built `.exe` as an asset attached to a GitHub Release.
- Use the tag `v0.2.2` for this version.

## License

This project is released under the MIT License. See [LICENSE](LICENSE).
