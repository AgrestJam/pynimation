import os
import time
import threading
from queue import Queue
import numpy as np
from moviepy import VideoFileClip
import pygame
import sys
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
    """
    Robi setup dla odtwarzacza video
    """
    pygame.mixer.init()
def load_frame(frame ):
    """
    Zwraca sformatowany tekst do narysowania klatki.

    Używana jest tu tablica wektorowa numpy i dodawanie charów

    :param frame: Klatka filmu
    """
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
def display_frame(frame):
    """
    Wypisuje klatkę 

    Klatka jest wpisywana do buffera, po czym jest od razu wypisywana z pamięci (flush)
    
    :param frame: Klatka 
    """
    buffer = [''] * 2
    buffer[0] = frame
    sys.stdout.buffer.write(f"\033[H{buffer[0]}\033[0m".encode())
    sys.stdout.buffer.flush()
def process_frames(video, frame_queue, total_frames):
    """
    Przetwarza klatki.

    Przelicza przez klatki, formatuje je load_frame() i wstawia do kolejki klatek.

    :param video: video do przetworzenia
    :param frame_queue: Kolejka klatek
    :param total_frames: Łączna ilość klatek
    """
    for i, frame in enumerate(video.iter_frames(dtype="uint8")):
        out_frame = load_frame(frame)
        frame_queue.put((i, out_frame))
        if i == total_frames - 1:
            frame_queue.put(None)


def select_video(video_files):
    """
    Tworzy listę do wyboru filmu.

    Po wybraniu filmu odtwarza go.

    :param video_files: Tablica z nazwami plików
    """
    print(get_message("available_videos", color='cyan'))
    for i, file in enumerate(video_files, 1):
        print(f"{i}. {file}")
    while True:
        choice = input(get_message("enter_choice", color='cyan')).strip()
        if choice.isdigit() and 1 <= int(choice) <= len(video_files):
            return video_files[int(choice) - 1]
        else:
            print(get_message("invalid_choice"))

def play_sound(audio_file, start_event, stop_event):
    """
    Odgrywa dźwięk

    Używając pygame i wątków odgrywa muzykę na osobnym wątku

    :param audio_file: Plik dźwiękowy
    :param start_event: Wydarzenie rozpoczęcia odgrywania
    :param stop_event: Wydarzenie zakończenia odgrywania
    """
    pygame.mixer.init()
    pygame.mixer.music.load(audio_file)
    start_event.wait()  
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy() and not stop_event.is_set():
        pygame.time.Clock().tick(10)
    pygame.mixer.music.stop()
    pygame.mixer.quit()


def extract_audio(video, audio_file, audio_ready):
    """
    Extracts audio from a video file and saves it as WAV.
    
    Args:
        video: VideoFileClip object containing the video
        audio_file: Path where the temporary audio file should be saved
        audio_ready: threading.Event to signal when audio extraction is complete
    """
    try:
        if video.audio is not None:
            video.audio.write_audiofile(audio_file, codec="pcm_s16le", logger=None)
    except Exception as e:
        print(f"Audio extraction error: {e}")
    finally:
        audio_ready.set()

def play_video(mp4_file):
    """
    Funkcja do odgrywania filmu

    Proces funkcji:
    1. Wyczyszczenie konsoli i formatowania
    2. Załadowanie filmu, ustawienie filmu do rozmiarów podanych przez użytkownika
    3. Zainicjonalizowanie kolejki klatek i rozpoczęcie procesów ładowania filmu
    4. Czekanie na wypełnienie bufferu
    5. Rozpoczęcie odgrywania dźwięku, obliczenie wartości do obliczeń filmu
    6. Odtwarzanie klatek:
    - Jeśli obecna klatka jest do tyłu względem oczekiwanej jest pomijana. 
    - Zachowuje to płynność filmu.
    7. Stopowanie filmu
    8. Próba usunięcie tymczasowego pliku dźwiękowego 

    :param mp4_file: plik video do odgrania
    :raise KeyboardInterrupt: Zatrzymanie odtwarzacza klawiaturą
    """
    #1. Wyczyszczenie konsoli i formatowania
    clear_console()
    print("\033[?25l", end="")  

    #2. Załadowanie filmu, ustawienie filmu do rozmiarów podanych przez użytkownika
    video_title = os.path.splitext(os.path.basename(mp4_file))[0]
    print(get_message("loading_video", title=video_title, color='cyan'))
    video = VideoFileClip(mp4_file)
    max_fps = variables['max_fps']
    video = video.with_fps(min(max_fps, video.fps))
    video = video.resized(new_size=(variables["width"], variables["height"]))
    total_frames = int(video.duration * video.fps)

    #3. Zainicjonalizowanie kolejki klatek i rozpoczęcie procesów ładowania filmu
    os.makedirs("./tmp", exist_ok=True)
    frame_queue = Queue()
    audio_ready = threading.Event()
    audio_file = f"./tmp/temp_audio_{int(time.time())}.wav"
    
    processing_thread = threading.Thread(
        target=process_frames, args=(video, frame_queue, total_frames), daemon=True
    )
    audio_thread = threading.Thread(
        target=extract_audio, 
        args=(video, audio_file, audio_ready), 
        daemon=True
    )
    processing_thread.start()
    audio_thread.start()

    #4. Czekanie na wypełnienie bufferu
    while (
        frame_queue.qsize() < int(total_frames / 100 * variables['buffer']) 
        and processing_thread.is_alive()
    ):
        percent_loaded = (frame_queue.qsize() / (total_frames / 10000 * variables['buffer']) )
        percent_loaded = round(percent_loaded, 2)
        sys.stdout.write(
            f"\r\033[H\n{get_message('loading_buffer', percent = percent_loaded)}"
        )
        sys.stdout.flush()
        time.sleep(0.1)
    print(get_message("starting_playback", color='cyan'))
    

    #5. Rozpoczęcie odgrywania dźwięku, obliczenie wartości do obliczeń filmu
    audio_ready.wait()
    start_event = threading.Event()
    stop_event = threading.Event()
    has_audio = os.path.exists(audio_file)
    audio_playback_thread = None
    if has_audio:
        audio_playback_thread = threading.Thread(
            target=play_sound, args=(audio_file, start_event, stop_event)
        )
        audio_playback_thread.start()
    frame_duration = video.duration / total_frames
    start_event.set()
    start_time = None
    clear_console()
    #6. Odtwarzanie klatek:
    #- Jeśli obecna klatka jest do tyłu względem oczekiwanej jest pomijana. 
    #- Zachowuje to płynność filmu.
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
            display_frame(frame)
            elapsed_time = time.perf_counter() - start_time
            print_timebar(current_time, video.duration)
            print_controls()
            sleep_time = (i + 1) * frame_duration - elapsed_time
            if sleep_time > 0:
                time.sleep(sleep_time)
    #7. Stopowanie filmu
    except KeyboardInterrupt:
        print(get_message("playback_interrupted", color='cyan'))
    finally:
        stop_event.set()
        if audio_playback_thread is not None:
            audio_playback_thread.join()
        clear_console()
        print("\033[?25h", end="")
        try:
            #8. Próba usunięcie tymczasowego pliku dźwiękowego 
            time.sleep(1)
            os.remove(audio_file)
        except:
            pass
