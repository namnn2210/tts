# Hướng dẫn Build App - Tóm tắt nhanh

## Windows

### 1. Build với Nuitka (Khuyến nghị)

```bash
# Cài đặt Nuitka
pip install nuitka

# Build
python build_nuitka.py
```

### 2. Build với cx_Freeze (Backup)

```bash
# Cài đặt cx_Freeze
pip install cx_Freeze

# Build
python build_cxfreeze_setup.py build
```

### 3. Sử dụng build.bat

```bash
build.bat
```

### Kết quả:
- **Nuitka**: File `.exe` trong `build_output/` hoặc `dist/`
- **cx_Freeze**: Thư mục `build_output/cxfreeze/` chứa .exe và dependencies

### Lưu ý:
1. **Models không được bundle** - Sẽ download khi chạy lần đầu
2. **FFmpeg được bundle** - Trong thư mục `ffmpeg/`
3. **Test trên máy sạch** - Đảm bảo app chạy được không cần Python

### Tạo Installer:
1. Cài đặt Inno Setup: https://jrsoftware.org/isdl.php
2. Mở file `installer.iss` trong Inno Setup Compiler
3. Build → Compile

---

## macOS

### 1. Build với Nuitka (Khuyến nghị)

```bash
# Cài đặt Nuitka
pip3 install nuitka

# Build
python3 build_macos.py
```

### 2. Build với cx_Freeze (Backup)

```bash
# Cài đặt cx_Freeze
pip3 install cx_Freeze

# Build
python3 build_macos_cxfreeze.py build
```

### 3. Sử dụng build_macos.sh

```bash
chmod +x build_macos.sh
./build_macos.sh
```

### Kết quả:
- **Nuitka**: File `.app bundle` trong `build_output/` hoặc `dist/`
- **cx_Freeze**: Thư mục `build_output/cxfreeze/` chứa executable và dependencies

### Lưu ý:
1. **Models không được bundle** - Sẽ download khi chạy lần đầu
2. **FFmpeg KHÔNG được bundle** - Cài đặt qua Homebrew: `brew install ffmpeg`
3. **Test trên máy sạch** - Đảm bảo app chạy được không cần Python

### Tạo DMG:
```bash
hdiutil create -volname "Multilingual Voice Studio" \
    -srcfolder dist/MultilingualVoiceStudio.app \
    -ov -format UDZO \
    dist/MultilingualVoiceStudio.dmg
```

---

## Xem chi tiết

- **Windows**: Xem file `BUILD_GUIDE.md`
- **macOS**: Xem file `BUILD_MACOS_GUIDE.md`

