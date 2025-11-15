"""
Utility functions - Hàm tiện ích
"""
import os
import sys


def get_app_dir():
    """
    Lấy thư mục chứa ứng dụng
    - Nếu là frozen app (PyInstaller/Nuitka): trả về thư mục executable
    - Nếu là development: trả về thư mục root của project
    """
    if getattr(sys, 'frozen', False):
        # PyInstaller: _MEIPASS là temp folder, sys.executable là exe location
        return os.path.dirname(sys.executable)
    else:
        # Development mode: lấy thư mục root (2 level lên từ core/)
        current_file = os.path.abspath(__file__)
        # core/utils.py -> core/ -> root/
        return os.path.dirname(os.path.dirname(current_file))


def get_ffmpeg_path():
    """
    Tìm đường dẫn đến ffmpeg
    - Windows: Ưu tiên thư mục ffmpeg/ trong app, sau đó PATH system
    - macOS/Linux: Chỉ tìm trong PATH system (không bundle)
    """
    app_dir = get_app_dir()
    
    # Trên Windows, thử tìm trong thư mục ffmpeg/ của app
    if os.name == 'nt':  # Windows
        ffmpeg_exe = os.path.join(app_dir, "ffmpeg", "ffmpeg.exe")
        if os.path.exists(ffmpeg_exe):
            return ffmpeg_exe
    
    # Trên macOS/Linux hoặc nếu không tìm thấy trên Windows
    # Tìm trong PATH system
    import shutil
    ffmpeg_path = shutil.which("ffmpeg")
    if ffmpeg_path:
        return ffmpeg_path
    
    # Không tìm thấy
    if os.name == 'nt':  # Windows
        raise FileNotFoundError(
            f"Không tìm thấy ffmpeg.exe. "
            f"Đã tìm trong: {os.path.join(app_dir, 'ffmpeg')} và PATH system.\n"
            f"Cài đặt FFmpeg: https://ffmpeg.org/download.html"
        )
    else:  # macOS/Linux
        raise FileNotFoundError(
            f"Không tìm thấy ffmpeg trong PATH system.\n"
            f"Trên macOS, cài đặt: brew install ffmpeg\n"
            f"Trên Linux, cài đặt: sudo apt install ffmpeg (Ubuntu/Debian) hoặc sudo yum install ffmpeg (RHEL/CentOS)"
        )


def get_ffprobe_path():
    """
    Tìm đường dẫn đến ffprobe
    - Windows: Ưu tiên thư mục ffmpeg/ trong app, sau đó PATH system
    - macOS/Linux: Chỉ tìm trong PATH system (không bundle)
    """
    app_dir = get_app_dir()
    
    # Trên Windows, thử tìm trong thư mục ffmpeg/ của app
    if os.name == 'nt':  # Windows
        ffprobe_exe = os.path.join(app_dir, "ffmpeg", "ffprobe.exe")
        if os.path.exists(ffprobe_exe):
            return ffprobe_exe
    
    # Trên macOS/Linux hoặc nếu không tìm thấy trên Windows
    # Tìm trong PATH system
    import shutil
    ffprobe_path = shutil.which("ffprobe")
    if ffprobe_path:
        return ffprobe_path
    
    # Không tìm thấy
    if os.name == 'nt':  # Windows
        raise FileNotFoundError(
            f"Không tìm thấy ffprobe.exe. "
            f"Đã tìm trong: {os.path.join(app_dir, 'ffmpeg')} và PATH system.\n"
            f"Cài đặt FFmpeg: https://ffmpeg.org/download.html"
        )
    else:  # macOS/Linux
        raise FileNotFoundError(
            f"Không tìm thấy ffprobe trong PATH system.\n"
            f"Trên macOS, cài đặt: brew install ffmpeg\n"
            f"Trên Linux, cài đặt: sudo apt install ffmpeg (Ubuntu/Debian) hoặc sudo yum install ffmpeg (RHEL/CentOS)"
        )


def get_ffplay_path():
    """
    Tìm đường dẫn đến ffplay
    - Windows: Ưu tiên thư mục ffmpeg/ trong app, sau đó PATH system
    - macOS/Linux: Chỉ tìm trong PATH system (không bundle)
    - Không bắt buộc, chỉ cần ffmpeg và ffprobe
    """
    app_dir = get_app_dir()
    
    # Trên Windows, thử tìm trong thư mục ffmpeg/ của app
    if os.name == 'nt':  # Windows
        ffplay_exe = os.path.join(app_dir, "ffmpeg", "ffplay.exe")
        if os.path.exists(ffplay_exe):
            return ffplay_exe
    
    # Trên macOS/Linux hoặc nếu không tìm thấy trên Windows
    # Tìm trong PATH system
    import shutil
    ffplay_path = shutil.which("ffplay")
    if ffplay_path:
        return ffplay_path
    
    # Không tìm thấy (không bắt buộc, chỉ cần ffmpeg và ffprobe)
    return None


def get_models_dir():
    """
    Lấy đường dẫn thư mục models trong app
    Tự động tạo thư mục nếu chưa tồn tại
    """
    app_dir = get_app_dir()
    models_dir = os.path.join(app_dir, "models")
    
    # Tạo thư mục nếu chưa có
    os.makedirs(models_dir, exist_ok=True)
    
    return models_dir

