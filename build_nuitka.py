"""
Script build app bằng Nuitka
Tạo file .exe từ main.py
"""
import os
import sys
import subprocess
import shutil
from pathlib import Path


def get_project_root():
    """Lấy thư mục root của project"""
    return Path(__file__).parent.absolute()


def build_with_nuitka():
    """Build app bằng Nuitka"""
    project_root = get_project_root()
    main_file = project_root / "main.py"
    output_dir = project_root / "build_output"
    dist_dir = project_root / "dist"
    
    # Tạo thư mục output
    output_dir.mkdir(exist_ok=True)
    dist_dir.mkdir(exist_ok=True)
    
    print("="*50)
    print("Build app với Nuitka")
    print("="*50)
    print(f"Project root: {project_root}")
    print(f"Main file: {main_file}")
    print(f"Output directory: {output_dir}")
    print()
    
    # Kiểm tra Nuitka đã được cài đặt chưa
    try:
        import nuitka
        # Nuitka có thể không có __version__, thử kiểm tra cách khác
        try:
            version = getattr(nuitka, '__version__', 'Unknown')
            if version != 'Unknown':
                print(f"✓ Nuitka version: {version}")
            else:
                print("✓ Nuitka đã được cài đặt")
        except:
            print("✓ Nuitka đã được cài đặt")
    except ImportError:
        print("✗ Nuitka chưa được cài đặt!")
        print("Cài đặt: pip install nuitka")
        return False
    
    # Cấu hình Nuitka
    # Lưu ý: --onefile tạo file duy nhất nhưng lớn hơn và khó debug
    # --standalone tạo thư mục nhưng dễ debug và update hơn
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
        nuitka_args.append("--onefile")  # Tạo file .exe duy nhất
        print("✓ Chế độ: Onefile (file duy nhất)")
    else:
        print("✓ Chế độ: Standalone (thư mục)")
    
    nuitka_args.extend([
        "--enable-plugin=pyside6",  # Plugin cho PySide6
        f"--output-dir={output_dir}",  # Phải dùng format --output-dir=value
        "--output-filename=MultilingualVoiceStudio.exe",
        
        # Include data files (FFmpeg) - chỉ nếu thư mục tồn tại
        f"--include-data-dir={project_root / 'ffmpeg'}=ffmpeg",
        
        # Include modules (chỉ những cái cần thiết)
        "--include-module=core",
        "--include-module=gui",
        
        # Windows specific
        "--windows-console-mode=disable",  # Không hiển thị console (GUI app)
        
        # Optimization
        "--assume-yes-for-downloads",  # Tự động download dependencies
        "--show-progress",
        "--show-memory",
        
        # Main file
        str(main_file),
    ])
    
    print("Đang build với Nuitka...")
    print("Lưu ý: Quá trình này có thể mất 10-30 phút tùy máy")
    print()
    print("Command:")
    print(" ".join(nuitka_args))
    print()
    print("-" * 50)
    print("Nuitka output:")
    print("-" * 50)
    
    try:
        # Chạy Nuitka và hiển thị output trực tiếp
        # Output sẽ được hiển thị real-time trong console
        result = subprocess.run(
            nuitka_args,
            check=True
        )
        print()
        print("="*50)
        print("✓ Build thành công!")
        print("="*50)
        
        # Kiểm tra file output
        exe_file = output_dir / "MultilingualVoiceStudio.dist" / "MultilingualVoiceStudio.exe"
        if not exe_file.exists():
            # Thử tìm trong thư mục khác (onefile mode)
            exe_file = output_dir / "MultilingualVoiceStudio.exe"
        
        if exe_file.exists():
            print(f"File executable: {exe_file}")
            print(f"Kích thước: {exe_file.stat().st_size / (1024*1024):.2f} MB")
            
            # Copy vào dist
            dist_exe = dist_dir / "MultilingualVoiceStudio.exe"
            shutil.copy2(exe_file, dist_exe)
            print(f"Đã copy vào: {dist_exe}")
        else:
            print("⚠ Không tìm thấy file executable")
            print("Kiểm tra thư mục:", output_dir)
        
        return True
        
    except subprocess.CalledProcessError as e:
        print()
        print("="*50)
        print("✗ Build thất bại!")
        print("="*50)
        print(f"Exit code: {e.returncode}")
        print("\nLỗi đã được hiển thị ở trên (trong Nuitka output).")
        print("\nCác nguyên nhân thường gặp:")
        print("1. Thiếu Visual C++ Build Tools")
        print("   → Cài đặt: https://visualstudio.microsoft.com/visual-cpp-build-tools/")
        print("2. Thiếu dependencies hoặc lỗi import module")
        print("   → Kiểm tra: pip list")
        print("3. Lỗi cấu hình Nuitka")
        print("   → Thử chạy Nuitka trực tiếp để xem lỗi chi tiết")
        print("\nĐể debug, thử chạy:")
        print("  python -m nuitka --standalone --enable-plugin=pyside6 main.py")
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
    print("Nuitka Build Script")
    print("="*50)
    print()
    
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
        print("1. File .exe trong thư mục dist/")
        print("2. Models sẽ được download khi chạy lần đầu")
        print("3. Đảm bảo FFmpeg được bundle trong thư mục ffmpeg/")
        print("4. Test trên máy khác (không có Python) để đảm bảo hoạt động")
    else:
        print()
        print("Build thất bại. Kiểm tra lỗi ở trên.")


if __name__ == "__main__":
    main()

