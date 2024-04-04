from GameUtils import pg, UI
from GameUtils import randint

from EventSystem import *
from UserInput import *

from TransitionAnim import *
from InitialScene import *
from MapScene import *
from BattleScene import *
from SettingScene import *

class GameWindow:
    def __init__(self, paths: dict, game_name:str = '') -> None:
        pg.init()
        pg.display.set_caption(game_name)
        
        self.size = (1920, 1080)
        
        self.screen = pg.display.set_mode(self.size, 0) # NOTRESIZABLE
        self.clock = pg.time.Clock() # 1920x1080
        self.deltaTime = 0
                
        self.eventSystem = EventSystem()
        self.userInput = UserInput()
        self.enableInput = True
        self.paths = paths
        
        # Scenes
        self.menu = UI.Menu(bg_path=paths['MenuBarBG'], icon_path=paths['MenuIcons'], icon_slice=(1, 1), eventSystem=self.eventSystem)
        self.scene = 'Initial'
        self.scenes = self.load_scenes(self.paths)
    
        self.register_events()

    def register_events(self):
        self.eventSystem.register_event_handler('switch_scene', self.switch_scene)
        self.eventSystem.register_event_handler('switch_scene_instant', self.switch_scene_instant)
        self.eventSystem.register_event_handler('switch_input_state', self.switch_input_state)
        self.eventSystem.register_event_handler('generate_room_scene', self.generate_room_scene)
        self.eventSystem.register_event_handler('call_setting', self.call_setting)
        self.eventSystem.register_event_handler('game_reload', self.reload)
    
    def switch_scene(self, kwargs: dict):
        self.scene = 'Transition'
        self.scenes[self.scene] = TransitionAnim(self.screen, self.eventSystem, self.paths, kwargs['index'], randint(1, 2))

    def switch_scene_instant(self, kwargs: dict):
        self.scene = kwargs['index']
    
    def switch_input_state(self, kwargs: dict):
        match kwargs['state']:
            case 0: self.enableInput = False
            case 1: self.enableInput = True

    def generate_room_scene(self, kwargs: dict):
        print('GameWindow - generate_room_scene:', kwargs)
        # {'room_index': ?, 'pivot_index': 0, 'event index': ''}
        match kwargs['room_index']:
            case 0: room_scene = None
            case 1: room_scene = None
            case 2: room_scene = None
            case 3: room_scene = None
            case 4: room_scene = None
            case 5: room_scene = None
            case 6: room_scene = None
            case 7: room_scene = None
            # case 8: room_scene = None # Passed
        
        self.scenes['Room'] = BattleScene(self.screen, self.eventSystem, self.paths, self.menu, settype=(-1, -1))

    def call_setting(self, kwargs: dict):
        if 'typeset' in kwargs: self.scenes['Setting'].tp = kwargs['typeset']
        self.scenes['Setting'].masked = False
        self.scenes['Setting'].last_scene = self.scene
        self.scene = 'Setting'
        
    def reload(self, kwargs: dict):
        self.scenes = None
        self.scenes = self.load_scenes(self.paths)
        
    def load_scenes(self, paths):
        # room_names = { 0: ['Mob'], 1: ['Elite'], 2: ['Unknown'], 3: ['Treasure'],
        #               4: ['Merchant'], 5: ['Camp'], 6: ['Entrance'], 7: ['Key'], 8: ['Passed']}
        return {
            'Initial': InitialScene(self.screen, self.eventSystem, paths),
            'MapScene': MapScene(self.screen, self.eventSystem, paths, self.menu),
            'Setting': SettingScene(self.screen, self.eventSystem, self.paths, self.scene),
            'Room': None,
            'Transition': None,
            }
        
    def update(self):
        # Update Screen Window 
        input = self.userInput.get_input() if self.enableInput else [0, None]
        if input[0] == self.userInput.QUIT:
            pg.quit()
            return False
        
        # Build for Screen Render
        # self.screen.fill((232, 232, 232))
        if self.scenes is None: return True
        if not self.scenes[self.scene].build(input, self.deltaTime): return False
        
        # Event Handle
        self.eventSystem.handle_events()
        
        # Display Update
        #pygame.display.flip() # OpenGL
        pg.display.update() # Pysuf
        
        return True
