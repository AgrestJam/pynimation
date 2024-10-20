import os
import sys
import platform
from PIL import Image
from playsound import playsound
import threading
import time
import json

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
commands = {
    "size": (1, 2, lambda args: handle_size(args)),
    "height": (1, lambda args: handle_height(args)),
    "width": (1, lambda args: handle_width(args)),
    "duration": (1, lambda args: handle_duration(args)),
    "frequency": (2, lambda args: handle_frequency(args)),
    "exit": (0, lambda args: handle_exit()),
    "play": (0,1, lambda args: handle_play(args)),
    "help": (0, lambda args: handle_help()),
    "default": (0,1,2,3,4,5,6, lambda args: handle_default(args)),
    "count": (0, lambda args: handle_count()),
    "show": (1, lambda args: handle_show(args)),
    "interval": (1, lambda args: handle_interval(args)),
}

def get_message(key, fallback="Function done. Message '{key}' not implemented. Check messages.json", **kwargs):
    message = messages.get(key, fallback.format(key=key))
    try:
        return message.format(**kwargs)
    except KeyError:
        return message


def load_variables():
    """Load variables from a JSON file."""
    global variables
    if os.path.exists(variables_file):
        with open(variables_file, "r") as f:
            variables = json.load(f)
            return
    variables = defaults.copy()


def save_variables():
    """Save the current variables to a JSON file."""
    with open(variables_file, "w") as f:

        json.dump(variables, f)


def handle_size(args):
    try:
        if len(args) == 1:
            width = height = int(args[0])
            variables["width"] = width
            variables["height"] = height
            print(get_message('size', width = width, height = height))
        elif len(args) == 2:
            width = int(args[0])
            height = int(args[1])
            variables["width"] = width
            variables["height"] = height
            print(get_message('size', width = width, height = height))
    except ValueError:
        print(get_message('error_value_size'))


def handle_height(args):
    try:
        height = int(args[0])
        variables["height"] = height
        print(get_message('height', height = height))
    except ValueError:
        print(get_message('error_value_height'))


def handle_width(args):
    try:
        width = int(args[0])
        variables["width"] = width
        print(get_message('width', width = width))
    except ValueError:
        print(get_message('error_value_width'))


def handle_duration(args):
    try:
        duration = float(args[0])
        variables["duration"] = duration
        print(get_message('duration',  duration=duration ))
    except ValueError:
        print(get_message('error_value_duration'))


def handle_frequency(args):
    try:
        min_f = int(args[0])
        max_f = int(args[1])

        variables["min_frequency"] = min_f
        variables["max_frequency"] = max_f
        print(
            get_message('frequency',  min_frequency=min_f, max_frequency=max_f )
        )
    except ValueError:
        print(get_message('error_value_frequency'))


def handle_exit():
    print(get_message('exit'))
    exit(0)  # Exit the program


def handle_help():
    print(get_message('help'))
    for cmd in commands.keys():
        print(get_message('help_key', cmd = cmd))


def handle_default(args):
    global variables
    if len(args) == 0:
        variables = defaults.copy()
        print(get_message('default_all'))
    elif len(args) >= 1:
        for key in args:
            if key in defaults:  # Check if the key exists in defaults
                variables[key] = defaults[key]
                print(get_message('default_item', item = key, value = variables[key]))
            else:
                print(get_message('default_not_found',  item=key ))




def handle_count():
    frames = [f for f in os.listdir("./frames") if f.endswith(tuple(FRAMES_EXTENSIONS))]
    #print(f"There are: {len(frames)} frames")
    print(get_message('count',  count=len(frames) ))


def handle_show(args):
    """
    Displays a specific frame based on the provided index in args.

    :param args: List containing the frame index as a string.
    """
    try:
        frame_index = int(args[0])  # Convert the argument to an integer
        frames = get_frames()  # Get the list of frames

        # Check if the index is within the valid range
        if 0 <= frame_index < len(frames):
            clear_console()
            print_image(
                Image.open(f"./frames/{frames[frame_index]}")
            )  # Display the specified frame
        else:
            print(get_message('error_show', number = frame_index))
    except (ValueError, IndexError):
        print(get_message('error_value_show'))


def handle_interval(args):
    try:
        interval = int(args[0])
        variables["interval"] = interval
        print(get_message('interval',  interval=interval ))
        print(f"Interval set to: {interval} or {float(interval)/ 1000}ms")
    except ValueError:
        print(get_message('error_value_interval'))

def handle_play(args):
    try:      
        if len(args) == 0:
            play_frames()
        if len(args) == 1:
            for _ in range(int(args[0])):
                play_frames()
    except:
        print(get_message('errorUnimplemented'))

