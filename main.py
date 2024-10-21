from command_handler import handle_command
from utils import clear_color, clear_console, load_variables, save_variables, get_message, variables
from video_player import setup_video_player

def main():
    load_variables()
    clear_console()
    setup_video_player()

    while True:
        clear_console()
        clear_color()
        print(get_message('variables', variables=variables))
        user_input = input("Enter command: ").strip()
        handle_command(user_input)
        print("\033[0m", end="")

if __name__ == "__main__":
    main()