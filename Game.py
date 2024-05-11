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
sourceGraphFolder = 'Graph'
directory = getcwd()
dire5ctory = directory if exists(join(directory, gameDataFolder)) else ''

GameStatus_tb = 'GAMESTATUS'
Gamebuildin_tb = 'GAMEBUILDIN'
GamePaths = {
    'GameDataFolder': join(directory, gameDataFolder),
    'Cursors': join(directory, gameDataFolder, sourceGraphFolder, 'Cursors.png'),
    'InitialSceneBG': join(directory, gameDataFolder, sourceGraphFolder, 'InitialScenceBG.png'),
    'FrontGateBG': join(directory, gameDataFolder, sourceGraphFolder, 'FrontGateBG.png'),
    'MapScenceBG': join(directory, gameDataFolder, sourceGraphFolder, 'MapScenceBG.png'),
    'MapWatermarks': join(directory, gameDataFolder, sourceGraphFolder, 'MapWatermarks.png'),
    'MenuBarBG': join(directory, gameDataFolder, sourceGraphFolder, 'MenuBarBG.png'),
    'TransitionBG1': join(directory, gameDataFolder, sourceGraphFolder, 'TransitionBG1.png'),
    'Character1': join(directory, gameDataFolder, sourceGraphFolder, 'Character1.png'),
    'CloudEffect1': join(directory, gameDataFolder, sourceGraphFolder, 'Cloud1.png'),
    'CloudEffect2': join(directory, gameDataFolder, sourceGraphFolder, 'Cloud2.png'),
    'CloudEffect3': join(directory, gameDataFolder, sourceGraphFolder, 'Cloud3.png'),
    'EnergeStones': join(directory, gameDataFolder, sourceGraphFolder, 'EnergeStones.png'),
    'CardPiles': join(directory, gameDataFolder, sourceGraphFolder, 'CardPiles.png'),
    'DiscardPiles': join(directory, gameDataFolder, sourceGraphFolder, 'DiscardPiles.png'),
    'ExhaustCardIcon': join(directory, gameDataFolder, sourceGraphFolder, 'ExhaustCardIcon.png'),
    'Deck1': join(directory, gameDataFolder, sourceGraphFolder, 'Deck1.png'),
    'Deck1_Icons': join(directory, gameDataFolder, sourceGraphFolder, 'Deck1_Icons.png'),
    # 'Deck2': join(directory, gameDataFolder, sourceGraphFolder, 'Deck2.png'),
    # 'Deck2_Icons': join(directory, gameDataFolder, sourceGraphFolder, 'Deck2_Icons.png'),
    # 'Deck3': join(directory, gameDataFolder, sourceGraphFolder, 'Deck3.png'),
    # 'Deck3_Icons': join(directory, gameDataFolder, sourceGraphFolder, 'Deck3_Icons.png'),
    # 'Deck4': join(directory, gameDataFolder, sourceGraphFolder, 'Deck4.png'),
    # 'Deck4_Icons': join(directory, gameDataFolder, sourceGraphFolder, 'Deck4_Icons.png'),
    'TorchSprite': join(directory, gameDataFolder, sourceGraphFolder, 'TorchSprite.png'),
    'BatSprite': join(directory, gameDataFolder, sourceGraphFolder, 'BatSprite.png'),
    'MapIcons': join(directory, gameDataFolder, sourceGraphFolder, 'MapIcons.png'),
    'MenuIcons': join(directory, gameDataFolder, sourceGraphFolder, 'MenuIcons.png'),
    'BattleIcons': join(directory, gameDataFolder, sourceGraphFolder, 'BattleIcons.png'),
    'Monsters': join(directory, gameDataFolder, sourceGraphFolder, 'Monsters.png'),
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
        default_status = ['-1', '1', '-1,-1,', '-1', '0', '', '', '', '', '']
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
