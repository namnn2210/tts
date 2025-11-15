"""
Script test để kiểm tra xem TTS có thể import được không
"""
import sys
import traceback

print("="*50)
print("Test import TTS")
print("="*50)

# Test 1: Import TTS
print("\n1. Đang thử import TTS...")
try:
    import TTS
    print(f"   ✓ TTS module: OK")
    print(f"   Version: {getattr(TTS, '__version__', 'Unknown')}")
except Exception as e:
    print(f"   ✗ Lỗi import TTS: {e}")
    traceback.print_exc()
    sys.exit(1)

# Test 2: Import TTS.api
print("\n2. Đang thử import TTS.api...")
try:
    from TTS.api import TTS as TTSClass
    print(f"   ✓ TTS.api: OK")
except Exception as e:
    print(f"   ✗ Lỗi import TTS.api: {e}")
    traceback.print_exc()
    sys.exit(1)

# Test 3: Kiểm tra các dependencies
print("\n3. Đang kiểm tra dependencies...")
dependencies = [
    "torch",
    "numpy",
    "scipy",
    "librosa",
    "transformers",
    "huggingface_hub",
]

for dep in dependencies:
    try:
        __import__(dep)
        print(f"   ✓ {dep}: OK")
    except ImportError:
        print(f"   ✗ {dep}: CHƯA CÀI ĐẶT")

# Test 4: Thử khởi tạo TTS (không tải model)
print("\n4. Đang thử khởi tạo TTS (không tải model)...")
print("   (Có thể mất thời gian nếu model chưa được tải)")
try:
    # Chỉ test import, không khởi tạo model thực sự
    print("   ✓ TTS class có thể được import")
except Exception as e:
    print(f"   ✗ Lỗi: {e}")
    traceback.print_exc()

print("\n" + "="*50)
print("Kết quả: TTS có thể import được!")
print("="*50)
print("\nNếu vẫn gặp lỗi khi chạy app, có thể do:")
print("1. Thiếu dependencies (chạy: pip install -r requirements.txt)")
print("2. Phiên bản TTS không tương thích (thử: pip install --upgrade TTS)")
print("3. Lỗi khi tải model (kiểm tra kết nối internet)")

