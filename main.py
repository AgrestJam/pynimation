from command_handler import handle_command, handle_exit
from utils import clear_color, clear_console, draw_border, load_variables, get_message, variables
from video_player import setup_video_player

def main():
    """
    Główna funkcja kodu. 
    
    Robi setup dla opcji, konsoli i odtwarzacza, wita użytkownika i przechodzi do pętli zczytywania komend
    """
    load_variables()
    clear_console()
    setup_video_player()
    print(draw_border(get_message('greet')))
    try:
        while True:
            clear_color()
            #print(get_message('variables', variables=variables))
            user_input = input(get_message("command_input", color="cyan")).strip()
            handle_command(user_input)
            print("\033[0m", end="")
    except KeyboardInterrupt:
        handle_exit()

if __name__ == "__main__":
    main()