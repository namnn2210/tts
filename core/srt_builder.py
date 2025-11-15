"""
SRT Builder - Tạo file SRT từ ASR segments hoặc TTS chunks
"""
import os
from typing import List, Dict


class SRTBuilder:
    """Xây dựng file SRT từ segments hoặc chunks"""
    
    @staticmethod
    def _format_timestamp(seconds: float) -> str:
        """
        Chuyển đổi seconds sang format SRT: HH:MM:SS,mmm
        
        Args:
            seconds: Thời gian tính bằng giây
        
        Returns:
            Chuỗi thời gian định dạng SRT
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
    
    @staticmethod
    def from_asr_segments(segments: List[Dict], output_path: str) -> str:
        """
        Tạo file SRT từ ASR segments (tab Export SRT)
        
        Args:
            segments: List các dict với format: [{"start": float, "end": float, "text": str}, ...]
            output_path: Đường dẫn file SRT output
        
        Returns:
            Đường dẫn file SRT
        """
        if not segments:
            raise ValueError("Danh sách segments không được rỗng")
        
        os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
        
        with open(output_path, "w", encoding="utf-8") as f:
            for idx, segment in enumerate(segments, 1):
                start_time = SRTBuilder._format_timestamp(segment["start"])
                end_time = SRTBuilder._format_timestamp(segment["end"])
                text = segment["text"].strip()
                
                # Ghi entry SRT
                f.write(f"{idx}\n")
                f.write(f"{start_time} --> {end_time}\n")
                f.write(f"{text}\n\n")
        
        return output_path
    
    @staticmethod
    def from_tts_chunks(
        chunks: List[str],
        chunk_durations: List[float],
        output_path: str
    ) -> str:
        """
        Tạo file SRT từ TTS chunks (tab Voice Clone)
        
        Args:
            chunks: List các chunk text
            chunk_durations: List thời lượng (giây) của từng chunk audio tương ứng
            output_path: Đường dẫn file SRT output
        
        Returns:
            Đường dẫn file SRT
        """
        if len(chunks) != len(chunk_durations):
            raise ValueError("Số lượng chunks và durations không khớp")
        
        if not chunks:
            raise ValueError("Danh sách chunks không được rỗng")
        
        os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
        
        current_time = 0.0
        
        with open(output_path, "w", encoding="utf-8") as f:
            for idx, (chunk_text, duration) in enumerate(zip(chunks, chunk_durations), 1):
                start_time = current_time
                end_time = current_time + duration
                
                start_str = SRTBuilder._format_timestamp(start_time)
                end_str = SRTBuilder._format_timestamp(end_time)
                text = chunk_text.strip()
                
                # Ghi entry SRT
                f.write(f"{idx}\n")
                f.write(f"{start_str} --> {end_str}\n")
                f.write(f"{text}\n\n")
                
                current_time = end_time
        
        return output_path

