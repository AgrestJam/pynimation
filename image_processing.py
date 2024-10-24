import sys
import threading
import time
from PIL import Image
import numpy as np
from utils import get_message, print_play_timebar, variables,beep, get_rgb_color, clear_console, hide_cursor, show_cursor, get_frames
from video_player import load_frame



def print_image(image=Image.open("defaults/image.png")):
    image = image.convert("RGB").resize((variables['width'], variables['height']))
    img_array = np.array(image)
    
    output = load_frame(img_array)
    sys.stdout.write("\033[H" + output + "\n\033[0m")
    sys.stdout.flush()
    image.close()

def play_frames(interval=None):
    is_beep = bool(variables['is_beep'])
    try:
        frames = get_frames()
        frequency_step = (variables["max_frequency"] - variables["min_frequency"]) / len(frames)
        clear_console()
        hide_cursor()
        if interval is None:
            interval = variables["interval"]
        for i, f in enumerate(frames):
            print_image(Image.open(f"./frames/{f}"))
            print_play_timebar(i, len(frames))
            if is_beep:
                frequency = int(variables["min_frequency"] + frequency_step * i)
                beep_thread = threading.Thread(target=beep, args=(frequency,))
                beep_thread.start()
            time.sleep(float(interval) / 1000)
        show_cursor()
    except KeyboardInterrupt:
        print(get_message('animation_interrupt'))