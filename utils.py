import os
import sys
import json
import platform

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
SCALE = 8
IMAGE_WIDTH, IMAGE_HEIGHT = 120,32
TIMEBAR_LENGTH = 30
with open('messages.json', 'r', encoding='utf-8') as f:
    messages = json.load(f)
variables_file = "variables.json"

variables = {
    "width": 60,
    "height": 20,
    "duration": 200,
    "max_frequency": 500,
    "min_frequency": 200,
    "interval": 100,
    "is_beep" : 1,
    "lang" : 'en',
    "max_fps" : 24,
    "buffer" : 20
}
DEFAULTS = {
    "width": 60,
    "height": 20,
    "duration": 200,
    "max_frequency": 500,
    "min_frequency": 200,
    "interval": 100,
    "is_beep" : 1,
    "lang" : 'pl',
    "max_fps" : 24,
    "buffer" : 50
}
ANSI_COLORS = {
    "black":"\033[30m",
    "red":"\033[31m",
    "green":"\033[32m",
    "yellow":"\033[33m",
    "blue":"\033[34m",
    "magenta":"\033[35m",
    "cyan":"\033[36m",
    "white":"\033[37m",
}

def get_message(key, fallback="'{key}'", color=None, **kwargs):
    """
    Zwraca wiadomość do obsługi konsoli. Wiadomości są pobierane z messages.json

    :param key: Klucz wiadomości
    :param fallback: Zabezpieczenie, gdy klucz nie istnieje
    :param color: Kolor wiadomości
    :param **kwargs: Klucze w formatowaniu wiadomości
    :raises KeyError: Klucz nieznaleziony. Zwraca nazwę klucza.
    """
    lang = variables.get('lang', 'en')

    lang_messages = messages.get(lang, {})
    
    message = lang_messages.get(key, fallback.format(key=key))
    
    if color in ANSI_COLORS:
        return f"{ANSI_COLORS[color]}{message}\033[0m".format(**kwargs)
    
    try:
        return message.format(**kwargs)
    except KeyError:
        return message


def load_variables():
    """
    Ładuje zmienne/opcje z pliku json.
    """
    global variables
    if os.path.exists(variables_file):
        with open(variables_file, "r") as f:
            variables.update(json.load(f))
    else:
        variables.update(DEFAULTS)

def save_variables():
    """
    Zapisuje zmienne/opcje do pliku json.
    """
    with open(variables_file, "w") as f:
        json.dump(variables, f)

def clear_console():
    """
    Czyści konsolę
    """
    os.system("cls" if os.name == "nt" else "clear")

def hide_cursor():
    """
    Chowa kursor używając formatowania ANSI
    """
    sys.stdout.write("\033[?25l")
    sys.stdout.flush()

def show_cursor():
    """
    Pokazuje kursor używając formatowania ANSI
    """
    sys.stdout.write("\033[?25h")
    sys.stdout.flush()

def get_rgb_color(r, g, b):
    """
    Zwraca 'piksel' o kolorach r,g,b. 

    Uzywa kodu ANSI do wygenerowania tła i koloru znaku używając r,g,b.

    block_char - znak użyty jako piksel
    """
    return f"\033[48;2;{r};{g};{b}m\033[38;2;{r};{g};{b}m{block_char}"

def clear_color():
    """
    Czyści formatowanie konsoli
    """
    print("\033[0m", end="")

