"""
Text Chunker - Chia đoạn văn bản đa ngôn ngữ cho TTS
"""
import re
from typing import List, Dict, Any


# Cấu hình ngôn ngữ cho chunking
LANG_PROFILES: Dict[str, Dict[str, Any]] = {
    # Nhóm Latin / giống Latin (có khoảng trắng)
    "en": {
        "max_chars": 220,
        "min_chars": 60,
        "sentence_delimiters": ".?!…",
        "extra_delimiters": ",;:",
    },
    "es": {
        "max_chars": 220,
        "min_chars": 60,
        "sentence_delimiters": ".?!…",
        "extra_delimiters": ",;:",
    },
    "fr": {
        "max_chars": 220,
        "min_chars": 60,
        "sentence_delimiters": ".?!…",
        "extra_delimiters": ",;:",
    },
    "de": {
        "max_chars": 220,
        "min_chars": 60,
        "sentence_delimiters": ".?!…",
        "extra_delimiters": ",;:",
    },
    "it": {
        "max_chars": 220,
        "min_chars": 60,
        "sentence_delimiters": ".?!…",
        "extra_delimiters": ",;:",
    },
    "pt": {
        "max_chars": 220,
        "min_chars": 60,
        "sentence_delimiters": ".?!…",
        "extra_delimiters": ",;:",
    },
    "pl": {
        "max_chars": 220,
        "min_chars": 60,
        "sentence_delimiters": ".?!…",
        "extra_delimiters": ",;:",
    },
    "tr": {
        "max_chars": 220,
        "min_chars": 60,
        "sentence_delimiters": ".?!…",
        "extra_delimiters": ",;:",
    },
    "ru": {
        "max_chars": 220,
        "min_chars": 60,
        "sentence_delimiters": ".?!…",
        "extra_delimiters": ",;:",
    },
    "nl": {
        "max_chars": 220,
        "min_chars": 60,
        "sentence_delimiters": ".?!…",
        "extra_delimiters": ",;:",
    },
    "cs": {
        "max_chars": 220,
        "min_chars": 60,
        "sentence_delimiters": ".?!…",
        "extra_delimiters": ",;:",
    },
    "vi": {
        "max_chars": 220,
        "min_chars": 60,
        "sentence_delimiters": ".?!…",
        "extra_delimiters": ",;:",
    },
    "hu": {
        "max_chars": 220,
        "min_chars": 60,
        "sentence_delimiters": ".?!…",
        "extra_delimiters": ",;:",
    },
    # Arabic
    "ar": {
        "max_chars": 160,
        "min_chars": 50,
        "sentence_delimiters": ".?!؟…",
        "extra_delimiters": ",،؛:",
    },
    # Chinese Simplified
    "zh-cn": {
        "max_chars": 120,
        "min_chars": 40,
        "sentence_delimiters": "。？！…",
        "extra_delimiters": "，；：、",
    },
    # Japanese
    "ja": {
        "max_chars": 120,
        "min_chars": 40,
        "sentence_delimiters": "。？！…",
        "extra_delimiters": "、；：",
    },
    # Korean
    "ko": {
        "max_chars": 140,
        "min_chars": 45,
        "sentence_delimiters": ".?!…。",
        "extra_delimiters": ",;:",
    },
    # Hindi
    "hi": {
        "max_chars": 140,
        "min_chars": 45,
        "sentence_delimiters": "।?!…",
        "extra_delimiters": ",;:",
    },
}


def normalize_text(text: str) -> str:
    """Chuẩn hóa text: xuống dòng và khoảng trắng"""
    # Chuẩn hóa xuống dòng
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # Nhiều khoảng trắng → 1 khoảng trắng
    text = re.sub(r" +", " ", text)
    # Nhiều xuống dòng → 1 xuống dòng
    text = re.sub(r"\n+", "\n", text)
    # Bỏ khoảng trắng đầu/cuối
    text = text.strip()
    return text


