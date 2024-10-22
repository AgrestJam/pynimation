import os
import time
import threading
from queue import Queue
import numpy as np
from moviepy.editor import *
import pygame
import sys
from PIL import Image
from utils import (
    IMAGE_WIDTH, IMAGE_HEIGHT, TIMEBAR_LENGTH, clear_console, get_rgb_color,
    print_timebar, print_controls, get_message, variables
)

seek_time = 0
audio_pos = 0
processed_frames = 0

def setup_video_player():
    pygame.mixer.init()

def resize_frame(frame, new_size):
    h, w = frame.shape[:2]
    new_h, new_w = new_size
    y_indices = np.linspace(0, h-1, new_h).astype(int)
    x_indices = np.linspace(0, w-1, new_w).astype(int)
    resized = frame[y_indices][:, x_indices]
    return resized

ansi_cache = {}
def get_ansi_color(r, g, b):
    key = (r, g, b)
    if key not in ansi_cache:
        ansi_cache[key] = f'\033[38;2;{r};{g};{b}m█'
    return ansi_cache[key]

def load_frame(frame):
    img = Image.fromarray(frame)
    pixels = np.array(img)
    ascii_frame = []
    size = os.get_terminal_size()
    max_width = size.columns - 2
    max_height = size.lines - 6
    for y in range(min(variables['height'], max_height)):
        row = []
        for x in range(min(variables['width'], max_width)):
            r, g, b = pixels[y, x]
            row.append(get_rgb_color(r,g,b))
        
        ascii_frame.append(''.join(row))

    return '\n'.join(ascii_frame)

def display_frame(ascii_frame):
    sys.stdout.write("\033[H" + ascii_frame + "\033[0m")
    sys.stdout.flush()

def play_sound(audio_file, start_event, seek_event):
    global seek_time, audio_pos
    pygame.mixer.music.load(audio_file)
    start_event.wait()
    pygame.mixer.music.play(start=audio_pos)
    while pygame.mixer.music.get_busy():
        if seek_event.is_set():
            pygame.mixer.music.set_pos(audio_pos)
            seek_event.clear()
        pygame.time.Clock().tick(10)
    pygame.mixer.music.stop()

def process_frames(video, frame_queue, total_frames):
    global processed_frames
    for i, frame in enumerate(video.iter_frames(dtype="uint8")):
        ascii_frame = load_frame(frame)
        frame_queue.put((i, ascii_frame))
        if i == total_frames - 1:
            frame_queue.put(None)

def select_video(video_files):
    print(get_message('available_videos'))
    for i, file in enumerate(video_files, 1):
        print(f"{i}. {file}")
    while True:
        choice = input(get_message('enter_choice')).strip()
        if choice.isdigit() and 1 <= int(choice) <= len(video_files):
            return video_files[int(choice) - 1]
        else:
            print(get_message('invalid_choice'))

def print_image(image):
    if isinstance(image, str):
        image = Image.open(image)
    image = image.convert("RGBA")
    width, height = image.size
    output = []

    for y in range(min(height, IMAGE_HEIGHT)):
        line = []
        for x in range(min(width, IMAGE_WIDTH)):
            r, g, b, a = image.getpixel((x, y))
            if a == 0:
                line.append("\033[0m ")
            else:
                line.append(get_rgb_color(r, g, b))
        output.append("".join(line))

    sys.stdout.write("\033[H" + "\n".join(output) + "\n\033[0m")
    sys.stdout.flush()

def play_sound(audio_file, start_event, stop_event):
    pygame.mixer.init()
    pygame.mixer.music.load(audio_file)
    start_event.wait()  # Wait for the start signal
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy() and not stop_event.is_set():
        pygame.time.Clock().tick(10)
    pygame.mixer.music.stop()
    pygame.mixer.quit()

def play_video(mp4_file):
    
    global processed_frames
    clear_console()
    print('\033[?25l', end='')  # Hide cursor
   
    video_title = os.path.splitext(os.path.basename(mp4_file))[0]
    print(get_message('loading_video', title=video_title))
   
    video = VideoFileClip(mp4_file)
    video = video.set_fps(8)
    video = video.resize(newsize=(variables["width"],variables['height']))
    total_frames = int(video.duration * video.fps)
    frame_queue = Queue(maxsize=1000)
    processing_thread = threading.Thread(target=process_frames, args=(video, frame_queue, total_frames), daemon=True)
    processing_thread.start()
    audio_file = f"./tmp/temp_audio_{int(time.time())}.wav"
    video.audio.write_audiofile(audio_file, codec='pcm_s16le', logger=None)
    while frame_queue.qsize() < 500 and processing_thread.is_alive():
        time.sleep(0.1)
    print(get_message('starting_playback'))
    print_controls()
    start_event = threading.Event()
    stop_event = threading.Event()
    audio_thread = threading.Thread(target=play_sound, args=(audio_file, start_event, stop_event))
    audio_thread.start()
    frame_duration = video.duration / total_frames
    frame_count = 0
    total_fps_sum = 0
    start_event.set()
    start_time = None  # We'll set this when the first frame is displayed
    try:
        while True:
            frame_data = frame_queue.get()
            
            try:
                i, frame = frame_data
            except:
                break
            
            if start_time is None:
                start_time = time.perf_counter()  # Start timing when the first frame is displayed
            current_time = time.perf_counter() - start_time
            target_frame = int(current_time / frame_duration)
            if i < target_frame:
               continue
            display_frame(frame)
            frame_count += 1
            elapsed_time = time.perf_counter() - start_time
            fps = frame_count / elapsed_time if elapsed_time > 0 else 0
            total_fps_sum += fps
            avg_fps = total_fps_sum / frame_count
            print_timebar(current_time, video.duration, fps, avg_fps)
            sys.stdout.write(f'{frame_queue.qsize()}\n')
            #print_controls()
            sleep_time = (i + 1) * frame_duration - elapsed_time
            if sleep_time > 0:
                time.sleep(sleep_time)
    except KeyboardInterrupt:
        print(get_message('playback_interrupted'))
    finally:
        stop_event.set()  # Signal the audio thread to stop
        audio_thread.join()
        print('\033[?25h', end='')  # Show cursor
        try:
            time.sleep(1)
            os.remove(audio_file)
        except:
            pass

        