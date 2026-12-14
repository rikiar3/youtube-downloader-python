# YouTube Downloader

Aplikasi desktop Python untuk mengunduh video YouTube atau audio MP3. Aplikasi
memantau clipboard saat terbuka: salin URL YouTube, lalu aplikasi otomatis
memeriksa video dan menampilkan judul serta pilihan format.

## Fitur

- Download video dalam pilihan resolusi atau audio MP3.
- Progress download diperbarui secara real-time.
- URL YouTube otomatis terdeteksi dari clipboard.

## Menjalankan dari clone GitHub (Windows PowerShell)

### 1. Pasang prasyarat

Jika belum terpasang, install Git dan Python 3.14 melalui `winget`:

```powershell
winget install --id Git.Git -e
winget install --id Python.Python.3.14 -e
```

Setelah instalasi, buka PowerShell baru. Clone repository dan masuk ke foldernya:

```powershell
git clone https://github.com/rikiar3/youtube-downloader-python.git
cd youtube-downloader-python
```

### 2. Install library Python

```powershell
py -m pip install --upgrade pip
py -m pip install yt-dlp customtkinter
```

### 3. Download FFmpeg

FFmpeg diperlukan untuk menggabungkan audio/video dan mengonversi audio ke MP3.
Perintah berikut mengunduh FFmpeg Essentials dan menyalin executable yang
dibutuhkan ke folder aplikasi:

```powershell
$zip = "$env:TEMP\ffmpeg-essentials.zip"
$dir = "$env:TEMP\ffmpeg-essentials"
Invoke-WebRequest -Uri "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip" -OutFile $zip
Expand-Archive -Path $zip -DestinationPath $dir -Force
$build = Get-ChildItem -Path $dir -Directory | Select-Object -First 1
Copy-Item "$($build.FullName)\bin\ffmpeg.exe" .\ffmpeg.exe
Copy-Item "$($build.FullName)\bin\ffprobe.exe" .\ffprobe.exe
.\ffmpeg.exe -version
```

Unduhan arsip FFmpeg berukuran sekitar 100 MB. Perintah terakhir akan
menampilkan versi jika FFmpeg berhasil disiapkan.

### 4. Jalankan aplikasi

```powershell
py app.py
```

Biarkan aplikasi terbuka, lalu salin URL video YouTube. URL akan otomatis
dimasukkan dan diperiksa. Setelah judul dan pilihan format muncul, pilih format
dan klik **Download**. Salin URL video lain untuk mengulang.

## Build menjadi `.exe` (opsional)

Install PyInstaller:

```powershell
py -m pip install pyinstaller
```

Build aplikasi beserta FFmpeg:

```powershell
py -m PyInstaller --noconsole --onefile --add-binary "ffmpeg.exe;." --add-binary "ffprobe.exe;." app.py
```

File hasil build akan berada di folder `dist/`.
