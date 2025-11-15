"""
Script build app bằng cx_Freeze
Tạo file .exe từ main.py
"""
import os
import sys
from cx_Freeze import setup, Executable
from pathlib import Path


def get_project_root():
    """Lấy thư mục root của project"""
    return Path(__file__).parent.absolute()


# Cấu hình build
project_root = get_project_root()
build_exe_options = {
    "packages": [
        "PySide6",
        "core",
        "gui",
        "TTS",
        "faster_whisper",
        "torch",
        "numpy",
        "scipy",
        "librosa",
        "transformers",
        "huggingface_hub",
    ],
    "excludes": [
        "tkinter",
        "matplotlib",
        "pandas",
        "jupyter",
        "IPython",
        "test",
        "tests",
        "unittest",
    ],
    "include_files": [
        # Include thư mục ffmpeg
        (str(project_root / "ffmpeg"), "ffmpeg"),
        # Include thư mục models (chỉ cấu trúc, không có models)
        (str(project_root / "models" / ".gitkeep"), "models/.gitkeep"),
    ],
    "include_msvcrt": True,  # Include Visual C++ runtime
    "optimize": 2,  # Optimization level
    "build_exe": str(project_root / "build_output" / "cxfreeze"),
}

# Executable
executables = [
    Executable(
        script=str(project_root / "main.py"),
        base="Win32GUI" if sys.platform == "win32" else None,  # Không hiển thị console
        target_name="MultilingualVoiceStudio.exe",
        icon=None,  # Có thể thêm icon sau
    )
]

setup(
    name="MultilingualVoiceStudio",
    version="1.0.0",
    description="Multilingual Voice Studio - TTS và ASR",
    options={"build_exe": build_exe_options},
    executables=executables,
)

