"""
Script build app cho macOS bằng Nuitka
Tạo file .app bundle từ main.py
"""
import os
import sys
import subprocess
import shutil
from pathlib import Path


def get_project_root():
    """Lấy thư mục root của project"""
    return Path(__file__).parent.absolute()


def check_ffmpeg():
    """Kiểm tra xem FFmpeg có được cài đặt không"""
    try:
        result = subprocess.run(
            ["which", "ffmpeg"],
            capture_output=True,
            text=True,
            check=True
        )
        ffmpeg_path = result.stdout.strip()
        print(f"✓ FFmpeg được tìm thấy: {ffmpeg_path}")
        
        # Kiểm tra ffprobe
        try:
            subprocess.run(
                ["which", "ffprobe"],
                capture_output=True,
                text=True,
                check=True
            )
            print("✓ ffprobe được tìm thấy")
        except subprocess.CalledProcessError:
            print("⚠ ffprobe không được tìm thấy")
            print("  Cài đặt: brew install ffmpeg")
        
        return True
    except subprocess.CalledProcessError:
        print("✗ FFmpeg không được tìm thấy")
        print("  Cài đặt: brew install ffmpeg")
        print("  Hoặc: port install ffmpeg")
        return False


def build_with_nuitka():
    """Build app bằng Nuitka cho macOS"""
    project_root = get_project_root()
    main_file = project_root / "main.py"
    output_dir = project_root / "build_output"
    dist_dir = project_root / "dist"
    
    # Tạo thư mục output
    output_dir.mkdir(exist_ok=True)
    dist_dir.mkdir(exist_ok=True)
    
    print("="*50)
    print("Build app với Nuitka cho macOS")
    print("="*50)
    print(f"Project root: {project_root}")
    print(f"Main file: {main_file}")
    print(f"Output directory: {output_dir}")
    print()
    
    # Kiểm tra Nuitka đã được cài đặt chưa
    try:
        import nuitka
        print(f"✓ Nuitka version: {nuitka.__version__}")
    except ImportError:
        print("✗ Nuitka chưa được cài đặt!")
        print("Cài đặt: pip install nuitka")
        return False
    
    # Kiểm tra FFmpeg (không bắt buộc, chỉ cảnh báo)
    print("\nKiểm tra FFmpeg...")
    check_ffmpeg()
    print()
    
    # Cấu hình Nuitka cho macOS
    print("Chọn chế độ build:")
    print("1. Standalone (thư mục, dễ debug, khuyến nghị)")
    print("2. Onefile (file duy nhất, lớn hơn)")
    choice = input("Chọn (1/2, mặc định 1): ").strip() or "1"
    use_onefile = (choice == "2")
    
    nuitka_args = [
        sys.executable, "-m", "nuitka",
        "--standalone",  # Tạo thư mục chứa executable + dependencies
    ]
    
    if use_onefile:
        nuitka_args.append("--onefile")  # Tạo file executable duy nhất
        print("✓ Chế độ: Onefile (file duy nhất)")
    else:
        print("✓ Chế độ: Standalone (thư mục)")
    
    nuitka_args.extend([
        "--enable-plugin=pyside6",  # Plugin cho PySide6
        "--enable-plugin=anti-bloat",  # Giảm kích thước
        "--output-dir", str(output_dir),
        "--output-filename=MultilingualVoiceStudio",
        
        # macOS specific
        "--macos-create-app-bundle",  # Tạo .app bundle
        "--macos-app-icon=NONE",  # Có thể thêm icon sau
        
        # Include modules
        "--include-module=core",
        "--include-module=gui",
        "--include-module=TTS",
        "--include-module=faster_whisper",
        "--include-module=torch",
        "--include-module=numpy",
        "--include-module=scipy",
        "--include-module=librosa",
        "--include-module=transformers",
        "--include-module=huggingface_hub",
        
        # Exclude models (sẽ download khi chạy)
        "--nofollow-import-to=*.test",
        "--nofollow-import-to=*.tests",
        
        # Optimization
        "--assume-yes-for-downloads",  # Tự động download dependencies
        "--show-progress",
        "--show-memory",
        
        # Main file
        str(main_file),
    ])
    
    print("\nĐang build với Nuitka...")
    print("Lưu ý: Quá trình này có thể mất 10-30 phút tùy máy")
    print()
    
    try:
        result = subprocess.run(nuitka_args, check=True)
        print()
        print("="*50)
        print("✓ Build thành công!")
        print("="*50)
        
        # Kiểm tra file output
        if use_onefile:
            # Onefile mode
            app_file = output_dir / "MultilingualVoiceStudio.app"
            if not app_file.exists():
                app_file = output_dir / "MultilingualVoiceStudio.bin"
        else:
            # Standalone mode
            app_file = output_dir / "MultilingualVoiceStudio.app"
            if not app_file.exists():
                # Tìm trong thư mục dist
                app_file = output_dir / "MultilingualVoiceStudio.dist" / "MultilingualVoiceStudio.app"
        
        if app_file.exists():
            print(f"File .app bundle: {app_file}")
            if app_file.is_dir():
                # .app bundle là thư mục
                size = sum(
                    f.stat().st_size for f in app_file.rglob('*') if f.is_file()
                ) / (1024 * 1024)
                print(f"Kích thước: {size:.2f} MB")
            else:
                size = app_file.stat().st_size / (1024 * 1024)
                print(f"Kích thước: {size:.2f} MB")
            
            # Copy vào dist
            dist_app = dist_dir / "MultilingualVoiceStudio.app"
            if dist_app.exists():
                shutil.rmtree(dist_app)
            if app_file.is_dir():
                shutil.copytree(app_file, dist_app)
            else:
                shutil.copy2(app_file, dist_app)
            print(f"Đã copy vào: {dist_app}")
            
            # Hướng dẫn chạy
            print("\nĐể chạy app:")
            print(f"  open {dist_app}")
            print("\nHoặc:")
            print(f"  {dist_app}/Contents/MacOS/MultilingualVoiceStudio")
        else:
            print("⚠ Không tìm thấy file .app bundle")
            print("Kiểm tra thư mục:", output_dir)
            # Liệt kê các file trong output_dir
            print("\nCác file trong output_dir:")
            for item in output_dir.iterdir():
                print(f"  - {item}")
        
        return True
        
    except subprocess.CalledProcessError as e:
        print()
        print("="*50)
        print("✗ Build thất bại!")
        print("="*50)
        print(f"Lỗi: {e}")
        return False
    except Exception as e:
        print()
        print("="*50)
        print("✗ Lỗi không mong đợi!")
        print("="*50)
        print(f"Lỗi: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Hàm main"""
    print("Nuitka Build Script cho macOS")
    print("="*50)
    print()
    
    # Kiểm tra macOS
    if sys.platform != "darwin":
        print("⚠ Cảnh báo: Script này được thiết kế cho macOS")
        print(f"  Hệ điều hành hiện tại: {sys.platform}")
        response = input("Tiếp tục? (y/n): ").strip().lower()
        if response != 'y':
            print("Đã hủy build.")
            return
    
    response = input("Bắt đầu build? (y/n): ").strip().lower()
    if response != 'y':
        print("Đã hủy build.")
        return
    
    success = build_with_nuitka()
    
    if success:
        print()
        print("="*50)
        print("Hoàn thành!")
        print("="*50)
        print("\nLưu ý:")
        print("1. File .app bundle trong thư mục dist/")
        print("2. Models sẽ được download khi chạy lần đầu")
        print("3. FFmpeg cần được cài đặt trên máy người dùng:")
        print("   brew install ffmpeg")
        print("4. Test trên máy khác (không có Python) để đảm bảo hoạt động")
        print("\nĐể tạo DMG (tùy chọn):")
        print("  hdiutil create -volname 'Multilingual Voice Studio' -srcfolder dist/MultilingualVoiceStudio.app -ov -format UDZO dist/MultilingualVoiceStudio.dmg")
    else:
        print()
        print("Build thất bại. Kiểm tra lỗi ở trên.")


if __name__ == "__main__":
    main()

