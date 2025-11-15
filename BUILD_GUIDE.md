# Hướng dẫn Build App - Multilingual Voice Studio

## Tổng quan

Ứng dụng được build bằng một trong hai công cụ:
1. **Nuitka** (khuyến nghị) - Nhanh hơn, file nhỏ hơn, ít lỗi hơn
2. **cx_Freeze** (backup) - Dễ cấu hình hơn nhưng file lớn hơn

## Yêu cầu

### Trước khi build:
1. **Cài đặt Python 3.8+**
2. **Cài đặt dependencies**: `pip install -r requirements.txt`
3. **Cài đặt build tool**:
   - Nuitka: `pip install nuitka`
   - cx_Freeze: `pip install cx_Freeze`

### Files cần có:
- `main.py` - Entry point
- `core/` - Core modules
- `gui/` - GUI modules
- `ffmpeg/` - FFmpeg executables (ffmpeg.exe, ffprobe.exe, ffplay.exe)
- `models/` - Thư mục models (sẽ được tạo khi chạy)

## Cách 1: Build với Nuitka (Khuyến nghị)

### Bước 1: Cài đặt Nuitka
```bash
pip install nuitka
```

### Bước 2: Build
```bash
python build_nuitka.py
```

Hoặc chạy trực tiếp:
```bash
python -m nuitka --standalone --onefile --enable-plugin=pyside6 --enable-plugin=anti-bloat --windows-console-mode=disable --include-data-dir=ffmpeg=ffmpeg --output-dir=build_output --output-filename=MultilingualVoiceStudio.exe main.py
```

### Kết quả:
- File `.exe` trong thư mục `build_output/` hoặc `dist/`
- Kích thước: ~100-200MB (không bao gồm models)
- Models sẽ được download khi chạy lần đầu

### Ưu điểm:
- ✅ File nhỏ hơn
- ✅ Tốc độ nhanh hơn
- ✅ Ít lỗi package hơn PyInstaller
- ✅ Hỗ trợ tốt PySide6

### Nhược điểm:
- ⚠️ Build lâu hơn (10-30 phút)
- ⚠️ Cần compiler (Visual C++ Build Tools trên Windows)

## Cách 2: Build với cx_Freeze

### Bước 1: Cài đặt cx_Freeze
```bash
pip install cx_Freeze
```

### Bước 2: Build
```bash
python build_cxfreeze_setup.py build
```

### Kết quả:
- Thư mục `build_output/cxfreeze/` chứa file .exe và dependencies
- Kích thước: ~200-300MB (không bao gồm models)

### Ưu điểm:
- ✅ Dễ cấu hình
- ✅ Hỗ trợ tốt Python packages
- ✅ Không cần compiler

### Nhược điểm:
- ⚠️ File lớn hơn Nuitka
- ⚠️ Nhiều file dependencies

## Cách 3: Sử dụng build.bat (Windows)

Chạy file `build.bat` và chọn phương pháp build:

```bash
build.bat
```

## Cấu trúc sau khi build

### Với Nuitka (onefile):
```
dist/
└── MultilingualVoiceStudio.exe  (file duy nhất, ~100-200MB)
```

### Với Nuitka (standalone):
```
build_output/
└── MultilingualVoiceStudio.dist/
    ├── MultilingualVoiceStudio.exe
    ├── ffmpeg/
    │   ├── ffmpeg.exe
    │   ├── ffprobe.exe
    │   └── ffplay.exe
    └── (các file dependencies)
```

### Với cx_Freeze:
```
build_output/
└── cxfreeze/
    ├── MultilingualVoiceStudio.exe
    ├── ffmpeg/
    │   ├── ffmpeg.exe
    │   ├── ffprobe.exe
    │   └── ffplay.exe
    ├── lib/
    ├── python3X.dll
    └── (các file dependencies)
```

## Lưu ý quan trọng

