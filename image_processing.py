import threading
import time
from PIL import Image
import numpy as np
from utils import get_message, print_play_timebar, variables,beep, clear_console, hide_cursor, show_cursor, get_frames
from video_player import display_frame, load_frame



def print_image(image=Image.open("defaults/image.png")):
    """
    Rysuje klatkę do konsoli.

    Funkcja przyjmuje jeden argument, który jest obrazem. W przypadku braku argumentu pobiera obraz domyślny

    :param image: Obraz do narysowania
    """
    image = image.convert("RGB").resize((variables['width'], variables['height']))
    img_array = np.array(image)
    display_frame(load_frame(img_array))
    print("")
    image.close()

def play_frames(interval=None):
    """
    Tworzy animację w konsoli

    Funkcja przyjmuje jeden argument, który określa interwał pomiędzy klatkami. Domyślnie None.

    :param interval: Interwał pomiędzy klatkami.
    :raises KeyboardInterrupt: Zatrzymuje odtwarzanie animacji.
    """
    is_beep = bool(variables['is_beep'])
    try:
        frames = get_frames()
        frequency_step = (variables["max_frequency"] - variables["min_frequency"]) / len(frames)
        clear_console()
        hide_cursor()
        duration = variables['duration']
        if interval is None:
            interval = variables["interval"]
        for i, f in enumerate(frames):
            print_image(Image.open(f"./frames/{f}"))
            print_play_timebar(i, len(frames))
            if is_beep:
                frequency = int(variables["min_frequency"] + frequency_step * i)
                beep_thread = threading.Thread(target=beep, args=(frequency, duration))
                beep_thread.start()
            time.sleep(float(interval) / 1000)
        show_cursor()
    except KeyboardInterrupt:
        print(get_message('animation_interrupt'))