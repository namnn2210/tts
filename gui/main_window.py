"""
Main Window - Cửa sổ chính với 2 tab
"""
from PySide6.QtWidgets import QMainWindow, QTabWidget
from PySide6.QtGui import QCloseEvent
from gui.tabs.voice_clone_tab import VoiceCloneTab
from gui.tabs.export_srt_tab import ExportSrtTab


class MainWindow(QMainWindow):
    """Cửa sổ chính"""
    
    def __init__(self):
        super().__init__()
        self.tabs = None
        self.voice_clone_tab = None
        self.export_srt_tab = None
        self.init_ui()
    
    def init_ui(self):
        """Khởi tạo giao diện"""
        self.setWindowTitle("Multilingual Voice Studio")
        self.setGeometry(100, 100, 800, 600)
        
        # Tạo tab widget
        self.tabs = QTabWidget()
        
        # Thêm các tab
        self.voice_clone_tab = VoiceCloneTab()
        self.export_srt_tab = ExportSrtTab()
        
        self.tabs.addTab(self.voice_clone_tab, "Voice Clone")
        self.tabs.addTab(self.export_srt_tab, "Export SRT")
        
        self.setCentralWidget(self.tabs)
    
    def closeEvent(self, event: QCloseEvent):
        """Xử lý khi đóng cửa sổ"""
        # Cleanup tất cả workers trước khi đóng
        if self.voice_clone_tab:
            self.voice_clone_tab.cleanup()
        if self.export_srt_tab:
            self.export_srt_tab.cleanup()
        
        # Chấp nhận đóng cửa sổ
        event.accept()

