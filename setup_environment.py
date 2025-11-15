"""
Script cài đặt môi trường cho Multilingual Voice Studio
Kiểm tra CUDA và cài đặt dependencies phù hợp
"""
import subprocess
import sys
import platform


def check_cuda():
    """Kiểm tra xem hệ thống có hỗ trợ CUDA không"""
    try:
        result = subprocess.run(
            ["nvidia-smi"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            # Parse version từ nvidia-smi output
            output = result.stdout
            if "CUDA Version" in output:
                for line in output.split("\n"):
                    if "CUDA Version" in line:
                        cuda_version = line.split("CUDA Version:")[1].strip().split()[0]
                        print(f"✓ Phát hiện CUDA: {cuda_version}")
                        return True, cuda_version
            return True, None
        return False, None
    except (subprocess.TimeoutExpired, FileNotFoundError, Exception):
        return False, None


def install_pytorch(use_cuda):
    """Cài đặt PyTorch với hoặc không có CUDA"""
    print("\n" + "="*50)
    print("Đang cài đặt PyTorch...")
    print("="*50)
    
    if use_cuda:
        # PyTorch với CUDA (cài latest CUDA version)
        cmd = [
            sys.executable, "-m", "pip", "install",
            "torch", "torchvision", "torchaudio",
            "--index-url", "https://download.pytorch.org/whl/cu121"
        ]
        print("Cài đặt PyTorch với CUDA 12.1...")
    else:
        # PyTorch CPU only
        cmd = [
            sys.executable, "-m", "pip", "install",
            "torch", "torchvision", "torchaudio",
            "--index-url", "https://download.pytorch.org/whl/cpu"
        ]
        print("Cài đặt PyTorch cho CPU...")
    
    try:
        subprocess.run(cmd, check=True)
        print("✓ PyTorch đã được cài đặt thành công")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Lỗi cài đặt PyTorch: {e}")
        return False


def install_requirements():
    """Cài đặt các dependencies từ requirements.txt (không có torch)"""
    print("\n" + "="*50)
    print("Đang cài đặt các dependencies khác...")
    print("="*50)
    
    cmd = [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"]
    
    try:
        subprocess.run(cmd, check=True)
        print("✓ Các dependencies đã được cài đặt thành công")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Lỗi cài đặt dependencies: {e}")
        return False
    except FileNotFoundError:
        print("✗ Không tìm thấy file requirements.txt")
        # Thử cài từng package
        packages = ["PySide6>=6.5.0", "faster-whisper>=0.9.0", "TTS>=0.20.0"]
        print("Đang cài đặt từng package...")
        for pkg in packages:
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", pkg], check=True)
            except:
                print(f"  ⚠ Không thể cài đặt {pkg}")
        return True


def upgrade_pip():
    """Nâng cấp pip"""
    print("\n" + "="*50)
    print("Đang nâng cấp pip...")
    print("="*50)
    
    cmd = [sys.executable, "-m", "pip", "install", "--upgrade", "pip"]
    
    try:
        subprocess.run(cmd, check=True)
        print("✓ pip đã được nâng cấp")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Lỗi nâng cấp pip: {e}")
        return False


def main():
    """Hàm main"""
    print("="*50)
    print("Multilingual Voice Studio - Cài đặt môi trường")
    print("="*50)
    print(f"Python version: {sys.version}")
    print(f"Platform: {platform.system()} {platform.release()}")
    
    # Kiểm tra CUDA
    print("\nĐang kiểm tra CUDA...")
    has_cuda, cuda_version = check_cuda()
    
    if has_cuda:
        print(f"✓ Hệ thống có hỗ trợ CUDA!")
        if cuda_version:
            print(f"  Phiên bản CUDA: {cuda_version}")
    else:
        print("✗ Không phát hiện CUDA, sẽ cài đặt bản CPU")
    
    print("\n" + "="*50)
    response = input("Bắt đầu cài đặt? (y/n): ").strip().lower()
    if response != 'y':
        print("Đã hủy cài đặt.")
        return
    
    # Nâng cấp pip
    if not upgrade_pip():
        print("⚠ Cảnh báo: Không thể nâng cấp pip, tiếp tục...")
    
    # Cài đặt PyTorch trước (vì các package khác có thể phụ thuộc vào nó)
    if not install_pytorch(has_cuda):
        print("✗ Không thể cài đặt PyTorch, dừng cài đặt.")
        return
    
    # Cài đặt các dependencies khác (không có torch)
    if not install_requirements():
        print("⚠ Cảnh báo: Một số dependencies có thể chưa được cài đặt.")
    
    print("\n" + "="*50)
    print("✓ Hoàn thành cài đặt!")
    print("="*50)
    
    # Kiểm tra lại
    print("\nKiểm tra lại các package đã cài đặt:")
    packages = ["torch", "PySide6", "faster_whisper", "TTS"]
    for package in packages:
        try:
            if package == "faster_whisper":
                import faster_whisper
                print(f"  ✓ {package}: OK")
            elif package == "TTS":
                import TTS
                print(f"  ✓ {package}: OK")
            else:
                __import__(package)
                print(f"  ✓ {package}: OK")
        except ImportError:
            print(f"  ✗ {package}: CHƯA CÀI ĐẶT")
    
    print("\n✓ Cài đặt hoàn tất!")
    if has_cuda:
        print("  Lưu ý: Bạn có thể sử dụng device='cuda' trong code để tăng tốc.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nĐã hủy cài đặt.")
    except Exception as e:
        print(f"\n✗ Lỗi không mong muốn: {e}")
        import traceback
        traceback.print_exc()

