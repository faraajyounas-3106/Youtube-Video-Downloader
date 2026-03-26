YouTube Video Downloader
A lightweight, modern Desktop GUI for downloading YouTube videos. Built with Python, Tkinter, and yt-dlp.

✨ Features
Modern Dark UI: Clean interface with a dark theme for better visibility.

Quality Selection: Choose from 360p up to 1440p (QHD).

Audio Extraction: Option to download high-quality audio only.

Real-time Progress: Visual progress bar and percentage updates during downloads.

Multi-threaded: Downloads run in the background to keep the UI responsive.

Safe Saving: Customizable download directory with a built-in file browser.

🚀 Installation
1. Prerequisites
Ensure you have Python 3.x installed on your system. You also need FFmpeg installed and added to your system's PATH to allow yt-dlp to merge high-quality video and audio streams.

2. Install Dependencies
This application requires the yt-dlp library. Install it using pip:

Bash
pip install yt-dlp
3. Clone and Run
Bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
cd YOUR_REPO_NAME
python "Youtube Video Downloader.py"
🛠️ How to Use
URL: Paste the YouTube video link into the "Video URL" field.

Quality: Select your desired resolution from the dropdown menu (Default: 1080p).

Path: Choose your save location by clicking the Browse button.

Download: Click the red Download button to start the process.

📋 Technical Specs
Language: Python 3

Library: yt-dlp for backend processing

GUI: Tkinter (Customized with ttk styles)

Formats: Merges output into standard .mp4 files

⚖️ License
This project is for educational purposes. Please ensure you comply with YouTube's Terms of Service and only download content for which you have the legal right.
