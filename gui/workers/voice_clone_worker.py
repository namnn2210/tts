"""
Voice Clone Worker - QThread cho tab Voice Clone
"""
import os
import subprocess
from PySide6.QtCore import QThread, Signal
from core.text_chunker import chunk_text_for_tts
from core.tts_engine import TTSEngine
from core.audio_stitcher import AudioStitcher
from core.srt_builder import SRTBuilder
from core.utils import get_ffprobe_path


class VoiceCloneWorker(QThread):
    """Worker xử lý voice clone trong thread riêng"""
    
    progress = Signal(str)
    finished = Signal(str, str)  # output_audio_path, output_srt_path (có thể None)
    error = Signal(str)
    
    def __init__(
        self,
        text: str,
        lang_code: str,
        speaker_wav_path: str,
        output_dir: str,
        generate_srt: bool = False
    ):
        super().__init__()
        self.text = text
        self.lang_code = lang_code
        self.speaker_wav_path = speaker_wav_path
        self.output_dir = output_dir
        self.generate_srt = generate_srt
        self._stop_flag = False  # Flag để dừng worker khi terminate
    
    def _get_audio_duration(self, audio_path: str) -> float:
        """Lấy thời lượng audio bằng ffprobe"""
        try:
            ffprobe_exe = get_ffprobe_path()
            cmd = [
                ffprobe_exe,
                "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                audio_path
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return float(result.stdout.strip())
        except Exception as e:
            self.progress.emit(f"Warning: Không thể lấy duration của {audio_path}: {e}")
            return 0.0
    
    def run(self):
        """Chạy worker"""
        try:
            # Kiểm tra stop flag trước khi bắt đầu
            if self._stop_flag or self.isInterruptionRequested():
                return
            # Tạo thư mục output
            os.makedirs(self.output_dir, exist_ok=True)
            
            self.progress.emit("Đang chia text thành các chunk...")
            chunks = chunk_text_for_tts(self.text, self.lang_code)
            
            if not chunks:
                raise ValueError("Không có chunk nào được tạo")
            
            self.progress.emit(f"Đã chia thành {len(chunks)} chunk(s)")
            
            # Khởi tạo TTS engine
            self.progress.emit("Đang khởi tạo TTS engine...")
            tts_engine = TTSEngine(device="cpu")  # Có thể thêm option cho cuda
            
            # Tạo thư mục cho chunks
            chunks_dir = os.path.join(self.output_dir, "chunks")
            os.makedirs(chunks_dir, exist_ok=True)
            
            # Synthesize từng chunk
            chunk_files = []
            for i, chunk in enumerate(chunks):
                # Kiểm tra stop flag
                if self._stop_flag or self.isInterruptionRequested():
                    self.progress.emit("Đã dừng xử lý...")
                    return
                
                self.progress.emit(f"Đang tổng hợp chunk {i+1}/{len(chunks)}...")
                chunk_path = os.path.join(chunks_dir, f"chunk_{i:03d}.wav")
                
                try:
                    tts_engine.synthesize_chunk(
                        chunk,
                        self.lang_code,
                        self.speaker_wav_path,
                        chunk_path
                    )
                    chunk_files.append(chunk_path)
                except ImportError as ie:
                    # Lỗi import TTS
                    error_msg = str(ie)
                    raise RuntimeError(
                        f"Lỗi: Không thể import Coqui TTS.\n"
                        f"{error_msg}\n\n"
                        f"Giải pháp:\n"
                        f"1. Kiểm tra TTS đã được cài đặt: pip list | findstr TTS\n"
                        f"2. Cài đặt lại: pip install TTS\n"
                        f"3. Nâng cấp: pip install --upgrade TTS"
                    )
                except Exception as e:
                    # Lỗi khác
                    error_msg = str(e)
                    import traceback
                    tb = traceback.format_exc()
                    raise RuntimeError(
                        f"Lỗi tổng hợp chunk {i+1}/{len(chunks)}:\n"
                        f"{error_msg}\n\n"
                        f"Chi tiết:\n{tb}"
                    )
            
            # Ghép các file audio
            self.progress.emit("Đang ghép các file audio...")
            output_audio = os.path.join(self.output_dir, "output_voice_clone.wav")
            
            audio_stitcher = AudioStitcher()
            audio_stitcher.concat(chunk_files, output_audio)
            
            self.progress.emit("Đã tạo file audio thành công!")
            
            # Tạo SRT nếu được yêu cầu
            output_srt = None
            if self.generate_srt:
                self.progress.emit("Đang tạo file SRT...")
                
                # Lấy duration của từng chunk
                chunk_durations = []
                for chunk_file in chunk_files:
                    duration = self._get_audio_duration(chunk_file)
                    chunk_durations.append(duration)
                
                output_srt = os.path.join(self.output_dir, "output_voice_clone.srt")
                SRTBuilder.from_tts_chunks(chunks, chunk_durations, output_srt)
                
                self.progress.emit("Đã tạo file SRT thành công!")
            
            self.finished.emit(output_audio, output_srt if output_srt else "")
            
        except Exception as e:
            self.error.emit(f"Lỗi: {str(e)}")

