from GameUtils import pg, UI
from GameUtils import randint

from EventSystem import *
from UserInput import *

from TransitionAnim import *
from InitialScene import *
from MapScene import *
from BattleScene import *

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
        self.paths = paths
        
        # Scenes
        self.menu = UI.Menu(paths['MenuBarBG'])
        self.scene = 'Initial'
        self.scenes = {
            'Initial': InitialScene(self.screen, self.eventSystem, paths),
            'MapSence': MapScene(self.screen, self.eventSystem, paths, self.menu),
            
            'Transition': None,
            }
    
        self.register_events()

    def register_events(self):
        self.eventSystem.register_event_handler('switch_scence', self.switch_scence)
        self.eventSystem.register_event_handler('switch_scence_instant', self.switch_scence_instant)
    
    def switch_scence(self, kwargs: dict):
        self.scene = 'Transition'
        self.scenes[self.scene] = TransitionAnim(self.screen, self.eventSystem, self.paths, kwargs['index'], randint(1, 4))

    def switch_scence_instant(self, kwargs: dict):
        self.scene = kwargs['index']
        
    def update(self):
        # Update Screen Window 
        input = self.userInput.get_input()
        if input[0] == self.userInput.QUIT:
            pg.quit()
            return False
        
        # Build for Screen Render
        self.screen.fill((232, 232, 232))
        active = self.scenes[self.scene].build(input, self.deltaTime)
        if not active: return False
        
        # Event Handle
        self.eventSystem.handle_events()
        
        # Display Update
        #pygame.display.flip() # OpenGL
        pg.display.update() # Pysuf
        
        return True
