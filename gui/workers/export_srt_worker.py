"""
Export SRT Worker - QThread cho tab Export SRT
"""
from PySide6.QtCore import QThread, Signal
from core.asr_engine import ASREngine
from core.srt_builder import SRTBuilder
import os


class ExportSrtWorker(QThread):
    """Worker xử lý export SRT trong thread riêng"""
    
    progress = Signal(str)
    finished = Signal(str)  # output_srt_path
    error = Signal(str)
    
    def __init__(
        self,
        audio_path: str,
        lang_code: str = None,
        output_dir: str = None
    ):
        super().__init__()
        self.audio_path = audio_path
        self.lang_code = lang_code if lang_code and lang_code.lower() != "auto" else None
        self.output_dir = output_dir or os.path.dirname(audio_path)
        self._stop_flag = False  # Flag để dừng worker khi terminate
    
    def run(self):
        """Chạy worker"""
        try:
            # Kiểm tra stop flag trước khi bắt đầu
            if self._stop_flag or self.isInterruptionRequested():
                return
            
            # Tạo thư mục output
            os.makedirs(self.output_dir, exist_ok=True)
            
            # Khởi tạo ASR engine
            self.progress.emit("Đang khởi tạo ASR engine...")
            
            # Kiểm tra stop flag
            if self._stop_flag or self.isInterruptionRequested():
                return
            
            asr_engine = ASREngine(model_size="base", device="cpu")  # Có thể thêm option
            
            # Transcribe audio
            if self.lang_code:
                self.progress.emit(f"Đang nhận diện giọng nói (ngôn ngữ: {self.lang_code})...")
            else:
                self.progress.emit("Đang nhận diện giọng nói (tự động phát hiện)...")
            
            # Kiểm tra stop flag trước khi transcribe (có thể mất thời gian)
            if self._stop_flag or self.isInterruptionRequested():
                return
            
            segments = asr_engine.transcribe_to_segments(self.audio_path, self.lang_code)
            
            if not segments:
                raise ValueError("Không nhận diện được segment nào")
            
            self.progress.emit(f"Đã nhận diện được {len(segments)} segment(s)")
            
            # Tạo file SRT
            self.progress.emit("Đang tạo file SRT...")
            base_name = os.path.splitext(os.path.basename(self.audio_path))[0]
            output_srt = os.path.join(self.output_dir, f"{base_name}.srt")
            
            SRTBuilder.from_asr_segments(segments, output_srt)
            
            self.progress.emit("Đã tạo file SRT thành công!")
            self.finished.emit(output_srt)
            
        except Exception as e:
            self.error.emit(f"Lỗi: {str(e)}")

