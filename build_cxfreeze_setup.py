"""
Setup script để build app bằng cx_Freeze
Chạy: python build_cxfreeze_setup.py build
"""
import sys
import os
from pathlib import Path
from cx_Freeze import setup, Executable

# Lấy thư mục root
project_root = Path(__file__).parent.absolute()

# Packages cần include
packages = [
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
    "ctypes",
    "multiprocessing",
]

# Files cần include
include_files = []

# Include thư mục ffmpeg
ffmpeg_dir = project_root / "ffmpeg"
if ffmpeg_dir.exists():
    include_files.append((str(ffmpeg_dir), "ffmpeg"))
    print(f"✓ Include FFmpeg: {ffmpeg_dir}")

# Include thư mục models (chỉ cấu trúc)
models_dir = project_root / "models"
if models_dir.exists():
    # Chỉ include .gitkeep, không include models
    gitkeep = models_dir / ".gitkeep"
    if gitkeep.exists():
        include_files.append((str(gitkeep), "models/.gitkeep"))
        print(f"✓ Include models structure: {models_dir}")

# Exclude các packages không cần thiết
excludes = [
    "tkinter",
    "matplotlib",
    "pandas",
    "jupyter",
    "IPython",
    "test",
    "tests",
    "unittest",
    "pydoc",
    "doctest",
]

# Build options
build_exe_options = {
    "packages": packages,
    "excludes": excludes,
    "include_files": include_files,
    "include_msvcrt": True,
    "optimize": 2,
    "build_exe": str(project_root / "build_output" / "cxfreeze"),
    "zip_include_packages": ["encodings", "importlib"],
    "zip_exclude_packages": [],
}

# Executable
executables = [
    Executable(
        script=str(project_root / "main.py"),
        base="Win32GUI" if sys.platform == "win32" else None,
        target_name="MultilingualVoiceStudio.exe",
        icon=None,
    )
]

setup(
    name="MultilingualVoiceStudio",
    version="1.0.0",
    description="Multilingual Voice Studio - TTS và ASR",
    options={"build_exe": build_exe_options},
    executables=executables,
)

