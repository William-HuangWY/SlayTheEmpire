from GameUtils import pg, pd
from GameUtils import randint

class MapScene:
    def __init__(self, screen:pg.surface, eventSystem, paths, menu):
        '''Map generation and status'''
        self.screen = screen
        self.eventSys = eventSystem
        self.paths = paths
        self.menu = menu
        self.wd_lim, self.ht_lim = screen.get_size()
        self.ht_lim -= self.menu.ht
        
        # Load Config
        map_status = pd.read_sql(f"SELECT * FROM GAMESTATUS", paths['GAMESTATUS'])
        self.now_pivots = list()
        self.now_step = int(map_status['Step'][0])
        self.now_enter = int(map_status['Enter'][0])
        self.now_level = f"Level_{map_status['Level'][0]}"
        
        # Generate pivots points
        buildin_setting = pd.read_sql(f"SELECT * FROM GAMEBUILDIN", paths['GAMEBUILDIN'])
        layers, points = buildin_setting[self.now_level][0].split(',')
        p_shift = 40
        for col in range(int(layers)):
            column = list()
            p_dx = 100 + self.wd_lim * 0.8 * (col + 1) // int(layers)
            for row in range(int(points)):
                p_dy =  50 + self.menu.ht + self.ht_lim * 0.75 * (row + 1) // int(points)
                if(randint(0, 1)):
                    column.append([(p_dx + randint(-p_shift, p_shift), p_dy + randint(-p_shift, p_shift)), None])
                else:
                    column.append(None)
                    
            self.now_pivots.append(column)
        
        # event registering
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
        '''render all units'''
        self.screen.fill((165, 175, 100))
        
        for column in self.now_pivots:
            for p in column:
                if p is not None:
                    pg.draw.circle(self.screen, (0, 0, 0), p[0], 5.0)
        
        self.menu.draw(self.screen)
        pass
