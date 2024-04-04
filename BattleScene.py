from GameUtils import pg, pd

class BattleScene:
    def __init__(self, screen:pg.surface, eventSystem, paths, menu, settype: tuple[int, int]):
        '''Characters, Enemy, Card init'''
        self.screen = screen
        self.eventSys = eventSystem
        self.paths = paths
        self.menu = menu
        self.wd_lim, self.ht_lim = screen.get_size()
        self.ht_lim -= self.menu.ht
        
        # Attributes
        map_status = pd.read_sql(f"SELECT * FROM GAMESTATUS", paths['GAMESTATUS'])
        self.now_level = int(map_status['Level'][0])
        self.tp = settype
        
        # Overlay
        self.alpha = 255
        self.overlay = pg.Surface((self.wd_lim, self.ht_lim), pg.SRCALPHA)

        # battle bg
        bg_mapping = {
            0: '',
            1: 'FrontGateBG',
            2: '',
            3: '',
            4: '',
        }
        self.bg = pg.image.load(self.paths[bg_mapping[self.now_level]]).convert()
        
        # event registering
        self.register_events()

    def register_events(self):
        pass
    
    def build(self, input, deltaTime):
        '''Build all''' 
        # Transparency
        self.alpha -= deltaTime * 300
        self.alpha = self.alpha if self.alpha >= 0 else 0
        
        self.menu.attr['deltaTime'] = deltaTime
        
        self.render()
        return True

    def render(self):
        '''render all units'''
        self.screen.blit(self.bg, (0, 0))
        
        self.overlay.fill((0, 0, 0, self.alpha))
        self.screen.blit(self.overlay, (0, 0))
        
        # Draw Menu
        self.menu.draw(self.screen)
