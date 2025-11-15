"""
Voice Clone Tab - Tab xử lý voice clone
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFileDialog, QComboBox, QCheckBox, QTextEdit, QProgressBar
)
from PySide6.QtCore import Qt
from gui.workers.voice_clone_worker import VoiceCloneWorker
import os


class VoiceCloneTab(QWidget):
    """Tab Voice Clone"""
    
    # Ngôn ngữ hỗ trợ
    LANGUAGES = {
        "Tiếng Anh": "en",
        "Tiếng Tây Ban Nha": "es",
        "Tiếng Pháp": "fr",
        "Tiếng Đức": "de",
        "Tiếng Ý": "it",
        "Tiếng Bồ Đào Nha": "pt",
        "Tiếng Ba Lan": "pl",
        "Tiếng Thổ Nhĩ Kỳ": "tr",
        "Tiếng Nga": "ru",
        "Tiếng Hà Lan": "nl",
        "Tiếng Séc": "cs",
        "Tiếng Ả Rập": "ar",
        "Tiếng Trung (Giản thể)": "zh-cn",
        "Tiếng Nhật": "ja",
        "Tiếng Hungary": "hu",
        "Tiếng Hàn": "ko",
        "Tiếng Hindi": "hi",
        "Tiếng Việt": "vi",  # Có thể chưa hỗ trợ đầy đủ
    }
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.worker = None
    
    def init_ui(self):
        """Khởi tạo giao diện"""
        layout = QVBoxLayout()
        
        # Chọn file text
        text_layout = QHBoxLayout()
        text_layout.addWidget(QLabel("File text (.txt):"))
        self.txt_file_label = QLabel("Chưa chọn file")
        self.txt_file_label.setMinimumWidth(300)
        self.txt_file_btn = QPushButton("Chọn file")
        self.txt_file_btn.clicked.connect(self.select_txt_file)
        text_layout.addWidget(self.txt_file_label)
        text_layout.addWidget(self.txt_file_btn)
        layout.addLayout(text_layout)
        
        # Chọn file giọng mẫu
        speaker_layout = QHBoxLayout()
        speaker_layout.addWidget(QLabel("File giọng mẫu:"))
        self.speaker_file_label = QLabel("Chưa chọn file")
        self.speaker_file_label.setMinimumWidth(300)
        self.speaker_file_btn = QPushButton("Chọn file")
        self.speaker_file_btn.clicked.connect(self.select_speaker_file)
        speaker_layout.addWidget(self.speaker_file_label)
        speaker_layout.addWidget(self.speaker_file_btn)
        layout.addLayout(speaker_layout)
        
        # Chọn ngôn ngữ
        lang_layout = QHBoxLayout()
        lang_layout.addWidget(QLabel("Ngôn ngữ TTS:"))
        self.lang_combo = QComboBox()
        for lang_name, lang_code in self.LANGUAGES.items():
            self.lang_combo.addItem(lang_name, lang_code)
        self.lang_combo.setCurrentIndex(0)  # Mặc định tiếng Anh
        lang_layout.addWidget(self.lang_combo)
        lang_layout.addStretch()
        layout.addLayout(lang_layout)
        
        # Checkbox Generate SRT
        self.generate_srt_check = QCheckBox("Tạo file SRT")
        layout.addWidget(self.generate_srt_check)
        
        # Nút Start
        self.start_btn = QPushButton("Bắt đầu")
        self.start_btn.clicked.connect(self.start_processing)
        layout.addWidget(self.start_btn)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)  # Indeterminate
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # Log
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(200)
        layout.addWidget(self.log_text)
        
        layout.addStretch()
        self.setLayout(layout)
        
        # Lưu đường dẫn
        self.txt_file_path = None
        self.speaker_file_path = None
    
    def select_txt_file(self):
        """Chọn file text"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Chọn file text",
            "",
            "Text Files (*.txt);;All Files (*)"
        )
        if file_path:
            self.txt_file_path = file_path
            self.txt_file_label.setText(os.path.basename(file_path))
            self.log(f"Đã chọn file text: {file_path}")
    
    def select_speaker_file(self):
        """Chọn file giọng mẫu"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Chọn file giọng mẫu",
            "",
            "Audio Files (*.wav *.mp3 *.ogg);;All Files (*)"
        )
        if file_path:
            self.speaker_file_path = file_path
            self.speaker_file_label.setText(os.path.basename(file_path))
            self.log(f"Đã chọn file giọng mẫu: {file_path}")
    
    def log(self, message: str):
        """Ghi log"""
        self.log_text.append(message)
    
    def start_processing(self):
        """Bắt đầu xử lý"""
        # Nếu đang có worker chạy, dừng nó trước
        if self.worker and self.worker.isRunning():
            self.log("Đang dừng task trước đó...")
            self.worker._stop_flag = True  # Set stop flag
            self.worker.requestInterruption()  # Request interruption
            self.worker.terminate()
            self.worker.wait(3000)  # Đợi tối đa 3 giây
            if self.worker.isRunning():
                self.worker.quit()
        
        # Kiểm tra input
        if not self.txt_file_path:
            self.log("Lỗi: Chưa chọn file text!")
            return
        
        if not self.speaker_file_path:
            self.log("Lỗi: Chưa chọn file giọng mẫu!")
            return
        
        if not os.path.exists(self.txt_file_path):
            self.log(f"Lỗi: File text không tồn tại: {self.txt_file_path}")
            return
        
        if not os.path.exists(self.speaker_file_path):
            self.log(f"Lỗi: File giọng mẫu không tồn tại: {self.speaker_file_path}")
            return
        
        # Đọc file text
        try:
            with open(self.txt_file_path, "r", encoding="utf-8") as f:
                text = f.read()
        except Exception as e:
            self.log(f"Lỗi đọc file text: {e}")
            return
        
        if not text.strip():
            self.log("Lỗi: File text rỗng!")
            return
        
        # Lấy ngôn ngữ
        lang_code = self.lang_combo.currentData()
        
        # Tạo output directory
        output_dir = os.path.join(os.path.dirname(self.txt_file_path), "output_voice_clone")
        
        # Disable button
        self.start_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.log_text.clear()
        self.log("Bắt đầu xử lý...")
        
        # Tạo và chạy worker
        self.worker = VoiceCloneWorker(
            text=text,
            lang_code=lang_code,
            speaker_wav_path=self.speaker_file_path,
            output_dir=output_dir,
            generate_srt=self.generate_srt_check.isChecked()
        )
        self.worker.progress.connect(self.log)
        self.worker.finished.connect(self.on_finished)
        self.worker.error.connect(self.on_error)
        self.worker.start()
    
    def on_finished(self, output_audio: str, output_srt: str):
        """Xử lý khi hoàn thành"""
        if self.worker:
            self.worker.wait()  # Đợi thread hoàn thành
            self.worker.deleteLater()  # Xóa thread đúng cách
            self.worker = None
        
        self.start_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.log(f"\n✓ Hoàn thành!")
        self.log(f"File audio: {output_audio}")
        if output_srt:
            self.log(f"File SRT: {output_srt}")
    
    def on_error(self, error_msg: str):
        """Xử lý lỗi"""
        if self.worker:
            self.worker.wait()  # Đợi thread hoàn thành
            self.worker.deleteLater()  # Xóa thread đúng cách
            self.worker = None
        
        self.start_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.log(f"\n✗ {error_msg}")
    
    def cleanup(self):
        """Cleanup khi tab bị đóng"""
        if self.worker and self.worker.isRunning():
            self.worker._stop_flag = True  # Set stop flag
            self.worker.requestInterruption()  # Request interruption
            self.worker.terminate()
            self.worker.wait(3000)  # Đợi tối đa 3 giây
            if self.worker.isRunning():
                self.worker.quit()
            self.worker.deleteLater()
            self.worker = None

