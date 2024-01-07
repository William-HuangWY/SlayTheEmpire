from GameUtils import getcwd
from GameWindow import *

if __name__ == '__main__':
    display_window = GameWindow('Slay The Empire', directory=getcwd())
    
    while display_window.update():
        display_window.clock.tick(60)
    exit(0)