### 1. Models không được bundle
- Models sẽ được **tải về khi chạy lần đầu**
- Đảm bảo có kết nối internet khi chạy lần đầu
- Models được lưu trong thư mục `models/` (trong cùng thư mục với .exe)

### 2. FFmpeg
- FFmpeg **được bundle** trong thư mục `ffmpeg/`
- Đảm bảo file `ffmpeg.exe`, `ffprobe.exe`, `ffplay.exe` có trong thư mục `ffmpeg/`

### 3. Visual C++ Redistributable
- Người dùng cần cài **Visual C++ Redistributable** để chạy app
- Download: https://aka.ms/vs/17/release/vc_redist.x64.exe
- Có thể bundle vào installer (xem phần Tạo Installer)

### 4. Test trên máy sạch
- **Quan trọng**: Test app trên máy không có Python/dependencies
- Đảm bảo app chạy được mà không cần cài đặt thêm

## Tạo Installer (Tùy chọn)

### Sử dụng Inno Setup

1. **Cài đặt Inno Setup**: https://jrsoftware.org/isdl.php

2. **Tạo file script** (`installer.iss`):
```iss
[Setup]
AppName=Multilingual Voice Studio
AppVersion=1.0.0
DefaultDirName={pf}\MultilingualVoiceStudio
DefaultGroupName=Multilingual Voice Studio
OutputDir=installer_output
OutputBaseFilename=MultilingualVoiceStudio_Setup
Compression=lzma
SolidCompression=yes

[Files]
Source: "dist\MultilingualVoiceStudio.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "ffmpeg\*"; DestDir: "{app}\ffmpeg"; Flags: ignoreversion recursesubdirs
Source: "models\.gitkeep"; DestDir: "{app}\models"; Flags: ignoreversion

[Icons]
Name: "{group}\Multilingual Voice Studio"; Filename: "{app}\MultilingualVoiceStudio.exe"
Name: "{commondesktop}\Multilingual Voice Studio"; Filename: "{app}\MultilingualVoiceStudio.exe"

[Run]
Filename: "{app}\MultilingualVoiceStudio.exe"; Description: "Launch Multilingual Voice Studio"; Flags: nowait postinstall skipifsilent
```

3. **Build installer**:
   - Mở Inno Setup Compiler
   - Load file `installer.iss`
   - Build → Compile

### Kết quả:
- File `MultilingualVoiceStudio_Setup.exe` trong thư mục `installer_output/`
- Kích thước: ~150-250MB (không bao gồm models)

## Troubleshooting

### Lỗi: "Microsoft Visual C++ 14.0 or greater is required"
**Giải pháp**: Cài đặt Visual C++ Build Tools hoặc Visual Studio

### Lỗi: "Cannot find module X"
**Giải pháp**: Thêm module vào `packages` trong build script

### Lỗi: "FFmpeg not found"
**Giải pháp**: Đảm bảo thư mục `ffmpeg/` có trong project và được include khi build

### Lỗi: "Model download failed"
**Giải pháp**: 
- Kiểm tra kết nối internet
- Kiểm tra quyền ghi vào thư mục `models/`
- Kiểm tra dung lượng ổ đĩa

## Tối ưu hóa

### Giảm kích thước file:
1. Sử dụng Nuitka với `--onefile`
2. Exclude các packages không cần thiết
3. Sử dụng `--enable-plugin=anti-bloat`

### Tăng tốc độ build:
1. Sử dụng `--jobs=4` (số CPU cores)
2. Cache build với `--cache-dir`
3. Bỏ `--onefile` nếu không cần (nhanh hơn)

## Kết luận

- **Khuyến nghị**: Sử dụng **Nuitka** với `--standalone` (không phải `--onefile`) để dễ debug và update
- **Models**: Không bundle, download khi chạy
- **FFmpeg**: Bundle vào app
- **Test**: Luôn test trên máy sạch trước khi phân phối

