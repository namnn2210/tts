"""
Script test Nuitka với cấu hình đơn giản để debug
"""
import sys
import subprocess
from pathlib import Path

def test_nuitka():
    """Test Nuitka với cấu hình tối thiểu"""
    project_root = Path(__file__).parent.absolute()
    main_file = project_root / "main.py"
    
    print("="*50)
    print("Test Nuitka - Cấu hình đơn giản")
    print("="*50)
    print()
    
    # Test 1: Kiểm tra Nuitka có chạy được không
    print("1. Kiểm tra Nuitka...")
    try:
        result = subprocess.run(
            [sys.executable, "-m", "nuitka", "--version"],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            print(f"   ✓ Nuitka: {result.stdout.strip()}")
        else:
            print(f"   ✗ Lỗi: {result.stderr}")
            return False
    except Exception as e:
        print(f"   ✗ Lỗi: {e}")
        return False
    
    # Test 2: Build đơn giản (không có plugins phức tạp)
    print("\n2. Test build đơn giản...")
    print("   (Chỉ build với --standalone, không có plugins)")
    
    simple_args = [
        sys.executable, "-m", "nuitka",
        "--standalone",
        "--output-dir", str(project_root / "test_build"),
        str(main_file)
    ]
    
    print(f"   Command: {' '.join(simple_args)}")
    print()
    
    try:
        result = subprocess.run(simple_args, check=True, timeout=600)
        print("   ✓ Build đơn giản thành công!")
        return True
    except subprocess.TimeoutExpired:
        print("   ⚠ Timeout (có thể đang build, đợi thêm...)")
        return False
    except subprocess.CalledProcessError as e:
        print(f"   ✗ Build thất bại: exit code {e.returncode}")
        print("   Xem output ở trên để biết lỗi chi tiết")
        return False
    except Exception as e:
        print(f"   ✗ Lỗi: {e}")
        return False

if __name__ == "__main__":
    test_nuitka()

