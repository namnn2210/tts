"""
Main entry point cho ứng dụng Multilingual Voice Studio
"""
import os
import sys

# Set biến môi trường TRƯỚC KHI import bất kỳ module nào
# Điều này đảm bảo Coqui TTS và các library khác sử dụng thư mục models của chúng ta
from core.utils import get_models_dir

_models_dir = get_models_dir()
_tts_models_dir = os.path.join(_models_dir, "coqui-tts")
os.makedirs(_tts_models_dir, exist_ok=True)

# Set TTS_HOME - Coqui TTS sử dụng biến này để xác định thư mục models
# QUAN TRỌNG: Phải set TRƯỚC KHI import TTS
os.environ["TTS_HOME"] = _tts_models_dir

# Tự động accept Terms of Service của Coqui TTS (không cần gõ "y")
# Biến này sẽ tự động confirm khi Coqui TTS hỏi xác nhận
os.environ["COQUI_TOS_AGREED"] = "1"

# Set các biến môi trường cho Hugging Face (Coqui TTS sử dụng HF Hub)
os.environ["HF_HOME"] = _tts_models_dir
os.environ["HUGGINGFACE_HUB_CACHE"] = os.path.join(_tts_models_dir, "hub")
os.environ["TRANSFORMERS_CACHE"] = os.path.join(_tts_models_dir, "transformers")

# Set XDG_DATA_HOME (một số library sử dụng biến này)
os.environ["XDG_DATA_HOME"] = _tts_models_dir

# Tự động accept khi Hugging Face hỏi xác nhận (nếu có)
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"

# Tạo các thư mục con
os.makedirs(os.environ["HUGGINGFACE_HUB_CACHE"], exist_ok=True)
os.makedirs(os.environ["TRANSFORMERS_CACHE"], exist_ok=True)

# Monkey-patch input() để tự động trả về "y" khi Coqui TTS/Hugging Face hỏi xác nhận
# Điều này đảm bảo không cần phải gõ "y" thủ công
import builtins
_original_input = builtins.input

def _auto_confirm_input(prompt=""):
    """Tự động trả về 'y' khi được hỏi xác nhận từ Coqui TTS hoặc Hugging Face"""
    prompt_lower = prompt.lower() if prompt else ""
    
    # Kiểm tra các từ khóa thường xuất hiện trong prompt xác nhận
    confirm_keywords = [
        "accept", "agree", "yes", "y/n", "continue", "proceed",
        "terms of service", "license", "download", "confirm"
    ]
    
    if any(keyword in prompt_lower for keyword in confirm_keywords):
        # In prompt và tự động trả về "y"
        print(f"{prompt}y")
        return "y"
    
    # Nếu không phải prompt xác nhận, sử dụng input() gốc
    return _original_input(prompt)

# Patch input() để tự động confirm
builtins.input = _auto_confirm_input

# Debug: In ra thư mục models sẽ được sử dụng (có thể comment lại sau)
# print(f"[DEBUG] TTS_HOME = {os.environ.get('TTS_HOME')}")
# print(f"[DEBUG] Models directory = {_tts_models_dir}")

# Bây giờ mới import các module khác
from PySide6.QtWidgets import QApplication
from gui.main_window import MainWindow


def main():
    """Hàm main"""
    app = QApplication(sys.argv)
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

