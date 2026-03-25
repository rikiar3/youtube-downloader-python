\# Modern YouTube Downloader (GUI)



Aplikasi desktop sederhana berbasis Python untuk mengunduh video atau audio (MP3) dari YouTube dengan antarmuka modern menggunakan `CustomTkinter` dan `yt-dlp`.



\## ✨ Fitur

\- \*\*Download Video \& Audio:\*\* Pilihan resolusi MP4 atau konversi otomatis ke MP3.

\- \*\*Progress Bar:\*\* Indikator persentase unduhan secara real-time.

\- \*\*Fix Audio:\*\* Memastikan hasil download MP4 memiliki suara (fix Opus codec).



\## 🛠️ Langkah Penggunaan \& Build ke .exe



Ikuti langkah berikut untuk menjalankan atau membungkus aplikasi ini:



\### 1. Persiapan Environment

Pastikan Anda sudah menginstal Python, lalu jalankan perintah berikut di terminal untuk menginstal library yang dibutuhkan:

```bash

pip install yt-dlp customtkinter pyinstaller





Persiapan FFmpeg

Aplikasi ini membutuhkan FFmpeg agar bisa menggabungkan video/audio dan konversi ke MP3:



Download FFmpeg (essentials) dari gyan.dev.



Ekstrak dan ambil file ffmpeg.exe dari dalam folder bin.



Letakkan ffmpeg.exe di folder yang sama dengan file youtube\_downloader.py.



3\. Cara Menjalankan (Development)

Untuk mencoba aplikasi langsung dari source code:



Bash

python youtube\_downloader.py

4\. Cara Membuat File .exe (Build)

Jika ingin membungkusnya menjadi satu file aplikasi yang bisa dijalankan di laptop lain:



Bash

pyinstaller --noconsole --onefile --add-binary "ffmpeg.exe;." youtube\_downloader.py

Hasil .exe akan muncul di dalam folder dist/.