def handle_command(command):
    parts = command.split()
    if len(parts) == 0:
        print(get_message('command_none'))
        return

    cmd = parts[0]
    args = parts[1:]

    if cmd in commands:
        expected_args, func = commands[cmd][:-1], commands[cmd][-1]

        if len(args) in expected_args:

            func(args)

        else:
            print(get_message('command_invalid',  cmd=cmd,expected_args=expected_args, got_args = len(args) ))
    else:
        print(get_message('command_unknown', cmd = cmd))
    save_variables()




def clear_console():
    """
    Clears console
    """
    os.system("cls" if os.name == "nt" else "clear")


def hide_cursor():
    """Hides the cursor in the console."""
    sys.stdout.write("\033[?25l")  # ANSI escape code to hide the cursor
    sys.stdout.flush()  # Ensure the command is sent immediately


def show_cursor():
    """Shows the cursor in the console."""
    sys.stdout.write("\033[?25h")  # ANSI escape code to show the cursor
    sys.stdout.flush()  # Ensure the command is sent immediately


def get_rgb_color(r, g, b):
    """
    Prints a r,g,b color full block.

    :param r,g,b: Color channels 0-256

    033[38;2;{r};{g};{b}m - Foreground color

    033[48;2;{r};{g};{b}m - Background color

    """
    return f"\033[48;2;{r};{g};{b}m\033[38;2;{r};{g};{b}m{block_char}"


def clear_color():
    """
    Clears console using ansi clear formatting escape code
    """
    print("\033[0m ", end="")


def play_sound(path="./defaults/sound.mp3"):
    """
    Plays a sound using playsound library

    :param path: Path to the sound file
    """
    playsound(path)


def beep(frequency=300, duration=200):
    """
    Generates a beep sound.

    :param frequency: Frequency of the beep in Hz (default: 1000 Hz)
    :param duration: Duration of the beep in milliseconds (default: 200 ms)
    """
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


def print_timebar(current, max, width=32):
    """
    Prints progress timebar

    :param current: Current item
    :param max: Max no. of items
    :param width: size of timebar in chars
    """
    percentage = int((current + 1) / max * (width - 2))
    print(
        f"[{block_char*percentage}{'-' * ((width - 2) - percentage)}] Frame: {current + 1} / {max}"
    )


def print_image(image=Image.open("defaults/image.png")):
  """
  Prints an image using ANSI escape codes and the fullblock unicode character █ (U+2588).
  Printed image is limited by MAX_WIDTH and MAX_HEIGHT.

  :param image: Image object to be printed
  """
  image = image.convert("RGBA")
  width, height = image.size
  output = []  # List to hold the strings for each line

  for y in range(min(height, variables["height"])):
    line = []  # List to hold the colors for each pixel in the line
    for x in range(min(width, variables["width"])):
        r, g, b, a = image.getpixel((x, y))
        if a == 0:
            line.append("\033[0m ")
        else:
            line.append(get_rgb_color(r, g, b))  # Add the colored block
    output.append("".join(line))  # Join the line and add it to the output list

  sys.stdout.write("\033[H" + "\n".join(output) + "\n\033[0m")
  sys.stdout.flush()
  # sys.stdout.write("\n".join(output))
  # print('\n'.join(output))  # Print all lines at once
  # clear_color()  # Clear color at the end

  image.close()


def get_frames():
    """
    Gets frames from ./frames folder. If no frames found uses the default image.
    """
    frames = [f for f in os.listdir("./frames") if f.endswith(FRAMES_EXTENSIONS)]
    if not frames:
        frames = [".././defaults/image.png"]
    return frames


def play_frames(interval=None):
    """
    Plays frames one by one from ./frames folder. The files must have .png extension

    :params interval: Time between frames
    """

    frames = get_frames()
    frequency_step = (variables["max_frequency"] - variables["min_frequency"]) / len(
        frames
    )
    clear_console()
    hide_cursor()
    if interval is None:
        interval = variables["interval"]
    for i, f in enumerate(frames):
        # clear_console()
        print_image(Image.open(f"./frames/{f}"))
        print_timebar(i, len(frames))
        frequency = int(variables["min_frequency"] + frequency_step * i)
        # beep(frequency, int(variables['duration'] * 1000))
        time.sleep(float(interval) / 1000)
    show_cursor()


def main():
    load_variables()
    # audio_thread = threading.Thread(target=play_sound)
    # audio_thread.start()

    # #play_frames()
    clear_console()
    # print_image(Image.open(f'./defaults/colors.png'))
    # clear_color()

    while True:
        print(get_message('variables', variables=variables ))
        user_input = input("Enter command: ").strip()
        handle_command(user_input)
        clear_color()


if __name__ == "__main__":
    main()
