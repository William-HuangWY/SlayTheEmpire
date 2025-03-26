from GameUtils import pg
from GameUtils import UI
from GameUtils import pd

class SettingScene:
    def __init__(self, screen: pg.surface, eventSystem, paths, last_scene: str, settype:int = 0):
        self.screen = screen
        self.eventSys = eventSystem
        self.paths = paths
        self.last_scene = last_scene
        self.tp = settype
        
        self.masked = False
        self.close_btn = UI.Button(f'X', (1005, 320), (278, 100), bg=(90, 60, 90), fg=(212, 212, 212), shade=(90, 45, 45), func=lambda: self.close(), eventSystem=self.eventSys)
        self.return_btn = UI.Button(f'RS', (1005, 520), (160, 100), bg=(90, 60, 90), fg=(212, 212, 212), shade=(90, 45, 45), func=lambda: self.retrun_menu(), eventSystem=self.eventSys)
        
    def close(self):
        self.eventSys.trigger_event('switch_scene_instant', index=self.last_scene)
        self.eventSys.trigger_event('set_mouse', visible=False, cursor_index=0)
        
    
    def retrun_menu(self):
        self.paths['GAMESTATUS'].commit()
        self.eventSys.trigger_event('game_reload')
        self.eventSys.trigger_event('switch_scene_instant', index='Initial')
        self.eventSys.trigger_event('set_mouse', visible=False, cursor_index=0)
    
    def build(self, userInput, deltaTime):
        '''build all'''
        self.eventSys.trigger_event('set_mouse', visible=True, cursor_index=-1)
        match self.tp:
            case 0: self.normal_render()
            case 1: self.ingame_render()
            
        return True

    def normal_render(self):
        '''render all normal setting units'''
        if not self.masked:
            self.masked = True
            self.close_btn.text = f'X:{self.tp}'
            self.close_btn.build_rects()
            overlay = pg.Surface(self.screen.get_size(), pg.SRCALPHA)
            overlay.fill((0, 0, 0, 164))
            self.screen.blit(overlay, (0, 0))
            
        self.close_btn.draw(self.screen, state='enable')
        self.return_btn.draw(self.screen, state='disable')
        
    def ingame_render(self):
        '''render all ingame setting units'''
        if not self.masked:
            self.masked = True
            self.close_btn.text = f'X:{self.tp}'
            self.close_btn.build_rects()
            overlay = pg.Surface(self.screen.get_size(), pg.SRCALPHA)
            overlay.fill((0, 0, 0, 164))
            self.screen.blit(overlay, (0, 0))
            
        self.close_btn.draw(self.screen, state='enable')
        self.return_btn.draw(self.screen, state='enable')
    
    def destroy(self):
        pass
