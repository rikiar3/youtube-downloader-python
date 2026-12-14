import customtkinter as ctk
import yt_dlp
import threading
import queue
import os
import sys
import tkinter as tk
from urllib.parse import urlsplit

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

        self.option_menu = ctk.CTkOptionMenu(self, values=["Pilih Format..."], width=300)
        self.option_menu.pack(pady=10)

        # Progress Bar & Percentage Label
        self.progress_bar = ctk.CTkProgressBar(self, width=400)
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=(20, 5))
        
        self.perc_label = ctk.CTkLabel(self, text="0%", font=("Arial", 14))
        self.perc_label.pack(pady=5)

        self.btn_download = ctk.CTkButton(self, text="Download", command=self.start_download_thread, 
                                          fg_color="#2ecc71", hover_color="#27ae60", height=40, font=("Arial", 16, "bold"),
                                          state="disabled")
        self.btn_download.pack(pady=10)
        
        # Status Label diperbesar
        self.status_label = ctk.CTkLabel(self, text="Salin URL YouTube untuk mulai...", font=("Arial", 16), text_color="gray")
        self.status_label.pack(pady=20)

        self.video_info = None
        self.ffmpeg_exe = resource_path("ffmpeg.exe")
        self.ui_updates = queue.Queue()
        self.last_clipboard_text = None
        self.after(50, self.process_ui_updates)
        self.after(300, self.poll_clipboard)

    def process_ui_updates(self):
        while True:
            try:
                update = self.ui_updates.get_nowait()
            except queue.Empty:
                break

            if update[0] == "progress":
                _, percent, text, url = update
                if url is not None and self.url_entry.get() != url:
                    continue
                self.progress_bar.set(percent)
                self.perc_label.configure(text=text)
            elif update[0] == "status":
                _, text, color, font, url = update
                if url is not None and self.url_entry.get() != url:
                    continue
                options = {"text": text, "text_color": color}
                if font is not None:
                    options["font"] = font
                self.status_label.configure(**options)
            elif update[0] == "video_loaded":
                _, url, info, formats = update
                if self.url_entry.get() != url:
                    continue
                self.video_info = info
                self.option_menu.configure(values=formats)
                self.option_menu.set("Pilih Format...")
                self.btn_download.configure(state="normal")
                self.status_label.configure(
                    text=f"Siap: {info['title'][:40]}...", text_color="#3498db"
                )
            elif update[0] == "video_error":
                _, url = update
                if self.url_entry.get() != url:
                    continue
                self.video_info = None
                self.option_menu.configure(values=["Pilih Format..."])
                self.option_menu.set("Pilih Format...")
                self.btn_download.configure(state="disabled")
                self.status_label.configure(
                    text="Link tidak valid atau error", text_color="red"
                )

        self.after(50, self.process_ui_updates)

    def queue_status_update(self, text, color, font=None, url=None):
        self.ui_updates.put(("status", text, color, font, url))

    @staticmethod
    def is_youtube_url(text):
        try:
            parsed = urlsplit(text)
        except ValueError:
            return False

        host = parsed.hostname
        return (
            parsed.scheme in ("http", "https")
            and host is not None
            and (host == "youtube.com" or host.endswith(".youtube.com") or host == "youtu.be")
        )

    def poll_clipboard(self):
        try:
            clipboard_text = self.clipboard_get().strip()
        except tk.TclError:
            clipboard_text = ""

        if clipboard_text != self.last_clipboard_text:
            self.last_clipboard_text = clipboard_text
            if self.is_youtube_url(clipboard_text):
                self.url_entry.delete(0, "end")
                self.url_entry.insert(0, clipboard_text)
                self.load_video(clipboard_text)

        self.after(500, self.poll_clipboard)

    def load_video(self, url):
        self.video_info = None
        self.option_menu.configure(values=["Pilih Format..."])
        self.option_menu.set("Pilih Format...")
        self.btn_download.configure(state="disabled")
        self.progress_bar.set(0)
        self.perc_label.configure(text="0%")
        self.status_label.configure(text="Mengecek video...", text_color="yellow")

        def fetch():
            try:
                with yt_dlp.YoutubeDL() as ydl:
                    info = ydl.extract_info(url, download=False)
                    formats = ["Pilih Format...", "MP3 (High Quality Audio)"]
                    res_seen = set()
                    for f in info.get('formats', []):
                        if f.get('vcodec') != 'none' and f.get('height'):
                            res = f"{f['height']}p ({f['ext']})"
                            if res not in res_seen:
                                formats.append(res)
                                res_seen.add(res)
                    self.ui_updates.put(("video_loaded", url, info, formats))
            except Exception:
                self.ui_updates.put(("video_error", url))

        threading.Thread(target=fetch).start()

    def progress_hook(self, d, url=None):
        if d['status'] == 'downloading':
            total = d.get('total_bytes') or d.get('total_bytes_estimate')
            downloaded = d.get('downloaded_bytes')
            if total and downloaded is not None:
                percent = min(max(downloaded / total, 0), 1)
                text = d.get('_percent_str') or f"{percent:.1%}"
                self.ui_updates.put(("progress", percent, text, url))
        elif d['status'] == 'finished':
            self.ui_updates.put(("progress", 1, "100% - Processing...", url))

    def start_download_thread(self):
        url = self.url_entry.get()
        choice = self.option_menu.get()
        if choice == "Pilih Format..." or not self.video_info:
            return

        self.status_label.configure(text="Sedang mendownload...", text_color="yellow")
        self.progress_bar.set(0)
        threading.Thread(target=self.download, args=(url, choice)).start()

    def download(self, url, choice):
        try:
            if "MP3" in choice:
                opts = {
                    'ffmpeg_location': self.ffmpeg_exe,
                    'format': 'bestaudio/best',
                    'postprocessors': [{'key': 'FFmpegExtractAudio','preferredcodec': 'mp3','preferredquality': '192'}],
                    'outtmpl': '%(title)s.%(ext)s',
                    'progress_hooks': [lambda d: self.progress_hook(d, url)],
                }
            else:
                res = choice.split('p')[0]
                # Menambahkan perintah m4a agar audio terbaca di Windows Media Player
                opts = {
                    'ffmpeg_location': self.ffmpeg_exe,
                    'format': f"bestvideo[height<={res}]+bestaudio[ext=m4a]/best[ext=mp4]/best",
                    'merge_output_format': 'mp4',
                    'outtmpl': '%(title)s.%(ext)s',
                    'progress_hooks': [lambda d: self.progress_hook(d, url)],
                }

            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([url])
            
            self.queue_status_update(
                "DOWNLOAD BERHASIL!", "#2ecc71", ("Arial", 18, "bold"), url
            )
        except Exception as e:
            self.queue_status_update("Gagal download!", "red", url=url)

if __name__ == "__main__":
    app = YoutubeApp()
    app.mainloop()