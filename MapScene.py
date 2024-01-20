from GameUtils import pg, pd

class MapScene:
    def __init__(self, screen:pg.surface, eventSystem, paths, menu):
        '''Map generation and status'''
        self.screen = screen
        self.eventSys = eventSystem
        self.paths = paths
        self.menu = menu
        self.wd_lim, self.ht_lim = screen.get_size()
        
        
        # Load Config
        map_status = pd.read_sql(f"SELECT * FROM GAMESTATUS", paths['GAMESTATUS'])
        self.now_pivots = list()
        self.now_step = int(map_status['Step'][0])
        self.now_enter = int(map_status['Enter'][0])
        self.now_level = f"Level_{map_status['Level'][0]}"
        
        # Generate pivots points
        buildin_setting = pd.read_sql(f"SELECT * FROM GAMEBUILDIN", paths['GAMEBUILDIN'])
        for i in range(int(buildin_setting[self.now_level][0])):
            pass
        
        self.register_events()

    def register_events(self):
        pass
    
    def next_map(self):
        
        pass

    def build(self, input, deltaTime):
        # 更新地圖路線畫面的狀態
        
        self.render()
        return True

    def render(self):
        # 渲染地圖路線畫面
        self.screen.fill((165, 175, 100))
        
        self.menu.draw(self.screen)
        pass
