# Hướng dẫn Build App cho macOS - Multilingual Voice Studio

## Tổng quan

Ứng dụng được build cho macOS bằng một trong hai công cụ:
1. **Nuitka** (khuyến nghị) - Nhanh hơn, file nhỏ hơn, tạo .app bundle
2. **cx_Freeze** (backup) - Dễ cấu hình hơn nhưng file lớn hơn

## Yêu cầu

### Trước khi build:
1. **Cài đặt Python 3.8+**
   ```bash
   # Kiểm tra Python
   python3 --version
   ```

2. **Cài đặt dependencies**:
   ```bash
   pip3 install -r requirements.txt
   ```

3. **Cài đặt FFmpeg** (không bundle vào app):
   ```bash
   # Sử dụng Homebrew (khuyến nghị)
   brew install ffmpeg
   
   # Hoặc MacPorts
   port install ffmpeg
   ```

4. **Cài đặt build tool**:
   ```bash
   # Nuitka
   pip3 install nuitka
   
   # Hoặc cx_Freeze
   pip3 install cx_Freeze
   ```

## Cách 1: Build với Nuitka (Khuyến nghị)

### Bước 1: Cài đặt Nuitka
```bash
pip3 install nuitka
```

### Bước 2: Build
```bash
python3 build_macos.py
```

Hoặc sử dụng script:
```bash
chmod +x build_macos.sh
./build_macos.sh
```

### Kết quả:
- File `.app bundle` trong thư mục `build_output/` hoặc `dist/`
- Kích thước: ~100-200MB (không bao gồm models)
- Models sẽ được download khi chạy lần đầu

### Ưu điểm:
- ✅ Tạo .app bundle (native macOS app)
- ✅ File nhỏ hơn
- ✅ Tốc độ nhanh hơn
- ✅ Ít lỗi package hơn PyInstaller
- ✅ Hỗ trợ tốt PySide6

### Nhược điểm:
- ⚠️ Build lâu hơn (10-30 phút)
- ⚠️ Cần compiler (Xcode Command Line Tools)

## Cách 2: Build với cx_Freeze

### Bước 1: Cài đặt cx_Freeze
```bash
pip3 install cx_Freeze
```

### Bước 2: Build
```bash
python3 build_macos_cxfreeze.py build
```

### Kết quả:
- Thư mục `build_output/cxfreeze/` chứa executable và dependencies
- Kích thước: ~200-300MB (không bao gồm models)

### Ưu điểm:
- ✅ Dễ cấu hình
- ✅ Hỗ trợ tốt Python packages
- ✅ Không cần compiler

### Nhược điểm:
- ⚠️ File lớn hơn Nuitka
- ⚠️ Nhiều file dependencies
- ⚠️ Không tạo .app bundle tự động (cần tạo thủ công)

## Cách 3: Sử dụng build_macos.sh

Chạy script:
```bash
chmod +x build_macos.sh
./build_macos.sh
```

Script sẽ:
1. Kiểm tra Python
2. Kiểm tra FFmpeg
3. Cho phép chọn phương pháp build
4. Build app

## Cấu trúc sau khi build

### Với Nuitka (standalone):
```
build_output/
└── MultilingualVoiceStudio.app/  (macOS app bundle)
    ├── Contents/
    │   ├── MacOS/
    │   │   └── MultilingualVoiceStudio  (executable)
    │   ├── Resources/
    │   └── Info.plist
    └── (các file dependencies)
```

### Với cx_Freeze:
```
build_output/
└── cxfreeze/
    ├── MultilingualVoiceStudio  (executable)
    ├── lib/
    ├── models/
    └── (các file dependencies)
```

## Lưu ý quan trọng

### 1. FFmpeg không được bundle
- FFmpeg **không được bundle** vào app
- Người dùng cần cài đặt FFmpeg trên máy:
  ```bash
  brew install ffmpeg
  ```
- App sẽ tự động tìm FFmpeg trong PATH

### 2. Models không được bundle
- Models sẽ được **tải về khi chạy lần đầu**
- Đảm bảo có kết nối internet khi chạy lần đầu
- Models được lưu trong thư mục `models/` (trong cùng thư mục với .app)

### 3. Xcode Command Line Tools
- Cần cài đặt Xcode Command Line Tools để build:
  ```bash
  xcode-select --install
  ```

### 4. Code Signing (Tùy chọn)
- Để phân phối app, cần code signing:
  ```bash
  codesign --deep --force --verify --verbose --sign "Developer ID Application: Your Name" MultilingualVoiceStudio.app
  ```

