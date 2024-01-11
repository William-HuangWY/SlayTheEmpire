from GameUtils import pg

from EventSystem import *
from UserInput import *

from InitialScene import *
from MapScene import *
from BattleScene import *

class GameWindow:
    def __init__(self, paths: dict, game_name:str = '') -> None:
        pg.init()
        pg.display.set_caption(game_name)
        
        self.screen = pg.display.set_mode((1920, 1080), 0) # NOTRESIZABLE
        self.clock = pg.time.Clock() # 1920x1080
        self.deltaTime = 0
                
        self.eventSystem = EventSystem()
        self.userInput = UserInput()
        
        # Scenes
        self.scene = 'Initial'
        self.scenes = {
            'Initial': InitialScene(self.screen, self.eventSystem, paths),
            }
    
        self.register_events()
        
    def register_events(self):
        self.eventSystem.register_event_handler('switch_sence', self.switch_sence)
    
    def switch_sence(self, kwargs: dict):
        self.scene = kwargs['index']

    def update(self):
        # Update Screen Window 
        input = self.userInput.get_input()
        if input[0] == self.userInput.QUIT:
            pg.quit()
            return False
        
        # Build for Screen Render
        self.screen.fill((12, 12, 12))
        active = self.scenes[self.scene].build(input, self.deltaTime)
        if not active: return False
        
        # Event Handle
        self.eventSystem.handle_events()
        
        # Display Update
        #pygame.display.flip() # OpenGL
        pg.display.update() # Pysuf
        
        return True
