"""
ASR Engine - Faster-Whisper cho tab Export SRT
"""
from typing import List, Dict, Optional, Any
import os
from core.utils import get_models_dir


class ASREngine:
    """Engine nhận diện giọng nói sử dụng faster-whisper"""
    
    def __init__(self, model_size: str = "base", device: str = "cpu"):
        """
        Args:
            model_size: Kích thước model (tiny, base, small, medium, large-v2, ...)
            device: cpu hoặc cuda
        """
        self.model_size = model_size
        self.device = device
        self.model = None
        self._initialized = False
        self.models_dir = get_models_dir()
    
    def _ensure_initialized(self):
        """Khởi tạo model nếu chưa được khởi tạo"""
        if not self._initialized:
            try:
                from faster_whisper import WhisperModel
                
                # Tạo thư mục con cho faster-whisper models
                whisper_models_dir = os.path.join(self.models_dir, "faster-whisper")
                os.makedirs(whisper_models_dir, exist_ok=True)
                
                self.model = WhisperModel(
                    self.model_size,
                    device=self.device,
                    compute_type="int8" if self.device == "cpu" else "float16",
                    download_root=whisper_models_dir  # Chỉ định thư mục download models
                )
                self._initialized = True
            except ImportError:
                raise ImportError(
                    "faster-whisper chưa được cài đặt. "
                    "Cài đặt bằng: pip install faster-whisper"
                )
    
    def transcribe_to_segments(
        self,
        audio_path: str,
        language: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Transcribe audio thành các segments
        
        Args:
            audio_path: Đường dẫn file audio
            language: Mã ngôn ngữ (vi, en, ...) hoặc None để auto-detect
        
        Returns:
            List các dict với format: [{"start": float, "end": float, "text": str}, ...]
        """
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"File audio không tồn tại: {audio_path}")
        
        self._ensure_initialized()
        
        # Chuyển đổi mã ngôn ngữ nếu cần (vi → Vietnamese, en → English, ...)
        language_map = {
            "vi": "vi",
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
            "ko": "ko",
            "hi": "hi",
        }
        
        whisper_lang = language_map.get(language, language) if language else None
        
        segments_generator, info = self.model.transcribe(
            audio_path,
            task="transcribe",
            language=whisper_lang,
            beam_size=5,
            word_timestamps=False
        )
        
        segments = []
        for segment in segments_generator:
            segments.append({
                "start": segment.start,
                "end": segment.end,
                "text": segment.text.strip()
            })
        
        return segments

