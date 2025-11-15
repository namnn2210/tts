"""
TTS Engine - Coqui TTS (XTTS-v2 + model tiếng Việt) cho tab Voice Clone
"""
import os
from typing import Optional
from core.utils import get_models_dir

# Lưu ý: Biến môi trường đã được set trong main.py TRƯỚC KHI import module này
# Đây chỉ là fallback nếu module được import trực tiếp
_models_dir = get_models_dir()
_tts_models_dir = os.path.join(_models_dir, "coqui-tts")
os.makedirs(_tts_models_dir, exist_ok=True)

# Đảm bảo TTS_HOME được set (override nếu đã có)
os.environ["TTS_HOME"] = _tts_models_dir

# Tự động accept Terms of Service của Coqui TTS
os.environ["COQUI_TOS_AGREED"] = "1"

# Set các biến môi trường cho Hugging Face
os.environ["HF_HOME"] = _tts_models_dir
os.environ["HUGGINGFACE_HUB_CACHE"] = os.path.join(_tts_models_dir, "hub")
os.environ["TRANSFORMERS_CACHE"] = os.path.join(_tts_models_dir, "transformers")
os.environ["XDG_DATA_HOME"] = _tts_models_dir

# Tự động accept khi Hugging Face hỏi xác nhận
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"

# Tạo các thư mục con
os.makedirs(os.environ["HUGGINGFACE_HUB_CACHE"], exist_ok=True)
os.makedirs(os.environ["TRANSFORMERS_CACHE"], exist_ok=True)

# Lưu ý: Coqui TTS có thể sử dụng %LOCALAPPDATA%\tts trên Windows
# Nếu TTS_HOME không hoạt động, có thể cần tạo junction point hoặc
# sử dụng cách khác. Hiện tại, chúng ta đã set TTS_HOME trong main.py
# và các biến môi trường khác, điều này sẽ hoạt động với hầu hết các trường hợp.


class TTSEngine:
    """Engine tổng hợp giọng nói sử dụng Coqui TTS"""
    
    def __init__(self, device: str = "cpu"):
        """
        Args:
            device: cpu hoặc cuda
        """
        self.device = device
        self.model = None
        self._initialized = False
        self.models_dir = _tts_models_dir
    
    def _ensure_initialized(self):
        """Khởi tạo model nếu chưa được khởi tạo"""
        if not self._initialized:
            import traceback
            
            # Bước 1: Kiểm tra import TTS
            try:
                from TTS.api import TTS
            except ImportError as ie:
                # ImportError có thể do:
                # 1. TTS chưa được cài đặt
                # 2. Thiếu dependencies
                error_detail = str(ie)
                raise ImportError(
                    f"Không thể import Coqui TTS.\n"
                    f"Lỗi: {error_detail}\n"
                    f"Giải pháp: pip install TTS\n"
                    f"Nếu đã cài, thử: pip install --upgrade TTS"
                )
            except Exception as e:
                # Các lỗi khác khi import (có thể do thiếu dependencies)
                error_detail = str(e)
                tb = traceback.format_exc()
                raise RuntimeError(
                    f"Lỗi khi import TTS: {error_detail}\n"
                    f"Có thể thiếu dependencies.\n"
                    f"Thử: pip install TTS\n"
                    f"Hoặc: pip install --upgrade TTS torch\n"
                    f"Traceback:\n{tb}"
                )
            
            # Bước 2: Khởi tạo TTS model
            try:
                self.model = TTS(
                    model_name="tts_models/multilingual/multi-dataset/xtts_v2",
                    progress_bar=True,  # Hiển thị progress khi download
                    gpu=(self.device == "cuda")
                )
                self._initialized = True
            except Exception as e:
                # Lỗi khi khởi tạo model
                error_detail = str(e)
                tb = traceback.format_exc()
                
                # Phân loại lỗi
                if "model" in error_detail.lower() or "download" in error_detail.lower():
                    raise RuntimeError(
                        f"Lỗi khi tải model TTS: {error_detail}\n"
                        f"Kiểm tra:\n"
                        f"1. Kết nối internet\n"
                        f"2. Thư mục models có đủ quyền ghi không\n"
                        f"3. Dung lượng ổ đĩa còn đủ không\n"
                        f"Traceback:\n{tb}"
                    )
                elif "cuda" in error_detail.lower() or "gpu" in error_detail.lower():
                    raise RuntimeError(
                        f"Lỗi CUDA/GPU: {error_detail}\n"
                        f"Nếu dùng CPU, đảm bảo device='cpu'\n"
                        f"Traceback:\n{tb}"
                    )
                else:
                    raise RuntimeError(
                        f"Lỗi khởi tạo TTS model: {error_detail}\n"
                        f"Có thể do:\n"
                        f"1. Thiếu dependencies (thử: pip install --upgrade TTS)\n"
                        f"2. Cấu hình không đúng\n"
                        f"3. Phiên bản TTS không tương thích\n"
                        f"Traceback:\n{tb}"
                    )
    
    def synthesize_chunk(
        self,
        text: str,
        lang_code: str,
        speaker_wav: str,
        out_path: str
    ) -> str:
        """
        Tổng hợp giọng nói cho một chunk text
        
        Args:
            text: Text cần tổng hợp
            lang_code: Mã ngôn ngữ (en, vi, zh-cn, ja, ...)
            speaker_wav: Đường dẫn file giọng mẫu (reference audio)
            out_path: Đường dẫn file output audio
        
        Returns:
            Đường dẫn file output
        """
        if not text.strip():
            raise ValueError("Text không được rỗng")
        
        if not os.path.exists(speaker_wav):
            raise FileNotFoundError(f"File giọng mẫu không tồn tại: {speaker_wav}")
        
        self._ensure_initialized()
        
        # Chuyển đổi mã ngôn ngữ cho XTTS-v2
        # XTTS-v2 không hỗ trợ tiếng Việt, cần model riêng
        # Tạm thời dùng fallback hoặc model tiếng Việt riêng
        xtts_lang_map = {
            "en": "en",
            "es": "es",
            "fr": "fr",
            "de": "de",
            "it": "it",
            "pt": "pt",
            "pl": "pl",
            "tr": "tr",
            "ru": "ru",
            "nl": "nl",
            "cs": "cs",
            "ar": "ar",
            "zh-cn": "zh",
            "ja": "ja",
            "hu": "hu",
            "ko": "ko",
            "hi": "hi",
        }
        
        if lang_code == "vi":
            # TODO: Sử dụng model tiếng Việt riêng (GlowTTS / VITS / fairseq)
            # Tạm thời fallback về tiếng Anh hoặc thông báo lỗi
            raise NotImplementedError(
                "Tiếng Việt chưa được hỗ trợ đầy đủ. "
                "Cần cài đặt model tiếng Việt riêng (GlowTTS / VITS)."
            )
        
        tts_lang = xtts_lang_map.get(lang_code)
        if not tts_lang:
            raise ValueError(f"Ngôn ngữ không được hỗ trợ: {lang_code}")
        
        # Tạo thư mục output nếu chưa có
        os.makedirs(os.path.dirname(out_path) if os.path.dirname(out_path) else ".", exist_ok=True)
        
        try:
            # Tổng hợp giọng nói
            self.model.tts_to_file(
                text=text,
                speaker_wav=speaker_wav,
                language=tts_lang,
                file_path=out_path
            )
            
            return out_path
        except Exception as e:
            raise RuntimeError(f"Lỗi tổng hợp giọng nói: {e}")

