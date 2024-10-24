import threading
from utils import variables, DEFAULTS, get_message, save_variables, clear_console
from image_processing import print_image, play_frames
from PIL import Image
from video_player import play_video, select_video, play_sound
import os
import glob

col_info = 'yellow'
col_error = 'red'

def handle_size(args):
    try:
        if len(args) == 1:
            width = height = int(args[0])
            variables["width"] = width
            variables["height"] = height
            print(get_message('size', width=width, height=height, color=col_info))
        elif len(args) == 2:
            width, height = map(int, args)
            variables["width"] = width
            variables["height"] = height
            print(get_message('size', width=width, height=height, color=col_info))
    except ValueError:
        print(get_message('error_value_size', color=col_error))

def handle_height(args):
    try:
        height = int(args[0])
        variables["height"] = height
        print(get_message('height', height=height, color=col_info))
    except ValueError:
        print(get_message('error_value_height', color=col_error))

def handle_width(args):
    try:
        width = int(args[0])
        variables["width"] = width
        print(get_message('width', width=width, color=col_info))
    except ValueError:
        print(get_message('error_value_width', color=col_error))

def handle_duration(args):
    try:
        duration = float(args[0])
        variables["duration"] = duration
        print(get_message('duration', duration=duration, color=col_info))
    except ValueError:
        print(get_message('error_value_duration', color=col_error))

def handle_frequency(args):
    try:
        min_f, max_f = map(int, args)
        variables["min_frequency"] = min_f
        variables["max_frequency"] = max_f
        print(get_message('frequency', min_frequency=min_f, max_frequency=max_f, color=col_info))
    except ValueError:
        print(get_message('error_value_frequency', color=col_error))

def handle_exit():
    print(get_message('exit', color=col_info))
    files = glob.glob('./tmp/*')
    for f in files:
        os.remove(f)
    exit(0)



def handle_help(args = []):
    if len(args) == 0:
        print(get_message('help'))
        for cmd in commands.keys():
            print(get_message('help_key', cmd=cmd))
    else: 
        key = str(args[0])
        if key in commands:
            print(get_message(f'help_cmd_{key}'))
        elif key == "all":
            for key in commands:
               print(get_message(f'help_cmd_{key}'), end='\n\n') 
        else:
            print(get_message('help_not_found', cmd = key,color=col_error))


def handle_default(args = []):
    if len(args) == 0:
        variables.update(DEFAULTS)
        print(get_message('default_all', color=col_info))
    else:
        for key in args:
            if key in DEFAULTS:
                variables[key] = DEFAULTS[key]
                print(get_message('default_item', item=key, value=variables[key], color=col_info))
            else:
                print(get_message('default_not_found', item=key, color=col_error))

def handle_count():
    from utils import get_frames
    frames = get_frames()
    print(get_message('count', count=len(frames), color=col_info))

def handle_show(args):
    try:
        frame_index = int(args[0])
        from utils import get_frames
        frames = get_frames()
        if 0 <= frame_index < len(frames):
            clear_console()
            print_image(Image.open(f"./frames/{frames[frame_index]}"))
        else:
            print(get_message('error_show', number=frame_index, color=col_error))
    except (ValueError, IndexError):
        print(get_message('error_value_show', color=col_error))

def handle_interval(args):
    try:
        interval = int(args[0])
        variables["interval"] = interval
        print(get_message('interval', interval=interval, color=col_info))
        print(f"Interval set to: {interval} or {float(interval)/1000}ms")
    except ValueError:
        print(get_message('error_value_interval', color=col_error))

