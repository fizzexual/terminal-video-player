<div align="center">

# 🎬 Terminal Video Player 🍂

**Watch YouTube videos in your terminal with full RGB color at 60 FPS**

[![Python](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)](https://github.com/fizzexual/terminal-video-player)

[Features](#-features) • [Installation](#-installation) • [Usage](#-usage) • [Examples](#-examples)

<img src="https://via.placeholder.com/800x400/0a0a0a/00ff00?text=Terminal+Video+Player" alt="Demo">

*Experience YouTube like never before - right in your terminal*

</div>

---

## About

A small Python script (about 250 lines) for terminal fans who want to play a YouTube video as colored half-block characters. It downloads the video with yt-dlp, resizes frames with OpenCV, prints them as 24-bit ANSI color and plays the audio through ffplay. It is a fun experiment rather than a maintained player. Note: the commands below call `ascii_youtube.py`, but the script in this repository is `main.py`.

---

## ✨ Features

- 🎨 **True 24-bit RGB Color** - 16.7 million colors for accurate video reproduction
- 🚀 **60 FPS Playback** - Smooth frame interpolation for buttery motion
- 📺 **Full Screen Mode** - Automatically adapts to your terminal size
- 🔊 **Synchronized Audio** - Perfect audio/video sync using ffplay
- 🎯 **4x Resolution** - 2x2 pixel blocks per character for ultra detail
- ⚡ **Real-time Processing** - Efficient multi-threaded frame processing
- 🎬 **720p Support** - High quality video downloads
- 🔄 **Dynamic Resizing** - Adapts to terminal window changes

## 📦 Installation

### Prerequisites

- **Python 3.7+**
- **ffmpeg** (for audio playback)
- **Terminal with true color support** (Windows Terminal, iTerm2, Alacritty, Kitty, etc.)

### Quick Install

```bash
# Clone the repository
git clone https://github.com/fizzexual/terminal-video-player.git
cd terminal-video-player

# Install dependencies
pip install -r requirements.txt
```

### Install ffmpeg

**Windows:**
```bash
# Download from https://ffmpeg.org/download.html
# Add to system PATH
```

**macOS:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
# Debian/Ubuntu
sudo apt install ffmpeg

# Fedora
sudo dnf install ffmpeg

# Arch
sudo pacman -S ffmpeg
```

## 🚀 Usage

### Basic Usage

```bash
python ascii_youtube.py <youtube_url>
```

### Advanced Usage

```bash
python ascii_youtube.py <youtube_url> [width] [height] [fps]
```

### Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `youtube_url` | YouTube video URL | Required |
| `width` | Display width in characters | Terminal width |
| `height` | Display height in characters | Terminal height |
| `fps` | Target frames per second | 60 |

## 📝 Examples

### Watch a video (full screen, 60 FPS)
```bash
python ascii_youtube.py https://www.youtube.com/watch?v=dQw4w9WgXcQ
```

### Custom resolution
```bash
python ascii_youtube.py https://www.youtube.com/watch?v=dQw4w9WgXcQ 200 60
```

### High FPS mode (120 FPS)
```bash
python ascii_youtube.py https://www.youtube.com/watch?v=dQw4w9WgXcQ 200 60 120
```

### Lower FPS for slower machines
```bash
python ascii_youtube.py https://www.youtube.com/watch?v=dQw4w9WgXcQ 150 40 30
```

## ⌨️ Controls

- `Ctrl+C` - Stop playback and exit

## 🛠️ Technical Details

### Rendering Pipeline
1. **Download** - Fetches YouTube video up to 720p using yt-dlp
2. **Interpolation** - Blends frames for smooth 60+ FPS playback
3. **Resizing** - High-quality INTER_AREA interpolation
4. **Color Mapping** - RGB to ANSI true color (24-bit)
5. **Block Rendering** - 2x2 pixel blocks per character (4x resolution)
6. **Display** - Line-by-line absolute positioning for flicker-free rendering

### Performance
- Multi-threaded frame processing
- Frame queue buffering (30 frames)
- High-precision timing with `perf_counter()`
- Efficient 2x2 block rendering
- StringIO buffering for atomic writes

### Color System
- **True Color (24-bit)**: 16.7 million colors
- **Upper half-block (▀)**: Foreground color for top 2 pixels
- **Background**: Background color for bottom 2 pixels
- **Result**: 4 pixels per character position

## 📋 Requirements

### Terminal Support
- ✅ Windows Terminal
- ✅ iTerm2 (macOS)
- ✅ Alacritty
- ✅ Kitty
- ✅ Modern GNOME Terminal
- ✅ Konsole
- ✅ Hyper
- ❌ Old CMD.exe (use Windows Terminal instead)

### Hardware
- Decent CPU for real-time processing
- ~100MB RAM for video buffering
- GPU not required

## 🐛 Troubleshooting

### Video won't play
- Check your internet connection
- Verify the YouTube URL is valid
- Try a different video

### No audio
- Ensure ffmpeg/ffplay is installed: `ffplay -version`
- Check if ffplay is in your system PATH
- Audio will be skipped if ffplay is not found

### Flickering or artifacts
- Ensure your terminal supports true color
- Try reducing FPS: `python ascii_youtube.py <url> 200 60 30`
- Reduce resolution for better performance
- Update your terminal to the latest version

### Terminal too small
- Maximize your terminal window
- Or specify custom dimensions: `python ascii_youtube.py <url> 100 30`

## 🤝 Contributing

Contributions are welcome! Feel free to:
- 🐛 Report bugs
- 💡 Suggest features
- 🔧 Submit pull requests
- ⭐ Star the project

## 📄 License

MIT License - feel free to use this project however you'd like!

## 🙏 Acknowledgments

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) - YouTube video downloader
- [OpenCV](https://opencv.org/) - Computer vision library
- [ffmpeg](https://ffmpeg.org/) - Audio/video processing

## 📊 Project Stats

![GitHub stars](https://img.shields.io/github/stars/fizzexual/terminal-video-player?style=social)
![GitHub forks](https://img.shields.io/github/forks/fizzexual/terminal-video-player?style=social)
![GitHub issues](https://img.shields.io/github/issues/fizzexual/terminal-video-player)
![GitHub pull requests](https://img.shields.io/github/issues-pr/fizzexual/terminal-video-player)

---

<div align="center">

**Made with ❤️ for terminal enthusiasts**

[⬆ Back to Top](#-terminal-video-player)

</div>
