import threading
from utils import display_dictionary, variables, DEFAULTS, get_message, save_variables, clear_console
from image_processing import print_image, play_frames
from PIL import Image
from video_player import play_video, select_video, play_sound
import os
import glob

col_info = 'yellow'
col_error = 'red'

def handle_size(args):
    """
    Obsługuje komendę 'size', która ustawia szerokość i wysokość klatki wideo.

    Funkcja przyjmuje jeden lub dwa argumenty:
    - Jeżeli podany jest jeden argument, ustawia szerokość i wysokość na tę samą wartość.
    - Jeżeli podane są dwa argumenty, pierwszy ustawia szerokość, a drugi wysokość.

    :param args: Lista argumentów:
        - args[0]: Szerokość (jeśli jest tylko jeden argument, także wysokość).
        - args[1]: (Opcjonalnie) Wysokość (gdy podane są dwa argumenty).
    :raises ValueError: Jeżeli argumenty nie są liczbami całkowitymi.
    """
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
    """
    Obsługuje komendę 'height', która ustawia wysokość klatek w konsoli.

    Funkcja przyjmuje jeden argument, który określa wysokość w linijkach.

    :param args: Lista argumentów, gdzie args[0] jest liczbą określającą wysokość klatki.
    :raises ValueError: Jeżeli argument nie jest liczbą całkowitą.
    """

    try:
        height = int(args[0])
        variables["height"] = height
        print(get_message('height', height=height, color=col_info))
    except ValueError:
        print(get_message('error_value_height', color=col_error))

def handle_width(args):
    """
    Obsługuje komendę 'width', która ustawia długość klatki.

    Funkcja przyjmuje jeden argument, który określa długość liczącą w kolumnach konsoli.

    :param args: Lista argumentów, gdzie args[0] jest liczbą określającą długość klatki.
    :raises ValueError: Jeżeli argument nie jest liczbą całkowitą.
    """

    try:
        width = int(args[0])
        variables["width"] = width
        print(get_message('width', width=width, color=col_info))
    except ValueError:
        print(get_message('error_value_width', color=col_error))

def handle_duration(args):
    """
    Obsługuje komendę 'duration', która ustawia długość beep'a podczas 'play'.

    Funkcja przyjmuje jeden argument, który określa długość beep'a. Liczona w ms.

    :param args: Lista argumentów, gdzie args[0] jest liczbą określającą długość beep'a.
    :raises ValueError: Jeżeli argument nie jest liczbą rzeczywistą.
    """
    try:
        duration = int(args[0])
        variables["duration"] = duration
        print(get_message('duration', duration=duration, color=col_info))
    except ValueError:
        print(get_message('error_value_duration', color=col_error))

def handle_frequency(args):
    """
    Obsługuje komendę 'frequency', która ustawia częstotliwość beep'a podczas 'play'.

    Funkcja przyjmuje dwa argumenty:
    - Minimalna częstotliość(Hz)
    - Maksymalna częstotliwość(Hz)

    :param args: Lista argumentów:
        args[0] minimalna częstotliwość,
        args[1] maksymalna częstotliwość,
    :raises ValueError: Jeżeli argument nie jest liczbą całkowitą.
    """
    try:
        min_f, max_f = map(int, args)
        variables["min_frequency"] = max(38,min(min_f, 25000))
        variables["max_frequency"] = max(38,min(max_f, 25000))
        print(get_message('frequency', min_frequency=min_f, max_frequency=max_f, color=col_info))
    except ValueError:
        print(get_message('error_value_frequency', color=col_error))

def handle_exit():
    """
    Obsługuje komendę 'exit', która wychodzi z aplikacji.

    Funkcja usuwa pliki z folderu './tmp', po czym wychodzi z aplikacji
    """
    print(get_message('exit', color=col_info))
    files = glob.glob('./tmp/*')
    for f in files:
        os.remove(f)
    exit(0)