def beep(frequency=300, duration=100):
    """
    Odgrywa dźwięk 'beep'.

    W zależności od systemu stosuje inne podejście do wygenerowania

    :param frequency: Częstotliwość w HZ
    :param duration: Długość trwania w ms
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

def print_play_timebar(current, max, width=32):
    """
    Wypisuje pasek czasu podczas odtwarzania animacji poklatkowej

    :param current: Obecna klatka
    :param max: Maksymalna ilośc klatek
    :param width: Długość paska
    """
    percentage = int((current + 1) / max * (width - 2))
    print(f"[{block_char*percentage}{'-' * ((width - 2) - percentage)}] Frame: {current + 1} / {max}")

def get_frames():
    """
    Zwraca tablicę dostępnych klatek w folderze './frames'.
     
    Jeśli nie ma klatek zwraca domyślne zdjęcie
    """
    frames = [f for f in os.listdir("./frames") if f.endswith(FRAMES_EXTENSIONS)]
    if not frames:
        frames = [".././defaults/image.png"]
    return frames

def format_time(seconds):
    """
    Formatuje czas na hh:mm:ss

    :param seconds: Sekundy
    """
    minutes, seconds = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

def print_timebar(current_time, total_time):
    """
    Wypisuje pasek czasu trwania filmów.

    :param current_time: Obecny czas
    :param total_time: Maksymalny czas
    """
    progress = current_time / total_time
    filled_length = int(TIMEBAR_LENGTH * progress)
    bar = '█' * filled_length + '-' * (TIMEBAR_LENGTH - filled_length)
    current_time_str = format_time(current_time)
    total_time_str = format_time(total_time)
   
    timebar = f"[{bar}] {current_time_str} / {total_time_str}"
    
    # Center the entire timebar
    centered_timebar = timebar.center(variables['width'])
    
    sys.stdout.write("\n" + centered_timebar + "\n")
    sys.stdout.flush()

def print_controls():
    """
    Wypisuje kontrolki do odtwarzania filmu.
    """
    controls = get_message('video_controls', color='cyan')
    controls = controls.center(variables['width'])
    sys.stdout.write(controls)
    sys.stdout.flush()

def display_dictionary(data, title="Dictionary Contents"):
    """
    Wyświetla zawartość słownika w tabeli

    Do tabeli są używane znaki border unicode

    :param data: Słownik
    :param title: Tytuł tabeli
    """


    if not data:
        print("Empty dictionary")
        return

    v, h = '║', '═'
    tl, tr, bl, br = '╔', '╗', '╚', '╝'
    cl, cc, cr, ct, cb = '╠', '╬', '╣', '╦', '╩'
    
    max_key_length = max(len(str(key)) for key in data.keys())
    max_value_length = max(len(str(value)) for value in data.values())
    
    
    max_key_length = max(max_key_length, 10)
    max_value_length = max(max_value_length, 7)
    
    
    key_width = max_key_length + 2
    value_width = max_value_length + 2
    
    
    content_width = key_width + value_width + 3
    title_width = len(title) + 4
    total_width = max(content_width, title_width)
    
    
    if title_width > content_width:
        extra_space = title_width - content_width
        key_width += extra_space // 2
        value_width += extra_space - (extra_space // 2)
    
    
    horizontal_line = h * key_width
    value_line = h * value_width
    
    
    title_padding = total_width - 2
    title_line = f" {title} ".center(title_padding, '═')
    
    
    print(f"{tl}{title_line}{tr}")
    print(f"{cl}{horizontal_line}{ct}{value_line}{cr}")
    print(f"{v} {'Key':^{key_width-2}} {v} {'Value':^{value_width-2}} {v}")
    print(f"{cl}{horizontal_line}{cc}{value_line}{cr}")
    
    
    for key, value in data.items():
        print(f"║ {str(key):<{key_width-2}} ║ {str(value):<{value_width-2}} ║")
    
    
    print(f"╚{horizontal_line}{cb}{value_line}╝")

def draw_border(content, padding=1) -> str:
    """
    Rysuje ramkę dookoła podanego tekstu.

    Tekst jest dzielony między teksty w tabeli lub znakami nowej linii


    :param content: Tekst
    :param padding: Margines wewnętrzny
    """
    # Border characters
    l, r, t, b = '║', '║', '═', '═'
    tl, tr, bl, br = '╔', '╗', '╚', '╝'
    
    # Convert string to list of lines if needed
    if isinstance(content, str):
        lines = content.split('\n')
    else:
        lines = content
        
    # Remove empty strings that might appear from trailing newlines
    lines = [line for line in lines if line]

    max_length = max(len(line) for line in lines)
    total_width = max_length + (padding * 2)
    top_border = tl + (t * total_width) + tr
    bottom_border = bl + (b * total_width) + br
    padding_line = l + (' ' * total_width) + r
    padding_lines = [padding_line] * padding if padding > 0 else []
    
    content_lines = []
    for line in lines:
        padded_line = ' ' * padding + line + ' ' * (total_width - len(line) - padding)
        content_lines.append(l + padded_line + r)
    
    result = [top_border]
    result.extend(padding_lines)
    result.extend(content_lines)
    result.extend(padding_lines)
    result.append(bottom_border)
    
    return '\n'.join(result)