### 5. Notarization (Tùy chọn)
- Để phân phối qua App Store hoặc outside App Store:
  ```bash
  xcrun notarytool submit MultilingualVoiceStudio.app --keychain-profile "AC_PASSWORD" --wait
  ```

### 6. Test trên máy sạch
- **Quan trọng**: Test app trên máy không có Python/dependencies
- Đảm bảo app chạy được mà không cần cài đặt thêm (trừ FFmpeg)

## Tạo DMG (Tùy chọn)

### Sử dụng hdiutil (có sẵn trên macOS):

```bash
# Tạo DMG từ .app bundle
hdiutil create -volname "Multilingual Voice Studio" \
    -srcfolder dist/MultilingualVoiceStudio.app \
    -ov -format UDZO \
    dist/MultilingualVoiceStudio.dmg
```

### Kết quả:
- File `MultilingualVoiceStudio.dmg` trong thư mục `dist/`
- Kích thước: ~100-200MB (không bao gồm models)

## Tạo Installer (Tùy chọn)

### Sử dụng create-dmg (third-party):

1. **Cài đặt create-dmg**:
   ```bash
   brew install create-dmg
   ```

2. **Tạo DMG với installer**:
   ```bash
   create-dmg \
     --volname "Multilingual Voice Studio" \
     --volicon "icon.icns" \
     --window-pos 200 120 \
     --window-size 600 300 \
     --icon-size 100 \
     --icon "MultilingualVoiceStudio.app" 175 120 \
     --hide-extension "MultilingualVoiceStudio.app" \
     --app-drop-link 425 120 \
     "MultilingualVoiceStudio.dmg" \
     "dist/MultilingualVoiceStudio.app"
   ```

## Troubleshooting

### Lỗi: "Xcode Command Line Tools not found"
**Giải pháp**: Cài đặt Xcode Command Line Tools:
```bash
xcode-select --install
```

### Lỗi: "Cannot find module X"
**Giải pháp**: Thêm module vào `packages` trong build script

### Lỗi: "FFmpeg not found"
**Giải pháp**: 
- Cài đặt FFmpeg: `brew install ffmpeg`
- Hoặc đảm bảo FFmpeg có trong PATH

### Lỗi: "Model download failed"
**Giải pháp**: 
- Kiểm tra kết nối internet
- Kiểm tra quyền ghi vào thư mục `models/`
- Kiểm tra dung lượng ổ đĩa

### Lỗi: "App is damaged and can't be opened"
**Giải pháp**: 
- Code sign app:
  ```bash
  codesign --deep --force --verify --verbose --sign "Developer ID Application: Your Name" MultilingualVoiceStudio.app
  ```
- Hoặc xóa quarantine:
  ```bash
  xattr -d com.apple.quarantine MultilingualVoiceStudio.app
  ```

## Tối ưu hóa

### Giảm kích thước file:
1. Sử dụng Nuitka với `--standalone` (không phải `--onefile`)
2. Exclude các packages không cần thiết
3. Sử dụng `--enable-plugin=anti-bloat`

### Tăng tốc độ build:
1. Sử dụng `--jobs=4` (số CPU cores)
2. Cache build với `--cache-dir`
3. Bỏ `--onefile` nếu không cần (nhanh hơn)

## So sánh với Windows

### Khác biệt:
1. **FFmpeg**: 
   - Windows: Bundle vào app
   - macOS: Cài đặt qua Homebrew (không bundle)

2. **File output**:
   - Windows: `.exe` file
   - macOS: `.app` bundle (thư mục)

3. **Code Signing**:
   - Windows: Tùy chọn
   - macOS: Khuyến nghị (cần để phân phối)

4. **Installation**:
   - Windows: `.exe` installer (Inno Setup)
   - macOS: `.dmg` file hoặc `.pkg` installer

## Kết luận

- **Khuyến nghị**: Sử dụng **Nuitka** với `--standalone` (không phải `--onefile`)
- **FFmpeg**: Không bundle, cài đặt qua Homebrew
- **Models**: Không bundle, download khi chạy
- **Test**: Luôn test trên máy sạch trước khi phân phối
- **Code Signing**: Khuyến nghị để phân phối app

## Tài liệu tham khảo

- Nuitka: https://nuitka.net/
- cx_Freeze: https://cx-freeze.readthedocs.io/
- Homebrew: https://brew.sh/
- FFmpeg: https://ffmpeg.org/
- Code Signing: https://developer.apple.com/documentation/security/notarizing_macos_software_before_distribution

