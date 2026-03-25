import customtkinter as ctk
import yt_dlp
import threading
import os
import sys

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class YoutubeApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Modern YT Downloader v2")
        self.geometry("600x550")
        
        # UI Elements
        self.label = ctk.CTkLabel(self, text="YouTube Downloader", font=("Arial", 24, "bold"))
        self.label.pack(pady=20)

        self.url_entry = ctk.CTkEntry(self, width=450, placeholder_text="Paste link di sini...")
        self.url_entry.pack(pady=10)

        self.btn_check = ctk.CTkButton(self, text="Cek Video / Resolusi", command=self.check_video)
        self.btn_check.pack(pady=10)

        self.option_menu = ctk.CTkOptionMenu(self, values=["Pilih Format..."], width=300)
        self.option_menu.pack(pady=10)

        # Progress Bar & Percentage Label
        self.progress_bar = ctk.CTkProgressBar(self, width=400)
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=(20, 5))
        
        self.perc_label = ctk.CTkLabel(self, text="0%", font=("Arial", 14))
        self.perc_label.pack(pady=5)

        self.btn_download = ctk.CTkButton(self, text="Download", command=self.start_download_thread, 
                                          fg_color="#2ecc71", hover_color="#27ae60", height=40, font=("Arial", 16, "bold"))
        self.btn_download.pack(pady=10)
        
        # Status Label diperbesar
        self.status_label = ctk.CTkLabel(self, text="Status: Menunggu link...", font=("Arial", 16), text_color="gray")
        self.status_label.pack(pady=20)

        self.video_info = None
        self.ffmpeg_exe = resource_path("ffmpeg.exe")

    def progress_hook(self, d):
        if d['status'] == 'downloading':
            p = d.get('_percent_str', '0%').replace('%','')
            try:
                percent = float(p) / 100
                self.progress_bar.set(percent)
                self.perc_label.configure(text=f"{d['_percent_str']}")
            except:
                pass
        elif d['status'] == 'finished':
            self.progress_bar.set(1)
            self.perc_label.configure(text="100% - Processing...")

    def check_video(self):
        url = self.url_entry.get()
        if not url: return
        self.status_label.configure(text="Mengecek video...", text_color="yellow")
        
        def fetch():
            try:
                with yt_dlp.YoutubeDL() as ydl:
                    info = ydl.extract_info(url, download=False)
                    self.video_info = info
                    formats = ["MP3 (High Quality Audio)"]
                    res_seen = set()
                    for f in info.get('formats', []):
                        if f.get('vcodec') != 'none' and f.get('height'):
                            res = f"{f['height']}p ({f['ext']})"
                            if res not in res_seen:
                                formats.append(res)
                                res_seen.add(res)
                    self.option_menu.configure(values=formats)
                    self.status_label.configure(text=f"Siap: {info['title'][:40]}...", text_color="#3498db")
            except Exception as e:
                self.status_label.configure(text="Link tidak valid atau error", text_color="red")
        threading.Thread(target=fetch).start()

    def start_download_thread(self):
        threading.Thread(target=self.download).start()

    def download(self):
        url = self.url_entry.get()
        choice = self.option_menu.get()
        if choice == "Pilih Format..." or not self.video_info: return

        self.status_label.configure(text="Sedang mendownload...", text_color="yellow")
        self.progress_bar.set(0)
        
        try:
            if "MP3" in choice:
                opts = {
                    'ffmpeg_location': self.ffmpeg_exe,
                    'format': 'bestaudio/best',
                    'postprocessors': [{'key': 'FFmpegExtractAudio','preferredcodec': 'mp3','preferredquality': '192'}],
                    'outtmpl': '%(title)s.%(ext)s',
                    'progress_hooks': [self.progress_hook],
                }
            else:
                res = choice.split('p')[0]
                # Menambahkan perintah m4a agar audio terbaca di Windows Media Player
                opts = {
                    'ffmpeg_location': self.ffmpeg_exe,
                    'format': f"bestvideo[height<={res}]+bestaudio[ext=m4a]/best[ext=mp4]/best",
                    'merge_output_format': 'mp4',
                    'outtmpl': '%(title)s.%(ext)s',
                    'progress_hooks': [self.progress_hook],
                }

            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([url])
            
            self.status_label.configure(text="DOWNLOAD BERHASIL!", text_color="#2ecc71", font=("Arial", 18, "bold"))
        except Exception as e:
            self.status_label.configure(text="Gagal download!", text_color="red")

if __name__ == "__main__":
    app = YoutubeApp()
    app.mainloop()