def handle_help(args = []):
    """
    Obsługuje komendę 'help', która wypisuje pomoc dla użytkownika.

    Funkcja przyjmuje zero lub jeden argument:
    - Zero argumentów generuje listę wszystkich komend ,
    - Jeden argument generuję pomoc specyficzną dla komendy

    :param args: Lista argumentów, gdzie args[0] jest nazwą specyficznej komendy.
    """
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
    """
    Obsługuje komendę 'defaults', która przywraca zmienne do wartości domyślnych.

    Funkcja przyjmuje od 0 do 10 argumentów:
    - Zero argumentów ustawia wszystkie wartości do domyślnych
    - Jeden lub więcej ustawia konkretne wartości do domyślnych

    :param args: Lista nazw wartości.
    """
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
    """
    Obsługuje komendę 'count', która liczy dostepne klatki widziane przez program.
    """
    from utils import get_frames
    frames = get_frames()
    print(get_message('count', count=len(frames), color=col_info))

def handle_show(args):
    """
    Obsługuje komendę 'show', która pokazuje klatkę o podanym indexie.

    Funkcja przyjmuje jeden argument, który określa index klatki.

    :param args: Lista argumentów, gdzie args[0] jest indexem klatki.
    :raises ValueError: Jeżeli argument nie jest liczbą całkowitą.
    """
    try:
        frame_index = int(args[0]) - 1
        from utils import get_frames
        frames = get_frames()
        if 0 <= frame_index < len(frames):
            clear_console()
            print_image(Image.open(f"./frames/{frames[frame_index]}"))
        else:
            print(get_message('error_show', number=frame_index, color=col_error))
    except (ValueError):
        print(get_message('error_value_show', color=col_error))

def handle_interval(args):
    """
    Obsługuje komendę 'interval', która ustawia jak długo jest pokazywana klatka podczas 'play'.

    Funkcja przyjmuje jeden argument, który określa czas trwania klatki.

    :param args: Lista argumentów, gdzie args[0] jest czasem trwania klatki.
    :raises ValueError: Jeżeli argument nie jest liczbą całkowitą.
    """
    try:
        interval = int(args[0])
        variables["interval"] = interval
        print(get_message('interval', interval=interval, color=col_info))
    except ValueError:
        print(get_message('error_value_interval', color=col_error))

def handle_play(args = []):
    """
    Obsługuje komendę 'play', która odtwarza klatki z folderu './frames'.

    Funkcja przyjmuje zero lub jeden argument, który określa ile razy odegrać animację.
    - Zero argumentów odtwarza raz
    - Jeden arguemnt odtwarza x razy

    :param args: Lista argumentów, gdzie args[0] jest liczbą odegrań animacji
    :raises ValueError: Jeżeli argument nie jest liczbą całkowitą.
    :raises Exception: Błąd odtwarzania
    """
    try:
        audio_file = './defaults/sound.mp3'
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
    """
    Obsługuje komendę 'video', która uruchamia filmik w konsoli z folder './videos.

    Funkcja przyjmuje zero lub jeden argument, który określa numer filmiku.
    - Zero argumentów generuję listę dostępnych filmów do odegrania
    - Jeden argument odgrywa filmik z wybranym numerem

    :param args: Lista argumentów, gdzie args[0] jest numerem filmu.
    :raises ValueError: Jeżeli argument nie jest liczbą całkowitą.
    """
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
    """
    Obsługuje komendę 'list', która wypisuję liste dostępnych filmów.

    Funkcja przyjmuje zero argumentów.
    """
    video_folder = os.path.join(os.getcwd(), 'video')
    mp4_files = [f for f in os.listdir(video_folder) if f.endswith('.mp4')]
    
    if not mp4_files:
        print(get_message('no_videos_found', color=col_error))
    else:
        print(get_message('available_videos', color=col_info))
        for i, file in enumerate(mp4_files, 1):
            print(f"{i}. {file}")

