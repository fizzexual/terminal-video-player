import cv2
import numpy as np
import os
import sys
from yt_dlp import YoutubeDL
import subprocess
import time
import threading
from queue import Queue
import shutil

class ASCIIYouTubePlayer:
    def __init__(self, url, width=None, height=None, target_fps=60):
        self.url = url
        self.fixed_width = width
        self.fixed_height = height
        self.target_fps = target_fps
        self.video_path = None
        self.audio_process = None
        self.frame_queue = Queue(maxsize=30)
        self.playing = False
        
    def get_terminal_size(self):
        """Get current terminal size"""
        term_size = shutil.get_terminal_size()
        width = self.fixed_width if self.fixed_width else term_size.columns
        height = self.fixed_height if self.fixed_height else (term_size.lines - 1)
        return width, height
        
    def download_video(self):
        """Download YouTube video"""
        print("Downloading video...")
        ydl_opts = {
            'format': 'best[height<=720]',
            'outtmpl': 'temp_video.%(ext)s',
            'quiet': True,
        }
        
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(self.url, download=True)
            self.video_path = ydl.prepare_filename(info)
        
        print(f"Downloaded: {self.video_path}")
        return self.video_path
    
    def frame_to_pixels(self, frame, width, height):
        """Convert frame to colored blocks - 4 pixels per character (2x2) - returns list of lines"""
        # Double resolution - 2x width and 2x height
        target_width = width * 2
        target_height = height * 2
        
        # Resize to double dimensions
        resized = cv2.resize(frame, (target_width, target_height), interpolation=cv2.INTER_AREA)
        
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        
        # Build frame as list of lines (not joined)
        lines = []
        
        for y in range(0, target_height, 2):
            row_buffer = []
            for x in range(0, target_width, 2):
                # Get 2x2 block of pixels
                top_left = rgb_frame[y, x]
                top_right = rgb_frame[y, min(x + 1, target_width - 1)]
                bottom_left = rgb_frame[min(y + 1, target_height - 1), x]
                bottom_right = rgb_frame[min(y + 1, target_height - 1), min(x + 1, target_width - 1)]
                
                # Average top two pixels for foreground
                r1 = (int(top_left[0]) + int(top_right[0])) // 2
                g1 = (int(top_left[1]) + int(top_right[1])) // 2
                b1 = (int(top_left[2]) + int(top_right[2])) // 2
                
                # Average bottom two pixels for background
                r2 = (int(bottom_left[0]) + int(bottom_right[0])) // 2
                g2 = (int(bottom_left[1]) + int(bottom_right[1])) // 2
                b2 = (int(bottom_left[2]) + int(bottom_right[2])) // 2
                
                # Use upper half block with dual colors
                row_buffer.append(f"\033[38;2;{r1};{g1};{b1}m\033[48;2;{r2};{g2};{b2}m▀")
            
            # End line with reset
            row_buffer.append("\033[0m")
            lines.append("".join(row_buffer))
        
        # Return as list, not joined string
        return lines
    
    def play_audio(self):
        """Play audio using ffplay"""
        try:
            self.audio_process = subprocess.Popen(
                ['ffplay', '-nodisp', '-autoexit', '-loglevel', 'quiet', self.video_path],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
        except FileNotFoundError:
            pass
    
    def process_frames(self, cap):
        """Process frames with interpolation"""
        source_fps = cap.get(cv2.CAP_PROP_FPS)
        frame_multiplier = self.target_fps / source_fps
        
        if frame_multiplier <= 1.0:
            while self.playing:
                ret, frame = cap.read()
                if not ret:
                    break
                
                width, height = self.get_terminal_size()
                pixel_frame = self.frame_to_pixels(frame, width, height)
                self.frame_queue.put(pixel_frame)
        else:
            prev_frame = None
            
            while self.playing:
                ret, curr_frame = cap.read()
                if not ret:
                    break
                
                if prev_frame is not None:
                    num_interpolated = int(round(frame_multiplier))
                    
                    for i in range(num_interpolated):
                        alpha = (i + 1) / num_interpolated
                        smooth_alpha = alpha * alpha * (3 - 2 * alpha)
                        
                        if i == num_interpolated - 1:
                            blend_frame = curr_frame
                        else:
                            blend_frame = cv2.addWeighted(prev_frame, 1 - smooth_alpha, curr_frame, smooth_alpha, 0)
                        
                        width, height = self.get_terminal_size()
                        pixel_frame = self.frame_to_pixels(blend_frame, width, height)
                        self.frame_queue.put(pixel_frame)
                else:
                    width, height = self.get_terminal_size()
                    pixel_frame = self.frame_to_pixels(curr_frame, width, height)
                    self.frame_queue.put(pixel_frame)
                
                prev_frame = curr_frame.copy()
        
        self.frame_queue.put(None)
    
    def play(self):
        """Play video with line-by-line rendering - NO FLICKER"""
        if not self.video_path:
            self.download_video()
        
        cap = cv2.VideoCapture(self.video_path)
        source_fps = cap.get(cv2.CAP_PROP_FPS)
        frame_delay = 1.0 / self.target_fps
        
        width, height = self.get_terminal_size()
        
        print(f"\nPlaying at {self.target_fps} FPS (source: {source_fps} FPS) ({width}x{height}).")
        print("Press Ctrl+C to stop.\n")
        time.sleep(1)
        
        self.playing = True
        
        # Start audio
        audio_thread = threading.Thread(target=self.play_audio, daemon=True)
        audio_thread.start()
        
        # Start frame processing
        process_thread = threading.Thread(target=self.process_frames, args=(cap,), daemon=True)
        process_thread.start()
        
        try:
            import time as time_module
            
            # Windows ANSI support
            if os.name == 'nt':
                os.system('')
            
            # Setup terminal - use StringIO for buffering
            from io import StringIO
            
            # Setup terminal
            sys.stdout.write('\033[?1049h')  # Alt screen
            sys.stdout.write('\033[?25l')    # Hide cursor
            sys.stdout.write('\033[2J')      # Clear
            sys.stdout.flush()
            
            start_time = time_module.perf_counter()
            frame_count = 0
            
            while True:
                frame_lines = self.frame_queue.get()
                if frame_lines is None:
                    break
                
                # Build entire frame with absolute positioning for each line
                output = StringIO()
                for line_num, line_content in enumerate(frame_lines):
                    # Position cursor at specific line and column
                    output.write(f'\033[{line_num + 1};1H{line_content}')
                
                # Write entire buffer at once
                sys.stdout.write(output.getvalue())
                sys.stdout.flush()
                
                # Timing
                frame_count += 1
                target_time = start_time + (frame_count * frame_delay)
                sleep_time = target_time - time_module.perf_counter()
                
                if sleep_time > 0:
                    time_module.sleep(sleep_time)
        
        except KeyboardInterrupt:
            pass
        
        finally:
            sys.stdout.write('\033[?25h')    # Show cursor
            sys.stdout.write('\033[?1049l')  # Exit alt screen
            sys.stdout.flush()
            print("\nStopped.")
            self.playing = False
            cap.release()
            if self.audio_process:
                self.audio_process.terminate()
    
    def cleanup(self):
        """Clean up downloaded files"""
        if self.video_path and os.path.exists(self.video_path):
            os.remove(self.video_path)
            print(f"Cleaned up: {self.video_path}")

def main():
    if len(sys.argv) < 2:
        print("Usage: python ascii_youtube.py <youtube_url> [width] [height] [fps]")
        print("\nExamples:")
        print("  python ascii_youtube.py https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        print("  python ascii_youtube.py https://www.youtube.com/watch?v=dQw4w9WgXcQ 200 60 60")
        print("\nDefaults: full screen, 60 FPS")
        sys.exit(1)
    
    url = sys.argv[1]
    width = int(sys.argv[2]) if len(sys.argv) > 2 else None
    height = int(sys.argv[3]) if len(sys.argv) > 3 else None
    fps = int(sys.argv[4]) if len(sys.argv) > 4 else 60
    
    player = ASCIIYouTubePlayer(url, width, height, fps)
    
    try:
        player.play()
    finally:
        player.cleanup()

if __name__ == "__main__":
    main()
