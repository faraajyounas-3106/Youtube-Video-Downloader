import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess
import threading
import re
import os
import sys
import importlib.util


def yt_dlp_cmd(*args):
    return [sys.executable, "-m", "yt_dlp", *args]


PRESET_QUALITIES = [
    ("bestvideo+bestaudio/best", "Best Quality (video+audio)"),
    ("bestvideo[height<=1440]+bestaudio/best", "1440p QHD"),
    ("bestvideo[height<=1080]+bestaudio/best", "1080p Full HD (Recommended)"),
    ("bestvideo[height<=720]+bestaudio/best", "720p HD"),
    ("bestvideo[height<=480]+bestaudio/best", "480p SD"),
    ("bestvideo[height<=360]+bestaudio/best", "360p"),
    ("bestaudio", "Audio Only (best)"),
]


class YouTubeDownloader:
    def __init__(self, root):
        self.root = root
        self.root.title("YouTube Downloader")
        self.root.geometry("640x480")
        self.root.configure(bg="#111318")
        self.root.resizable(False, False)

        self.download_dir = os.path.expanduser("~/Downloads")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TLabel", background="#111318", foreground="#d4d4d8", font=("Segoe UI", 10))
        style.configure("Title.TLabel", background="#111318", foreground="#e4e4e7", font=("Segoe UI", 16, "bold"))
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=8)
        style.configure("Red.TButton", background="#c93545", foreground="white", font=("Segoe UI", 11, "bold"), padding=10)
        style.map("Red.TButton", background=[("active", "#a82a38")])
        style.configure("TCombobox", fieldbackground="#1e2028", foreground="white", selectbackground="#c93545")

        ttk.Label(root, text="YouTube Downloader", style="Title.TLabel").pack(pady=(20, 4))
        ttk.Label(root, text="Paste a link, pick quality, download.", foreground="#71717a").pack(pady=(0, 16))

        # URL
        url_frame = tk.Frame(root, bg="#111318")
        url_frame.pack(padx=24, fill="x")
        ttk.Label(url_frame, text="Video URL").pack(anchor="w")
        self.url_var = tk.StringVar()
        tk.Entry(
            url_frame, textvariable=self.url_var, font=("Consolas", 10),
            bg="#1e2028", fg="#e4e4e7", insertbackground="#e4e4e7", relief="flat", bd=8,
        ).pack(fill="x", pady=(4, 8))

        # Quality (presets — no fetching needed)
        qual_frame = tk.Frame(root, bg="#111318")
        qual_frame.pack(padx=24, fill="x")
        ttk.Label(qual_frame, text="Select Quality").pack(anchor="w")
        self.quality_var = tk.StringVar()
        self.quality_combo = ttk.Combobox(
            qual_frame, textvariable=self.quality_var, state="readonly",
            font=("Consolas", 10), height=10,
            values=[q[1] for q in PRESET_QUALITIES],
        )
        self.quality_combo.current(2)  # default 1080p
        self.quality_combo.pack(fill="x", pady=(4, 8))

        # Save directory
        dir_frame = tk.Frame(root, bg="#111318")
        dir_frame.pack(padx=24, fill="x")
        ttk.Label(dir_frame, text="Save to").pack(anchor="w")
        dir_row = tk.Frame(dir_frame, bg="#111318")
        dir_row.pack(fill="x", pady=(4, 8))
        self.dir_var = tk.StringVar(value=self.download_dir)
        tk.Entry(
            dir_row, textvariable=self.dir_var, font=("Consolas", 10),
            bg="#1e2028", fg="#e4e4e7", insertbackground="#e4e4e7", relief="flat", bd=8,
        ).pack(side="left", fill="x", expand=True, padx=(0, 6))
        ttk.Button(dir_row, text="Browse", command=self.browse_dir).pack(side="right")

        # Download button
        self.dl_btn = ttk.Button(root, text="Download", style="Red.TButton", command=self.download)
        self.dl_btn.pack(padx=24, fill="x", pady=(12, 4))

        # Progress
        self.progress_var = tk.DoubleVar()
        ttk.Progressbar(root, variable=self.progress_var, maximum=100).pack(padx=24, fill="x", pady=(4, 4))

        # Status
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(root, textvariable=self.status_var, foreground="#71717a", font=("Consolas", 9), wraplength=590).pack(pady=(0, 12))

    def browse_dir(self):
        chosen = filedialog.askdirectory(initialdir=self.download_dir)
        if chosen:
            self.dir_var.set(chosen)
            self.download_dir = chosen

    def download(self):
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("No URL", "Please enter a YouTube URL.")
            return

        if importlib.util.find_spec("yt_dlp") is None:
            messagebox.showerror(
                "yt-dlp missing",
                f'Run:\n"{sys.executable}" -m pip install yt-dlp',
            )
            return

        idx = self.quality_combo.current()
        fmt_id = PRESET_QUALITIES[idx][0]
        out_dir = self.dir_var.get().strip()

        self.dl_btn.config(state="disabled")
        self.progress_var.set(0)
        self.status_var.set("Starting download…")
        threading.Thread(target=self._download_thread, args=(url, fmt_id, out_dir), daemon=True).start()

    def _download_thread(self, url, fmt_id, out_dir):
        try:
            cmd = yt_dlp_cmd(
                "--no-playlist",          # only download the single video, never the playlist
                "-f", fmt_id,
                "--merge-output-format", "mp4",
                "-o", os.path.join(out_dir, "%(title)s.%(ext)s"),
                "--newline",
                "--no-warnings",
                url,
            )
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

            for line in (proc.stdout or []):
                match = re.search(r"\[download\]\s+([\d.]+)%", line)
                if match:
                    pct = min(float(match.group(1)), 100.0)
                    self.root.after(0, lambda p=pct: self.progress_var.set(p))
                    self.root.after(0, lambda p=pct: self.status_var.set(f"Downloading… {p:.1f}%"))

            proc.wait()
            if proc.returncode == 0:
                self.root.after(0, self._done)
            else:
                self.root.after(0, lambda: self._error("Download failed. Check URL, ffmpeg, or age restrictions."))
        except Exception as e:
            self.root.after(0, lambda: self._error(str(e)))

    def _done(self):
        self.progress_var.set(100)
        self.status_var.set("Download complete!")
        self.dl_btn.config(state="normal")
        messagebox.showinfo("Done", "Download complete!")

    def _error(self, msg):
        self.dl_btn.config(state="normal")
        self.status_var.set("Error")
        messagebox.showerror("Error", msg)


if __name__ == "__main__":
    root = tk.Tk()
    YouTubeDownloader(root)
    root.mainloop()
