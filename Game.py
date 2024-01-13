from GameWindow import *
from os import getcwd
from os.path import join, exists
from tkinter import messagebox

fps = 40
gameDataFolder = 'Assets'
sourceGraphFolder = 'Graph'
directory = getcwd()
directory = directory if exists(join(directory, gameDataFolder)) else ''

GamePaths = {
    # 'info': join(directory, gameDataFolder, '_info_.db'),
    'GameDataFolder': join(directory, gameDataFolder),
    'InitialSceneBG': join(directory, gameDataFolder, sourceGraphFolder, 'InitialScenceBG.png'),
    'TransitionBG': join(directory, gameDataFolder, sourceGraphFolder, 'TransitionBG.png'),
    'CloudEffect1': join(directory, gameDataFolder, sourceGraphFolder, 'Cloud1.png'),
    'CloudEffect2': join(directory, gameDataFolder, sourceGraphFolder, 'Cloud2.png'),
    'CloudEffect3': join(directory, gameDataFolder, sourceGraphFolder, 'Cloud3.png'),
    'TorchSprite': join(directory, gameDataFolder, sourceGraphFolder, 'TorchSprite.png'),
}

if __name__ == '__main__':
    complete = True
    for name, path in GamePaths.items():
        if not exists(path):
            messagebox.showwarning(title='Missing Source', message=f'Cannot find "{name}" !')
            complete = False
            break
        
    if complete:
        display_window = GameWindow(game_name='Slay The Empire', paths=GamePaths)
        while display_window.update():
            display_window.deltaTime = display_window.clock.tick(fps) / 1000
        exit(0)
