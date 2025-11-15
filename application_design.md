
# Multilingual Voice Studio – Application Design (No Translate Feature)

## 1. Overview

Ứng dụng hiện có **2 chức năng chính (2 tab)**:

1. **Voice Clone**  
   - Input: file `.txt`, file giọng mẫu, chọn ngôn ngữ TTS  
   - Output: file audio (giọng clone đọc text), tùy chọn xuất file `.srt`

2. **Export SRT**  
   - Input: file audio, chọn ngôn ngữ  
   - Output: file `.srt`

Các thành phần cốt lõi:

- **ASR**: `faster-whisper` (đa ngôn ngữ) – dùng cho tab **Export SRT**
- **TTS / Voice Clone**: `Coqui TTS` (XTTS-v2 + model tiếng Việt) – dùng cho tab **Voice Clone**
- **Chunking Engine**: chia nhỏ text theo từng ngôn ngữ để TTS mượt và ổn định
- **FFmpeg**: ghép các file audio nhỏ thành 1 file cuối
- **SRT Builder**: tạo file SRT từ ASR (tab Export SRT) hoặc từ TTS chunks (tab Voice Clone)

> **Lưu ý:** Chức năng **dịch (translate)** đã được loại bỏ khỏi thiết kế hiện tại.  
> Tài liệu này mô tả hệ thống với **2 tab**: Voice Clone + Export SRT.

---

## 2. Thành phần hệ thống

### 2.1 ASR Engine – Faster-Whisper (Tab Export SRT)

- Nhận diện giọng nói đa ngôn ngữ
- Sử dụng:
  - `task="transcribe"`
  - `language=<user_selected or None (auto)>`
- Output:
  - `segments`: danh sách `{start, end, text}`
  - `full_text`: text đầy đủ (nếu cần)

### 2.2 TTS Engine – Coqui TTS (Tab Voice Clone)

- Mô hình chính: **XTTS-v2** – hỗ trợ các ngôn ngữ:

  `en, es, fr, de, it, pt, pl, tr, ru, nl, cs, ar, zh-cn, ja, hu, ko, hi`

- Model riêng cho **tiếng Việt**: GlowTTS / VITS / fairseq (tùy chọn)
- Hỗ trợ **voice cloning** từ file giọng mẫu (reference audio)
- Giao diện hàm:

  ```python
  synthesize_chunk(text, lang_code, speaker_wav, out_path)
  ```

### 2.3 Text Chunker – Chia đoạn văn bản đa ngôn ngữ

Được dùng trong:

- **Tab Voice Clone**:
  - Chia text trong file `.txt` thành các đoạn nhỏ để TTS

Mục tiêu:

- Không cắt giữa câu / cụm nghĩa nếu có thể
- Mỗi chunk:
  - Không quá ngắn → tránh giọng bị “gãy”
  - Không quá dài → tránh lỗi TTS / tràn RAM / nói sai nhịp
- Tối ưu theo **từng loại ngôn ngữ**

Chi tiết cơ chế chunking được mô tả ở mục **4. Chunking đa ngôn ngữ**.

### 2.4 Audio Stitcher – FFmpeg

- Nhiệm vụ: ghép nhiều file `chunk_XXX.wav` → file cuối (`output.wav` / `.mp3`)
- Sử dụng **concat demuxer**:

  ```bash
  ffmpeg -y -f concat -safe 0 -i list.txt -c copy output.wav
  ```

- `list.txt` có dạng:

  ```text
  file 'chunk_000.wav'
  file 'chunk_001.wav'
  ...
  ```

### 2.5 SRT Builder

- Tab **Export SRT**:
  - Từ ASR segments → build file `.srt`
- Tab **Voice Clone** (nếu người dùng bật “Export SRT”):
  - Dựa vào:
    - Thứ tự chunks
    - Text từng chunk
    - Thời lượng audio từng chunk (từ `ffprobe`)
  - Build `.srt` tương ứng với audio TTS

---

## 3. Thiết kế ứng dụng (PySide6, 2 tab)

### 3.1 MainWindow

`MainWindow` có 2 tab:

1. `VoiceCloneTab`
2. `ExportSrtTab`

**VoiceCloneTab**:

- Nút chọn file `.txt`
- Nút chọn file giọng mẫu (reference audio)
- Combobox chọn ngôn ngữ TTS (`lang_code`)
- Tùy chọn `Generate SRT` (checkbox)
- Nút `Start`
- Log + progress bar

**ExportSrtTab**:

- Nút chọn file audio
- Combobox chọn ngôn ngữ (hoặc Auto)
- Nút `Start`
- Log + progress bar

### 3.2 Workers – QThread

- `VoiceCloneWorker`
  - Nhận:
    - `text`
    - `lang_code`
    - `speaker_wav_path`
    - `output_dir`
    - `generate_srt: bool`
  - Gọi:
    - `chunk_text_for_tts()`
    - `tts_engine.synthesize_chunk()`
    - `audio_stitcher.concat()`
    - `srt_builder.from_tts_chunks()` (nếu có)

- `ExportSrtWorker`
  - Nhận:
    - `audio_path`
    - `lang_code` (hoặc None để auto)
  - Gọi:
    - `asr_engine.transcribe_to_segments()`
    - `srt_builder.from_asr_segments()`

Workers emit:

- `progress(str)`
- `finished(result_path or data)`
- `error(str)`

---

## 4. Chunking đa ngôn ngữ – Chi tiết

### 4.1 Nguyên tắc chung

Chunking được thiết kế để dùng cho:

