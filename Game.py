from GameWindow import *
from sys import exit
from os import environ
from os import getcwd
from os.path import join, exists
from sqlite3 import connect
from tkinter import messagebox

fps = 60
version = '0.0.0'
gameDataFolder = 'Assets'
sourceGraphFolder = join(gameDataFolder, 'Graph')
directory = getcwd()
directory = directory if exists(join(directory, gameDataFolder)) else ''

GameStatus_tb = 'GAMESTATUS'
Gamebuildin_tb = 'GAMEBUILDIN'
GamePaths = {
    'GameDataFolder': join(directory, gameDataFolder),
    'Cursors': join(directory, sourceGraphFolder, 'Cursors.png'),
    
    'InitialSceneBG': join(directory, sourceGraphFolder, 'InitialScenceBG.png'),
    'MenuBarBG': join(directory, sourceGraphFolder, 'MenuBarBG.png'),
    'MapScenceBG': join(directory, sourceGraphFolder, 'MapScenceBG.png'),
    'FrontGateBG': join(directory, sourceGraphFolder, 'FrontGateBG.png'),
    'TransitionBG0': join(directory, sourceGraphFolder, 'TransitionBG0.png'),
    'TransitionBG1': join(directory, sourceGraphFolder, 'TransitionBG1.png'),
    'TransitionBG2': join(directory, sourceGraphFolder, 'TransitionBG2.png'),
    'TransitionBG3': join(directory, sourceGraphFolder, 'TransitionBG3.png'),
    'TransitionBG4': join(directory, sourceGraphFolder, 'TransitionBG4.png'),
    
    'Monsters': join(directory, sourceGraphFolder, 'Monsters.png'),
    'Clouds': join(directory, sourceGraphFolder, 'Clouds.png'),
    'MapIcons': join(directory, sourceGraphFolder, 'MapIcons.png'),
    'MenuIcons': join(directory, sourceGraphFolder, 'MenuIcons.png'),
    'MapWatermarks': join(directory, sourceGraphFolder, 'MapWatermarks.png'),
    'BattleIcons': join(directory, sourceGraphFolder, 'BattleIcons.png'),
    'EnergeStones': join(directory, sourceGraphFolder, 'EnergeStones.png'),
    'CardPiles': join(directory, sourceGraphFolder, 'CardPiles.png'),
    'DiscardPiles': join(directory, sourceGraphFolder, 'DiscardPiles.png'),
    
    'Character1': join(directory, sourceGraphFolder, 'Character1.png'),
    'Deck1': join(directory, sourceGraphFolder, 'Deck1.png'),
    'Deck1_Icons': join(directory, sourceGraphFolder, 'Deck1_Icons.png'),
    # 'Deck2': join(directory, sourceGraphFolder, 'Deck2.png'),
    # 'Deck2_Icons': join(directory, sourceGraphFolder, 'Deck2_Icons.png'),
    'ExhaustCardIcon': join(directory, sourceGraphFolder, 'ExhaustCardIcon.png'),
    
    'TorchSprite': join(directory, sourceGraphFolder, 'TorchSprite.png'),
    'BatSprite': join(directory, sourceGraphFolder, 'BatSprite.png'),
    
    # General
    'BackButton': join(directory, sourceGraphFolder, 'General', 'BackButton.png'),
    'ForwardButton': join(directory, sourceGraphFolder, 'General', 'ForwardButton.png'),
}

def OpenTb(table_name, columns, db_name='GameSave.db'):
    """Open Sqlite Table"""
    conn = connect(join(directory, gameDataFolder, db_name))
    find = conn.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table_name}';")
    find_result = find.fetchall()

    if find_result:
        return conn, True
    elif columns:
        columns_str = ', '.join([col + " TEXT" for col in columns[1:]])
        conn.execute(f"CREATE TABLE IF NOT EXISTS {table_name} ({columns[0]} TEXT PRIMARY KEY{', ' + columns_str if columns_str else ''});")
        return conn, False

if __name__ == '__main__':
    environ['SDL_VIDEO_WINDOW_POS'] = "%d,%d" % (0, 10)
    complete = True
    
    # Check Resource
    for name, path in GamePaths.items():
        if not exists(path):
            messagebox.showwarning(title='Missing Source', message=f'Cannot find "{name}" !')
            complete = False
            break
    
    # Check Game Status
    status_columns = ['Step', 'Level', 'Enter', 'Hp', 'Money', 'Cards', 'Potions', 'Equipment', 'Fragments', 'Map']
    GamePaths[GameStatus_tb], existed = OpenTb(GameStatus_tb, status_columns)
    if not existed:
        default_status = ['-1', '1', '-1,0,(0)', '-1,', '0', '', '', '', '', '']
        GamePaths[GameStatus_tb].execute(f"INSERT INTO {GameStatus_tb} ({', '.join(status_columns)}) VALUES ({', '.join(['?' for _ in default_status])});", list(default_status))
        GamePaths[GameStatus_tb].commit()
        
    # Check Game Buildin
    buildin_columns = ['version', 'Level_0', 'Level_1', 'Level_2', 'Level_3', 'Level_4']
    GamePaths[Gamebuildin_tb], existed = OpenTb(Gamebuildin_tb, buildin_columns)
    if not existed:
        default_buildin = [version, '4, 3', '9, 5', '9, 5', '9, 5', '3, 1']
        GamePaths[Gamebuildin_tb].execute(f"INSERT INTO {Gamebuildin_tb} ({', '.join(buildin_columns)}) VALUES ({', '.join(['?' for _ in default_buildin])});", list(default_buildin))
        GamePaths[Gamebuildin_tb].commit()

    # Game Loop
    if complete:
        display_window = GameWindow(game_name=f'Slay The Empire v{version}', paths=GamePaths)
        while display_window.update():
            display_window.deltaTime = display_window.clock.tick(fps) / 1000
            # print('FPS:', round(1 / display_window.deltaTime, 2))
            
        # Close DB connections
        GamePaths[GameStatus_tb].close()
        GamePaths[Gamebuildin_tb].close()
        exit(0)
