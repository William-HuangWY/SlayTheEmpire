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
        self.now_pivots = []
        self.now_step = int(map_status['Step'][0])
        self.now_enter = int(map_status['Enter'][0])
        self.now_level = f"Level_{map_status['Level'][0]}"
        
        # map bg
        self.bg = pg.image.load(self.paths['MapScenceBG']).convert()
        
        # Icons
        num_x, num_y = 6, 1
        self.icons = []
        
        icons = pg.image.load(self.paths['MapIcons']).convert_alpha() # 180*30
        icons_wd, icons_ht = icons.get_size()
        icon_sz = (icons_wd // num_x, icons_ht // num_y)
        
        scale = 1.75
        for row in range(num_y):
            for col in range(num_x):
                top_left_x = col * icon_sz[0]
                top_left_y = row * icon_sz[1]
                block_surface = icons.subsurface((top_left_x, top_left_y, icon_sz[0], icon_sz[1]))
                block_surface = pg.transform.scale(block_surface, (icon_sz[0] * scale, icon_sz[1] * scale))
                self.icons.append(block_surface)
                
        # Generate pivots points
        buildin_setting = pd.read_sql(f"SELECT * FROM GAMEBUILDIN", paths['GAMEBUILDIN'])
        layers, points = buildin_setting[self.now_level][0].split(',')
        p_shift = 40
        for col in range(int(layers)):
            column = []
            p_dx = 275 + self.wd_lim * 0.65 * (col + 1) // int(layers)
            for row in range(int(points)):
                p_dy =  75 + self.menu.ht + self.ht_lim * 0.65 * (row + 1) // int(points)
                if(randint(0, 1)):
                    column.append([(p_dx + randint(-p_shift, p_shift), p_dy + randint(-p_shift, p_shift)), randint(0, 5)])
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
        self.screen.blit(self.bg, (0, 0))
        
        for column in self.now_pivots:
            for p in column:
                if p is not None:
                    pg.draw.circle(self.screen, (0, 0, 0), p[0], 5.0)
                    icon_rect = self.icons[p[1]].get_rect()
                    icon_rect.center = p[0]
                    self.screen.blit(self.icons[p[1]], icon_rect.topleft)
        
        self.menu.draw(self.screen)
        pass