- **Tab Voice Clone**:
  - `TXT → Chunk → TTS → Merge → (Optional SRT)`

Các bước chunk:

1. **Normalize text**
   - Chuẩn hóa xuống dòng và khoảng trắng:
     - `\r\n`, `\r` → `\n`
     - Nhiều khoảng trắng → 1 khoảng trắng
     - Bỏ khoảng trắng đầu/cuối
2. **Tách câu (sentence segmentation)**
   - Dựa trên tập `sentence_delimiters` theo ngôn ngữ
   - Mỗi câu vẫn giữ dấu câu ở cuối
3. **Xử lý câu quá dài**
   - Nếu `len(sentence) > max_chars`:
     - Tách theo `extra_delimiters` (dấu phẩy, chấm phẩy,…)
     - Nếu vẫn > `max_chars` → cắt cứng theo length
4. **Gộp câu thành chunk**
   - Duyệt từ trái sang phải:
     - Nếu `len(current_chunk + sentence) <= max_chars` → gộp
     - Ngược lại → push `current_chunk`, bắt đầu chunk mới
5. **Merge chunk quá ngắn**
   - Sau khi gộp xong, chunk nào `len(chunk) < min_chars`:
     - Cố gắng merge với chunk kế bên (nếu không vượt `max_chars`)

Hàm dùng chung:

```python
chunks = chunk_text_for_tts(text, lang_code)
```

### 4.2 Danh sách ngôn ngữ hỗ trợ chunking

Các ngôn ngữ dùng cho TTS (XTTS-v2 + VN model):

- `en, es, fr, de, it, pt, pl, tr, ru, nl, cs, ar, zh-cn, ja, hu, ko, hi, vi`

### 4.3 Cấu hình `LANG_PROFILES` – Chi tiết từng nhóm

#### 4.3.1 Nhóm Latin / giống Latin (có khoảng trắng)

Gồm:

`en, es, fr, de, it, pt, pl, tr, ru, nl, cs, vi, hu`

- `max_chars = 220`  
- `min_chars = 60`
- `sentence_delimiters`:
  - cơ bản: `.?!…`
  - ví dụ: `en = ".?!…"`, `fr = ".?!…"`, `de = ".?!…"` ...
- `extra_delimiters`:
  - `,;:`

**Ý nghĩa:**

- Mỗi chunk: ~1–2 câu, độ dài vừa đủ để TTS hiểu ngữ cảnh.
- Câu quá dài, chứa nhiều `,` → sẽ tự tách thành các phần hợp lý.

#### 4.3.2 Arabic – `ar`

- `sentence_delimiters = ".?!؟…"`
  - Bao gồm `؟` – dấu hỏi Ả Rập
- `extra_delimiters = ",،؛:"`
  - `،` = comma Ả Rập
  - `؛` = semicolon Ả Rập
- `max_chars = 160`
- `min_chars = 50`

#### 4.3.3 Chinese Simplified – `zh-cn`

- `sentence_delimiters = "。？！…"`
- `extra_delimiters = "，；：、"`
- `max_chars = 120`
- `min_chars = 40`

#### 4.3.4 Japanese – `ja`

- `sentence_delimiters = "。？！…"`
- `extra_delimiters = "、；："` 
- `max_chars = 120`
- `min_chars = 40`

#### 4.3.5 Korean – `ko`

- `sentence_delimiters = ".?!…。"`
- `extra_delimiters = ",;:"`
- `max_chars = 140`
- `min_chars = 45`

#### 4.3.6 Hindi – `hi`

- `sentence_delimiters = "।?!…"`
- `extra_delimiters = ",;:"`
- `max_chars = 140`
- `min_chars = 45`

---

## 5. Ánh xạ chunking vào 2 tab

### 5.1 Tab Voice Clone

Pipeline:

1. Đọc file `.txt`
2. `chunks = chunk_text_for_tts(text, lang_code)`
3. Với mỗi chunk:
   - `tts_engine.synthesize_chunk(chunk, lang_code, speaker_wav, chunk_path)`
4. Sinh `list.txt` cho FFmpeg
5. FFmpeg concat → `output_voice_clone.wav`
6. Nếu `Generate SRT`:
   - Dùng thời lượng từng chunk (ffprobe) + text chunk → build `.srt`

### 5.2 Tab Export SRT

- **Không dùng Text Chunker**.
- Pipeline:

1. `segments = asr_engine.transcribe_to_segments(audio_path, lang_code)`
2. `srt_builder.from_asr_segments(segments, out_srt_path)`

---

## 6. Layout module đề xuất

```
core/
  asr_engine.py           # faster-whisper
  tts_engine.py           # Coqui TTS (XTTS-v2 + VN)
  text_chunker.py         # LANG_PROFILES + chunk_text_for_tts
  audio_stitcher.py       # FFmpeg concat wrapper
  srt_builder.py          # build SRT from ASR/TTS

gui/
  main_window.py
  tabs/
    voice_clone_tab.py
    export_srt_tab.py
  workers/
    voice_clone_worker.py
    export_srt_worker.py
```

---

## 7. Tóm tắt

- Ứng dụng hiện tập trung vào:
  - **Voice Clone** (TTS đa ngôn ngữ + clone voice từ sample)
  - **Export SRT** (ASR đa ngôn ngữ)
- Chức năng **dịch** đã bỏ, pipeline đơn giản hơn.
- Chunking đa ngôn ngữ vẫn giữ vai trò cốt lõi cho TTS:
  - Giúp giọng tự nhiên, không bị gãy
  - Giúp TTS xử lý hiệu quả trên nhiều loại ngôn ngữ/phông chữ
