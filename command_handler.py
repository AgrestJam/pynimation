import threading
from utils import play_sound, variables, defaults, get_message, save_variables, clear_console
from image_processing import print_image, play_frames
from PIL import Image

def handle_size(args):
    try:
        if len(args) == 1:
            width = height = int(args[0])
            variables["width"] = width
            variables["height"] = height
            print(get_message('size', width=width, height=height))
        elif len(args) == 2:
            width, height = map(int, args)
            variables["width"] = width
            variables["height"] = height
            print(get_message('size', width=width, height=height))
    except ValueError:
        print(get_message('error_value_size'))

def handle_height(args):
    try:
        height = int(args[0])
        variables["height"] = height
        print(get_message('height', height=height))
    except ValueError:
        print(get_message('error_value_height'))

def handle_width(args):
    try:
        width = int(args[0])
        variables["width"] = width
        print(get_message('width', width=width))
    except ValueError:
        print(get_message('error_value_width'))

def handle_duration(args):
    try:
        duration = float(args[0])
        variables["duration"] = duration
        print(get_message('duration', duration=duration))
    except ValueError:
        print(get_message('error_value_duration'))

def handle_frequency(args):
    try:
        min_f, max_f = map(int, args)
        variables["min_frequency"] = min_f
        variables["max_frequency"] = max_f
        print(get_message('frequency', min_frequency=min_f, max_frequency=max_f))
    except ValueError:
        print(get_message('error_value_frequency'))

def handle_exit():
    print(get_message('exit'))
    exit(0)

def handle_help():
    print(get_message('help'))
    for cmd in commands.keys():
        print(get_message('help_key', cmd=cmd))

def handle_default(args = []):
    if len(args) == 0:
        variables.update(defaults)
        print(get_message('default_all'))
    else:
        for key in args:
            if key in defaults:
                variables[key] = defaults[key]
                print(get_message('default_item', item=key, value=variables[key]))
            else:
                print(get_message('default_not_found', item=key))

def handle_count():
    from utils import get_frames
    frames = get_frames()
    print(get_message('count', count=len(frames)))

def handle_show(args):
    try:
        frame_index = int(args[0])
        from utils import get_frames
        frames = get_frames()
        if 0 <= frame_index < len(frames):
            clear_console()
            print_image(Image.open(f"./frames/{frames[frame_index]}"))
        else:
            print(get_message('error_show', number=frame_index))
    except (ValueError, IndexError):
        print(get_message('error_value_show'))

def handle_interval(args):
    try:
        interval = int(args[0])
        variables["interval"] = interval
        print(get_message('interval', interval=interval))
        print(f"Interval set to: {interval} or {float(interval)/1000}ms")
    except ValueError:
        print(get_message('error_value_interval'))

def handle_play(args = []):
    try:
        audio_thread = threading.Thread(target=play_sound, args = ('./defaults/globe.mp3',), daemon=True)
        audio_thread.start()
        if len(args) == 0:
            play_frames()
        elif len(args) == 1:
            for _ in range(int(args[0])):
                play_frames()
        return
    except:
        print(get_message('errorUnimplemented'))

commands = {
    "size": (1, 2, handle_size),
    "height": (1, handle_height),
    "width": (1, handle_width),
    "duration": (1, handle_duration),
    "frequency": (2, handle_frequency),
    "exit": (0, handle_exit),
    "play": (0, 1, handle_play),
    "help": (0, handle_help),
    "default": (0, 1, 2, 3, 4, 5, 6, handle_default),
    "count": (0, handle_count),
    "show": (1, handle_show),
    "interval": (1, handle_interval),
}

def handle_command(command):
    parts = command.split()
    if len(parts) == 0:
        print(get_message('command_none'))
        return

    cmd = parts[0]
    args = parts[1:]

    if cmd in commands:
        expected_args, func = commands[cmd][:-1], commands[cmd][-1]
        if isinstance(expected_args, tuple):
            if len(args) in expected_args:
                if 0 in expected_args and len(args) == 0:
                    func()  # Call the function without arguments if expected
                else:
                    func(args)

            else:
                print(get_message('command_invalid', cmd=cmd, expected_args=expected_args, got_args=len(args)))
        elif callable(expected_args):
            if expected_args(len(args)):
                func(args)
            else:
                print(get_message('command_invalid', cmd=cmd, expected_args="custom", got_args=len(args)))
    else:
        print(get_message('command_unknown', cmd=cmd))
    save_variables()