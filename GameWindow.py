from GameUtils import pg, gc, UI
from GameUtils import uniform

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
        
        # DISPLAY TYPE (need to set display monitor)
        self.screen = pg.display.set_mode(self.size, 0) # NOTRESIZABLE/ pg.FULLSCREEN
        self.clock = pg.time.Clock() # 1920x1080
        self.deltaTime = 0
                
        self.eventSystem = EventSystem()
        self.userInput = UserInput()
        self.enableInput = True
        self.paths = paths
        
        # Scenes
        self.menu = UI.Menu(bg_path=paths['MenuBarBG'], icon_path=paths['MenuIcons'], icon_slice=(2, 1), eventSystem=self.eventSystem)
        self.scene = 'Initial'
        self.scenes = self.load_scenes(self.paths)
    
        # Cursor
        cursors = pg.image.load(self.paths['Cursors']).convert_alpha()
        cursor_sz = (cursors.get_size()[0] // 3, cursors.get_size()[1] // 1)
        self.cursors = []
        self.cursor_index = 0
        for col in range(3): self.cursors.append(cursors.subsurface((col * cursor_sz[0], 0, cursor_sz[0], cursor_sz[1])))
        self.mouse_pos = (960, 540)
        self.set_mouse()
        
        # Events
        self.register_events()

    def register_events(self):
        self.eventSystem.register_event_handler('switch_scene', self.switch_scene)
        self.eventSystem.register_event_handler('switch_scene_instant', self.switch_scene_instant)
        self.eventSystem.register_event_handler('switch_input_state', self.switch_input_state)
        self.eventSystem.register_event_handler('generate_room_scene', self.generate_room_scene)
        self.eventSystem.register_event_handler('set_mouse', self.set_mouse)
        self.eventSystem.register_event_handler('call_setting', self.call_setting)
        self.eventSystem.register_event_handler('game_reload', self.reload)
    
    def switch_scene(self, kwargs: dict):
        self.scene = 'Transition'
        if self.scene in self.scenes and self.scenes[self.scene] is not None: 
            self.scenes[self.scene].destroy()
            del self.scenes[self.scene]; gc.collect()
        self.scenes[self.scene] = TransitionAnim(self.screen, self.eventSystem, self.paths, kwargs['index'], uniform(1, 2),
                                                 bg_index=pd.read_sql(f"SELECT * FROM GAMESTATUS", self.paths['GAMESTATUS'])['Level'][0])

    def switch_scene_instant(self, kwargs: dict):
        self.scene = self.menu.curr_scene = kwargs['index']
    
    def switch_input_state(self, kwargs: dict):
        match kwargs['state']:
            case 0: self.enableInput = False
            case 1: self.enableInput = True

    def generate_room_scene(self, kwargs: dict):
        print('GameWindow - generate_room_scene:', kwargs)
        # {'room_index': ?, 'pivot_index': 0, 'event_info': ''}
        if 'Room' in self.scenes and self.scenes['Room'] is not None: 
            self.scenes['Room'].destroy()
            del self.scenes['Room']; gc.collect()
        
        # match kwargs['room_index']:
        #     case 0: room_scene = None
        #     case 1: room_scene = None
        #     case 2: room_scene = None
        #     case 3: room_scene = None
        #     case 4: room_scene = None
        #     case 5: room_scene = None
        #     case 6: room_scene = None
        #     case 7: room_scene = None
            # case 8: room_scene = None # Passed
        
        self.scenes['Room'] = BattleScene(self.screen, self.eventSystem, self.paths, self.menu, settype=(-1, -1, -1))

    def set_mouse(self, kwargs: dict = dict()):
        visible = kwargs.get('visible', False)
        cursor_index = kwargs.get('cursor_index', 0)
        pg.mouse.set_visible(visible)
        self.cursor_index = cursor_index
        
        
    def call_setting(self, kwargs: dict):
        if 'typeset' in kwargs: self.scenes['Setting'].tp = kwargs['typeset']
        self.scenes['Setting'].masked = False
        self.scenes['Setting'].last_scene = self.scene
        self.scene = 'Setting'
        
    def reload(self, kwargs: dict):
        for scene in self.scenes:
            if self.scenes[scene] is not None:
                self.scenes[scene].destroy()
        del self.scenes; gc.collect()
        
        self.eventSystem.refresh()
        self.scenes = self.load_scenes(self.paths)
        self.register_events()
        
    def load_scenes(self, paths):
        # room_names = { 0: ['Mob'], 1: ['Elite'], 2: ['Unknown'], 3: ['Treasure'],
        #               4: ['Merchant'], 5: ['Camp'], 6: ['Entrance'], 7: ['Key'], 8: ['Passed']}
        return {
            'Initial': InitialScene(self.screen, self.eventSystem, paths),
            'MapScene': MapScene(self.screen, self.eventSystem, paths, self.menu),
            'Setting': SettingScene(self.screen, self.eventSystem, paths, self.scene),
            'Room': None,
            'Transition': None,
            }
        
    def build_mouse(self, mouse_state: int, position:tuple[int, int] = None):
        self.mouse_pos = position if position is not None else self.mouse_pos
        if self.cursor_index != -1:
            if mouse_state == 1: self.cursor_index = 1
            elif mouse_state == -1: self.cursor_index = 0
        self.screen.blit(self.cursors[self.cursor_index], self.mouse_pos)
        
    def update(self):
        # Update Screen Window
        user_input = self.userInput.get_input() if self.enableInput else [0, None]
        if user_input[0] == self.userInput.QUIT:
            pg.quit()
            return False
        
        # Build for Screen Render
        # self.screen.fill((232, 232, 232))
        if self.scenes is None: return True
        if not self.scenes[self.scene].build(user_input, self.deltaTime): return False
        
        # Mouse
        self.build_mouse(user_input[0], user_input[1])
        
        # Event Handle
        self.eventSystem.handle_events()
        
        # Display Update
        #pygame.display.flip() # OpenGL
        pg.display.update() # Pysurf
        
        return True
