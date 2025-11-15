"""
Export SRT Tab - Tab xử lý export SRT từ audio
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFileDialog, QComboBox, QTextEdit, QProgressBar
)
from PySide6.QtCore import Qt
from gui.workers.export_srt_worker import ExportSrtWorker
import os


class ExportSrtTab(QWidget):
    """Tab Export SRT"""
    
    # Ngôn ngữ hỗ trợ (thêm Auto)
    LANGUAGES = {
        "Tự động phát hiện": None,
        "Tiếng Anh": "en",
        "Tiếng Việt": "vi",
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
        "Tiếng Hàn": "ko",
        "Tiếng Hindi": "hi",
    }
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.worker = None
    
    def init_ui(self):
        """Khởi tạo giao diện"""
        layout = QVBoxLayout()
        
        # Chọn file audio
        audio_layout = QHBoxLayout()
        audio_layout.addWidget(QLabel("File audio:"))
        self.audio_file_label = QLabel("Chưa chọn file")
        self.audio_file_label.setMinimumWidth(300)
        self.audio_file_btn = QPushButton("Chọn file")
        self.audio_file_btn.clicked.connect(self.select_audio_file)
        audio_layout.addWidget(self.audio_file_label)
        audio_layout.addWidget(self.audio_file_btn)
        layout.addLayout(audio_layout)
        
        # Chọn ngôn ngữ
        lang_layout = QHBoxLayout()
        lang_layout.addWidget(QLabel("Ngôn ngữ:"))
        self.lang_combo = QComboBox()
        for lang_name, lang_code in self.LANGUAGES.items():
            self.lang_combo.addItem(lang_name, lang_code)
        self.lang_combo.setCurrentIndex(0)  # Mặc định Auto
        lang_layout.addWidget(self.lang_combo)
        lang_layout.addStretch()
        layout.addLayout(lang_layout)
        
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
        self.audio_file_path = None
    
    def select_audio_file(self):
        """Chọn file audio"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Chọn file audio",
            "",
            "Audio Files (*.wav *.mp3 *.ogg *.flac *.m4a);;All Files (*)"
        )
        if file_path:
            self.audio_file_path = file_path
            self.audio_file_label.setText(os.path.basename(file_path))
            self.log(f"Đã chọn file audio: {file_path}")
    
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
        if not self.audio_file_path:
            self.log("Lỗi: Chưa chọn file audio!")
            return
        
        if not os.path.exists(self.audio_file_path):
            self.log(f"Lỗi: File audio không tồn tại: {self.audio_file_path}")
            return
        
        # Lấy ngôn ngữ
        lang_code = self.lang_combo.currentData()
        
        # Output directory
        output_dir = os.path.dirname(self.audio_file_path)
        
        # Disable button
        self.start_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.log_text.clear()
        self.log("Bắt đầu xử lý...")
        
        # Tạo và chạy worker
        self.worker = ExportSrtWorker(
            audio_path=self.audio_file_path,
            lang_code=lang_code,
            output_dir=output_dir
        )
        self.worker.progress.connect(self.log)
        self.worker.finished.connect(self.on_finished)
        self.worker.error.connect(self.on_error)
        self.worker.start()
    
    def on_finished(self, output_srt: str):
        """Xử lý khi hoàn thành"""
        if self.worker:
            self.worker.wait()  # Đợi thread hoàn thành
            self.worker.deleteLater()  # Xóa thread đúng cách
            self.worker = None
        
        self.start_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.log(f"\n✓ Hoàn thành!")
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

