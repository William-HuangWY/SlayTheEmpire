from GameWindow import *
from os import getcwd

if __name__ == '__main__':
    display_window = GameWindow('Slay The Empire', directory=getcwd())
    
    while display_window.update():
        display_window.clock.tick(40)
    exit(0)
