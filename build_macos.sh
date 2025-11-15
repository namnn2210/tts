#!/bin/bash
# Script build cho macOS
# Chạy: chmod +x build_macos.sh && ./build_macos.sh

echo "========================================"
echo "Multilingual Voice Studio - Build Script for macOS"
echo "========================================"
echo

# Kiểm tra Python
if ! command -v python3 &> /dev/null; then
    echo "Lỗi: Python3 chưa được cài đặt hoặc không có trong PATH"
    exit 1
fi

echo "Python version:"
python3 --version
echo

# Kiểm tra FFmpeg
echo "Kiểm tra FFmpeg..."
if command -v ffmpeg &> /dev/null; then
    echo "✓ FFmpeg được tìm thấy: $(which ffmpeg)"
else
    echo "⚠ FFmpeg không được tìm thấy"
    echo "  Cài đặt: brew install ffmpeg"
    echo "  Hoặc: port install ffmpeg"
    echo
    read -p "Tiếp tục build? (y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Đã hủy build."
        exit 0
    fi
fi

echo
echo "Chọn phương pháp build:"
echo "1. Nuitka (khuyến nghị - nhanh, nhỏ hơn)"
echo "2. cx_Freeze (backup - dễ cấu hình)"
echo "3. Thoát"
echo

read -p "Nhập lựa chọn (1/2/3): " choice

case $choice in
    1)
        echo
        echo "Đang build với Nuitka..."
        echo
        # Kiểm tra Nuitka
        if ! python3 -c "import nuitka" 2>/dev/null; then
            echo "Nuitka chưa được cài đặt. Đang cài đặt..."
            pip3 install nuitka
        fi
        python3 build_macos.py
        ;;
    2)
        echo
        echo "Đang build với cx_Freeze..."
        echo
        # Kiểm tra cx_Freeze
        if ! python3 -c "import cx_Freeze" 2>/dev/null; then
            echo "cx_Freeze chưa được cài đặt. Đang cài đặt..."
            pip3 install cx_Freeze
        fi
        python3 build_macos_cxfreeze.py build
        echo
        echo "Build hoàn thành! Kiểm tra thư mục build_output/cxfreeze/"
        ;;
    3)
        echo "Đã hủy build."
        exit 0
        ;;
    *)
        echo "Lựa chọn không hợp lệ."
        exit 1
        ;;
esac

echo
echo "========================================"
echo "Hoàn thành!"
echo "========================================"
echo
echo "Lưu ý:"
echo "1. File .app bundle trong thư mục dist/ hoặc build_output/"
echo "2. Models sẽ được download khi chạy lần đầu"
echo "3. FFmpeg cần được cài đặt trên máy người dùng:"
echo "   brew install ffmpeg"
echo
echo "Để chạy app:"
echo "  open dist/MultilingualVoiceStudio.app"
echo
echo "Để tạo DMG (tùy chọn):"
echo "  hdiutil create -volname 'Multilingual Voice Studio' -srcfolder dist/MultilingualVoiceStudio.app -ov -format UDZO dist/MultilingualVoiceStudio.dmg"