def handle_beep(args = []):
    """
    Obsługuje komendę 'beep', która wyłącza i włącza 'beep' podczas odtwarzania animacji.

    Funkcja przyjmuje zero lub jeden argument:
    -zero argumentów przestawia stan 'beep'
    -jeden argument określa wartość 'beep'. Wartości wyższe od 0 włącza, 0 wyłącza.

    :param args: Lista argumentów, gdzie args[0] jest wartością 'beep'.
    :raises ValueError: Jeżeli argument nie jest liczbą całkowitą.
    """
    try:
        if len(args) == 0:
            variables['is_beep'] = not(bool(variables['is_beep']))
        else:
            variables['is_beep'] = min(1,int(args[0]))
        print(get_message("beep", state = bool(variables['is_beep']), color=col_info))
    except ValueError:
        print(get_message('error_value_beep', color=col_error))

def handle_lang(args):
    """
    Obsługuje komendę 'lang', która zmienia język.

    Funkcja przyjmuje jeden argument, który określa język w postaci kodu języka.

    :param args: Lista argumentów, gdzie args[0] jest językiem.
    """
    lang = args[0]
    if lang in ['en','pl']:
        variables['lang'] = lang
        print(get_message('lang'))
    else: 
        print(get_message("lang_not_found"))

def handle_fps(args):
    """
    Obsługuje komendę 'fps', która ustawia maksymalną ilość klatek na sekundę podczas odtwarzania filmów.

    Funkcja przyjmuje jeden argument, który określa ilośc klatek.

    :param args: Lista argumentów, gdzie args[0] jest liczbą klatek.
    :raises ValueError: Jeżeli argument nie jest liczbą całkowitą.
    """
    try:
        max_fps = int(args[0])
        variables['max_fps'] = max_fps
        print(get_message('fps', fps = max_fps))
    except ValueError:
        print(get_message("error_value_fps"))

def handle_buffer(args):
    """
    Obsługuje komendę 'buffer', która ustawia długość procent załadowania filmu(buffer) przed jego odtworzeniem.

    Funkcja przyjmuje jeden argument, który określa procent załadowania buffer .

    :param args: Lista argumentów, gdzie args[0] jest liczbą określającą buffer.
    :raises ValueError: Jeżeli argument nie jest liczbą całkowitą.
    """
    try:
        buffer = max(min(100,int(args[0])), 0)
        variables['buffer'] = buffer
        print(get_message('buffer', buffer = buffer))
    except ValueError:
        print(get_message("error_value_buffer"))

def handle_values():
    display_dictionary(variables, title="Zmienne")

commands = {
    "size": (1, 2, handle_size),
    "height": (1, handle_height),
    "width": (1, handle_width),
    "duration": (1, handle_duration),
    "frequency": (2, handle_frequency),
    "exit": (0, handle_exit),
    "play": (0, 1, handle_play),
    "help": (0,1, handle_help),
    "default": (0, 1, 2, 3, 4, 5, 6,7,8,9,10, handle_default),
    "count": (0, handle_count),
    "show": (1, handle_show),
    "interval": (1, handle_interval),
    "video": (0, 1, handle_play_video),
    "list": (0, handle_list_videos),
    "beep" : (0,1, handle_beep),
    "lang" : (1, handle_lang),
    "fps" : (1, handle_fps),
    "buffer" : (1, handle_buffer),
    "values" : (0, handle_values)
}

def handle_command(command):
    """
    Obsługuje wpisywanie komend poczas działania programu

    Funkcja komendę, w której są oddzielane arguementy i przesyłane do odpowiednich funkcji

    :param command: Komenda do wykonania.
    """
    parts = command.split()
    if len(parts) == 0:
        print(get_message('command_none', color=col_error))
        return

    cmd = parts[0]
    args = parts[1:]

    if cmd in commands:
        expected_args, func = commands[cmd][:-1], commands[cmd][-1]
        if isinstance(expected_args, tuple):
            if len(args) in expected_args:
                if 0 in expected_args and len(args) == 0:
                    func()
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