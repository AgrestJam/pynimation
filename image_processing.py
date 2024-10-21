import sys
import time
from PIL import Image
import threading
from utils import get_message, print_play_timebar, variables,beep, get_rgb_color, print_timebar, clear_console, hide_cursor, show_cursor, get_frames
from video_player import print_image


def print_image(image=Image.open("defaults/image.png")):
    image = image.convert("RGBA")
    width, height = image.size
    output = []

    for y in range(min(height, variables["height"])):
        line = []
        for x in range(min(width, variables["width"])):
            r, g, b, a = image.getpixel((x, y))
            if a == 0:
                line.append("\033[0m ")
            else:
                line.append(get_rgb_color(r, g, b))
        output.append("".join(line))

    sys.stdout.write("\033[H" + "\n".join(output) + "\n\033[0m")
    sys.stdout.flush()

    image.close()

def play_frames(interval=None):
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
            frequency = int(variables["min_frequency"] + frequency_step * i)
            # beep_thread = threading.Thread(target=beep, args=(frequency,))
            # beep_thread.start()
            time.sleep(float(interval) / 1000)
        show_cursor()
    except KeyboardInterrupt:
        print(get_message('animation_interrupt'))