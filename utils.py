import os
import sys
import json
import platform
from playsound import playsound

# Define the symbol to use
supports_unicode_block = True
try:
    "█".encode(sys.stdout.encoding)
except UnicodeEncodeError:
    supports_unicode_block = False
block_char = "█" if supports_unicode_block else "#"

# CONSTANTS
FRAMES_EXTENSIONS = (".png", ".jpg", ".jpeg", ".bmp", ".gif")
TIMEBAR_SIZE = 20
with open('messages.json', 'r') as f:
    messages = json.load(f)
variables_file = "variables.json"

variables = {
    "width": 32,
    "height": 32,
    "duration": 0.2,
    "max_frequency": 500,
    "min_frequency": 200,
    "interval": 100,
}
defaults = {
    "width": 32,
    "height": 32,
    "duration": 0.2,
    "max_frequency": 500,
    "min_frequency": 200,
    "interval": 100,
}

def get_message(key, fallback="Function done. Message '{key}' not implemented. Check messages.json", **kwargs):
    message = messages.get(key, fallback.format(key=key))
    try:
        return message.format(**kwargs)
    except KeyError:
        return message

def load_variables():
    global variables
    if os.path.exists(variables_file):
        with open(variables_file, "r") as f:
            variables.update(json.load(f))
    else:
        variables.update(defaults)

def save_variables():
    with open(variables_file, "w") as f:
        json.dump(variables, f)

def clear_console():
    os.system("cls" if os.name == "nt" else "clear")

def hide_cursor():
    sys.stdout.write("\033[?25l")
    sys.stdout.flush()

def show_cursor():
    sys.stdout.write("\033[?25h")
    sys.stdout.flush()

def get_rgb_color(r, g, b):
    return f"\033[48;2;{r};{g};{b}m\033[38;2;{r};{g};{b}m{block_char}"

def clear_color():
    print("\033[0m ", end="")

def beep(frequency=300, duration=100):
    if platform.system() == "Windows":
        import winsound
        winsound.Beep(frequency, duration)
    elif platform.system() == "Darwin":
        os.system('printf "\a"')
    elif platform.system() == "Linux":
        if os.system("which beep > /dev/null 2>&1") == 0:
            os.system(f"beep -f {frequency} -l {duration}")
        else:
            os.system('echo -e "\a"')
    else:
        sys.stdout.write("\a")
        sys.stdout.flush()


def play_sound(path="./defaults/sound.mp3"):
    """
    Plays a sound using playsound library

    :param path: Path to the sound file
    """
    playsound(path)

def print_timebar(current, max, width=32):
    percentage = int((current + 1) / max * (width - 2))
    print(f"[{block_char*percentage}{'-' * ((width - 2) - percentage)}] Frame: {current + 1} / {max}")

def get_frames():
    frames = [f for f in os.listdir("./frames") if f.endswith(FRAMES_EXTENSIONS)]
    if not frames:
        frames = [".././defaults/image.png"]
    return frames