def split_sentences(text: str, delimiters: str) -> List[str]:
    """Tách text thành các câu dựa trên sentence_delimiters"""
    if not text:
        return []
    
    # Tạo pattern để tách theo delimiters, giữ lại delimiter ở cuối câu
    pattern = f"([{re.escape(delimiters)}]+)"
    parts = re.split(pattern, text)
    
    sentences = []
    i = 0
    while i < len(parts):
        if i + 1 < len(parts) and parts[i + 1]:
            # Ghép câu với delimiter
            sentence = parts[i].strip() + parts[i + 1]
            if sentence:
                sentences.append(sentence)
            i += 2
        else:
            if parts[i].strip():
                sentences.append(parts[i].strip())
            i += 1
    
    return [s for s in sentences if s]


def split_long_sentence(sentence: str, max_chars: int, extra_delimiters: str) -> List[str]:
    """Xử lý câu quá dài: tách theo extra_delimiters hoặc cắt cứng"""
    if len(sentence) <= max_chars:
        return [sentence]
    
    # Tách theo extra_delimiters
    pattern = f"([{re.escape(extra_delimiters)}]+)"
    parts = re.split(pattern, sentence)
    
    chunks = []
    current = ""
    
    i = 0
    while i < len(parts):
        part = parts[i]
        
        if i + 1 < len(parts) and parts[i + 1]:
            # Có delimiter
            candidate = current + part + parts[i + 1]
            if len(candidate) <= max_chars:
                current = candidate
            else:
                if current:
                    chunks.append(current.strip())
                current = part + parts[i + 1]
            i += 2
        else:
            candidate = current + part
            if len(candidate) <= max_chars:
                current = candidate
            else:
                if current:
                    chunks.append(current.strip())
                current = part
            i += 1
    
    if current:
        chunks.append(current.strip())
    
    # Nếu vẫn có chunk quá dài → cắt cứng
    result = []
    for chunk in chunks:
        if len(chunk) <= max_chars:
            result.append(chunk)
        else:
            # Cắt cứng
            start = 0
            while start < len(chunk):
                end = start + max_chars
                result.append(chunk[start:end].strip())
                start = end
    
    return [c for c in result if c]


def merge_short_chunks(chunks: List[str], min_chars: int, max_chars: int) -> List[str]:
    """Gộp các chunk quá ngắn với chunk kế bên"""
    if not chunks:
        return []
    
    result = []
    i = 0
    
    while i < len(chunks):
        chunk = chunks[i]
        
        if len(chunk) < min_chars and i < len(chunks) - 1:
            # Cố gắng merge với chunk tiếp theo
            next_chunk = chunks[i + 1]
            merged = chunk + " " + next_chunk
            
            if len(merged) <= max_chars:
                result.append(merged)
                i += 2
            else:
                result.append(chunk)
                i += 1
        else:
            result.append(chunk)
            i += 1
    
    return result


def chunk_text_for_tts(text: str, lang_code: str) -> List[str]:
    """
    Chia text thành các chunk phù hợp cho TTS
    
    Args:
        text: Văn bản cần chia
        lang_code: Mã ngôn ngữ (en, vi, zh-cn, ja, ...)
    
    Returns:
        List các chunk text
    """
    # Lấy profile cho ngôn ngữ, mặc định dùng en nếu không có
    profile = LANG_PROFILES.get(lang_code, LANG_PROFILES["en"])
    max_chars = profile["max_chars"]
    min_chars = profile["min_chars"]
    sentence_delimiters = profile["sentence_delimiters"]
    extra_delimiters = profile["extra_delimiters"]
    
    # 1. Normalize text
    text = normalize_text(text)
    
    if not text:
        return []
    
    # 2. Tách câu
    sentences = split_sentences(text, sentence_delimiters)
    
    # 3. Xử lý câu quá dài
    processed_sentences = []
    for sentence in sentences:
        if len(sentence) > max_chars:
            processed_sentences.extend(split_long_sentence(sentence, max_chars, extra_delimiters))
        else:
            processed_sentences.append(sentence)
    
    # 4. Gộp câu thành chunk
    chunks = []
    current_chunk = ""
    
    for sentence in processed_sentences:
        candidate = (current_chunk + " " + sentence).strip() if current_chunk else sentence
        
        if len(candidate) <= max_chars:
            current_chunk = candidate
        else:
            if current_chunk:
                chunks.append(current_chunk)
            current_chunk = sentence
    
    if current_chunk:
        chunks.append(current_chunk)
    
    # 5. Merge chunk quá ngắn
    chunks = merge_short_chunks(chunks, min_chars, max_chars)
    
    return chunks

