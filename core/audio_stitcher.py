"""
Audio Stitcher - FFmpeg concat wrapper để ghép nhiều file audio
"""
import os
import subprocess
from typing import List
from core.utils import get_ffmpeg_path


class AudioStitcher:
    """Ghép nhiều file audio thành một file duy nhất sử dụng FFmpeg"""
    
    @staticmethod
    def concat(audio_files: List[str], output_path: str) -> str:
        """
        Ghép nhiều file audio thành một file
        
        Args:
            audio_files: List đường dẫn các file audio (theo thứ tự)
            output_path: Đường dẫn file output
        
        Returns:
            Đường dẫn file output
        """
        if not audio_files:
            raise ValueError("Danh sách file audio không được rỗng")
        
        # Kiểm tra tất cả file có tồn tại không
        for file_path in audio_files:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File audio không tồn tại: {file_path}")
        
        # Tạo thư mục output nếu chưa có
        os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
        
        # Tạo file list cho FFmpeg concat demuxer
        list_file = output_path + ".list.txt"
        
        try:
            with open(list_file, "w", encoding="utf-8") as f:
                for audio_file in audio_files:
                    # Chuyển đổi đường dẫn Windows sang format FFmpeg
                    abs_path = os.path.abspath(audio_file).replace("\\", "/")
                    f.write(f"file '{abs_path}'\n")
            
            # Chạy FFmpeg concat
            ffmpeg_exe = get_ffmpeg_path()
            cmd = [
                ffmpeg_exe,
                "-y",  # Overwrite output file
                "-f", "concat",
                "-safe", "0",
                "-i", list_file,
                "-c", "copy",  # Copy codec (nhanh hơn)
                output_path
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            
            return output_path
            
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"Lỗi FFmpeg: {e.stderr}")
        except FileNotFoundError as e:
            raise RuntimeError(str(e))
        finally:
            # Xóa file list tạm
            if os.path.exists(list_file):
                try:
                    os.remove(list_file)
                except:
                    pass