def handle_play(args = []):
    try:
        audio_file = './defaults/globe.mp3'
        start_event = threading.Event()
        stop_event = threading.Event()
        audio_thread = threading.Thread(target=play_sound, args=(audio_file, start_event, stop_event), daemon=True)
        audio_thread.start()
        start_event.set()
        if len(args) == 0:
            play_frames()
        elif len(args) == 1:
            if args[0].lower() == 'video':
                handle_play_video([])
            else:
                try:
                    repeat_count = int(args[0])
                    for _ in range(repeat_count):
                        play_frames()
                except ValueError:
                    print(get_message('invalid_play_argument', color=col_error))
        else:
            print(get_message('invalid_play_argument', color=col_error))
    except Exception as e:
        print(get_message('error_play', error=str(e), color=col_error))
    finally:
        stop_event.set()  # Signal the audio thread to stop
        audio_thread.join()

def handle_play_video(args = []):
    video_folder = os.path.join(os.getcwd(), 'video')
    mp4_files = [f for f in os.listdir(video_folder) if f.endswith('.mp4')]
    
    if not mp4_files:
        print(get_message('no_videos_found', color=col_error))
        return

    if len(args) == 0:
        selected_video = select_video(mp4_files)
    elif len(args) == 1:
        try:
            index = int(args[0]) - 1
            if 0 <= index < len(mp4_files):
                selected_video = mp4_files[index]
            else:
                print(get_message('invalid_video_index', color=col_error))
                return
        except ValueError:
            print(get_message('invalid_video_index', color=col_error))
            return
    else:
        print(get_message('invalid_play_video_args', color=col_error))
        return

    video_path = os.path.join(video_folder, selected_video)
    play_video(video_path)

def handle_list_videos():
    video_folder = os.path.join(os.getcwd(), 'video')
    mp4_files = [f for f in os.listdir(video_folder) if f.endswith('.mp4')]
    
    if not mp4_files:
        print(get_message('no_videos_found', color=col_error))
    else:
        print(get_message('available_videos', color=col_info))
        for i, file in enumerate(mp4_files, 1):
            print(f"{i}. {file}")

def handle_beep(args = []):
    try:
        if len(args) == 0:
            variables['is_beep'] = not(bool(variables['is_beep']))
        else:
            variables['is_beep'] = min(1,int(args[0]))
        print(get_message("beep", state = bool(variables['is_beep']), color=col_info))
    except ValueError:
        print(get_message('error_value_beep', color=col_error))

def handle_lang(args):
    lang = args[0]
    if lang in ['en','pl']:
        variables['lang'] = lang
        print(get_message('lang'))
    else: 
        print(get_message("lang_not_found"))

def handle_fps(args):
    try:
        max_fps = int(args[0])
        variables['max_fps'] = max_fps
        print(get_message('fps'))
    except ValueError:
        print(get_message("value_error_fps"))

def handle_buffer(args):
    try:
        buffer = max(min(100,int(args[0])), 0)
        variables['buffer'] = buffer
        print(get_message('buffer'))
    except ValueError:
        print(get_message("value_error_fps"))

commands = {
    "size": (1, 2, handle_size),
    "height": (1, handle_height),
    "width": (1, handle_width),
    "duration": (1, handle_duration),
    "frequency": (2, handle_frequency),
    "exit": (0, handle_exit),
    "play": (0, 1, handle_play),
    "help": (0,1, handle_help),
    "default": (0, 1, 2, 3, 4, 5, 6, handle_default),
    "count": (0, handle_count),
    "show": (1, handle_show),
    "interval": (1, handle_interval),
    "video": (0, 1, handle_play_video),
    "list": (0, handle_list_videos),
    "beep" : (0,1, handle_beep),
    "lang" : (1, handle_lang),
    "fps" : (1, handle_fps),
    "buffer" : (1, handle_buffer)
}

def handle_command(command):
    parts = command.split()
    if len(parts) == 0:
        print(get_message('command_none'), color=col_error)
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
                print(get_message('command_invalid', cmd=cmd, expected_args=expected_args, got_args=len(args), color=col_error))
        elif callable(expected_args):
            if expected_args(len(args)):
                func(args)
            else:
                print(get_message('command_invalid', cmd=cmd, expected_args="custom", got_args=len(args), color=col_error))
    else:
        print(get_message('command_unknown', cmd=cmd, color=col_error))
    save_variables()