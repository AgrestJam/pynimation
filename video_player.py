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
    clear_console,
    print_timebar,
    print_controls,
    get_message,
    variables,
)
seek_time = 0
audio_pos = 0
def setup_video_player():
    pygame.mixer.init()
def load_frame(frame):
    height, width = frame.shape[:2]
    pixels = frame.reshape(-1, 3)    
    color_codes = np.char.add(
        np.char.add(
            '\033[38;2;',
            np.char.add(
                np.char.add(
                    pixels[:,0].astype(str),
                    ';'
                ),
                np.char.add(
                    np.char.add(
                        pixels[:,1].astype(str),
                        ';'
                    ),
                    pixels[:,2].astype(str)
                )
            )
        ),
        'm█'
    )  
    rows = color_codes.reshape(height, width)
    return '\n'.join([''.join(row) for row in rows])
def display_frame(ascii_frame, buffer):
    buffer[0] = ascii_frame
    sys.stdout.buffer.write(f"\033[H{buffer[0]}\033[0m".encode())
    sys.stdout.buffer.flush()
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
    for i, frame in enumerate(video.iter_frames(dtype="uint8")):
        ascii_frame = load_frame(frame)
        frame_queue.put((i, ascii_frame))
        if i == total_frames - 1:
            frame_queue.put(None)
def select_video(video_files):
    print(get_message("available_videos", color='cyan'))
    for i, file in enumerate(video_files, 1):
        print(f"{i}. {file}")
    while True:
        choice = input(get_message("enter_choice", color='cyan')).strip()
        if choice.isdigit() and 1 <= int(choice) <= len(video_files):
            return video_files[int(choice) - 1]
        else:
            print(get_message("invalid_choice"))

def print_image(image):
    if isinstance(image, str):
        image = Image.open(image)
    image = image.convert("RGBA")
    width, height = image.size
    output = []
    for y in range(min(height, variables['height'])):
        line = []
        for x in range(min(width, variables['width'])):
            r, g, b, a = image.getpixel((x, y))
            if a == 0:
                line.append("\033[0m ")
            else:
                line.append(f"\033[38;2;{r};{g};{b}m█")
        output.append("".join(line))
    sys.stdout.write("\033[H" + "\n".join(output) + "\n\033[0m")
    sys.stdout.flush()
def play_sound(audio_file, start_event, stop_event):
    pygame.mixer.init()
    pygame.mixer.music.load(audio_file)
    start_event.wait()  
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy() and not stop_event.is_set():
        pygame.time.Clock().tick(10)
    pygame.mixer.music.stop()
    pygame.mixer.quit()
def play_video(mp4_file):
    clear_console()
    print("\033[?25l", end="")  
    display_buffer = [''] * 2
    video_title = os.path.splitext(os.path.basename(mp4_file))[0]
    print(get_message("loading_video", title=video_title, color='cyan'))
    video = VideoFileClip(mp4_file)
    video = video.resize(newsize=(variables["width"], variables["height"]))
    total_frames = int(video.duration * video.fps)
    print(f"{total_frames}")
    frame_queue = Queue()
    audio_ready = threading.Event()
    audio_file = f"./tmp/temp_audio_{int(time.time())}.wav"
    def extract_audio():
        try:
            video.audio.write_audiofile(audio_file, codec="pcm_s16le", logger=None)
            audio_ready.set()
        except Exception as e:
            print(f"Audio extraction error: {e}")
            audio_ready.set()
    processing_thread = threading.Thread(
        target=process_frames, args=(video, frame_queue, total_frames), daemon=True
    )
    audio_thread = threading.Thread(target=extract_audio, daemon=True)
    processing_thread.start()
    audio_thread.start()
    while (
        frame_queue.qsize() < total_frames
        and processing_thread.is_alive()
    ):
        sys.stdout.write(
            f"\r\033[H\nLoading video {int(frame_queue.qsize() / total_frames * 100)}%, buffer {frame_queue.qsize()}|{total_frames}"
        )
        sys.stdout.flush()
        time.sleep(0.1)
    print(get_message("starting_playback", color='cyan'))
    
    audio_ready.wait()
    start_event = threading.Event()
    stop_event = threading.Event()
    audio_playback_thread = threading.Thread(
        target=play_sound, args=(audio_file, start_event, stop_event)
    )
    audio_playback_thread.start()
    frame_duration = video.duration / total_frames
    frame_count = 0
    total_fps_sum = 0
    start_event.set()
    start_time = None
    try:
        while True:
            frame_data = frame_queue.get()
            try:
                i, frame = frame_data
            except:
                break
            if start_time is None:
                start_time = time.perf_counter()
            current_time = time.perf_counter() - start_time
            target_frame = int(current_time / frame_duration)
            if i < target_frame:
                continue
            display_frame(frame, display_buffer)
            frame_count += 1
            elapsed_time = time.perf_counter() - start_time
            fps = frame_count / elapsed_time if elapsed_time > 0 else 0
            total_fps_sum += fps
            print_timebar(current_time, video.duration, fps)
            print_controls()
            sleep_time = (i + 1) * frame_duration - elapsed_time
            if sleep_time > 0:
                time.sleep(sleep_time)
    except KeyboardInterrupt:
        print(get_message("playback_interrupted", color='cyan'))
    finally:
        stop_event.set()
        audio_playback_thread.join()
        clear_console()
        print("\033[?25h", end="")
        try:
            time.sleep(1)
            os.remove(audio_file)
        except:
            pass
