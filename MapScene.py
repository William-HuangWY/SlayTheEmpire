from GameUtils import pg, pd
from GameUtils import UI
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
        self.now_step = int(map_status['Step'][0])
        self.now_enter = int(map_status['Enter'][0])
        self.now_level = int(map_status['Level'][0])
        
        # map bg, watermarks
        self.bg = pg.image.load(self.paths['MapScenceBG']).convert()
        watermarks = pg.image.load(self.paths['MapWatermarks']).convert_alpha()
        self.watermarks = []
        
        watermarks_wd, watermarks_ht = watermarks.get_size()
        num_x, num_y, scale, alpha = 5, 1, 0.8, 75
        watermark_sz = (watermarks_wd // num_x, watermarks_ht // num_y)
        self.watermark_pos = (self.wd_lim // 2 - watermark_sz[0] * scale // 2, self.menu.ht + self.ht_lim // 2 - watermark_sz[1] * scale // 2 -50)
        
        for row in range(num_y): # Crop Surface
            for col in range(num_x):
                top_left_x = col * watermark_sz[0]
                top_left_y = row * watermark_sz[1]
                block_surface = watermarks.subsurface((top_left_x, top_left_y, watermark_sz[0], watermark_sz[1]))
                block_surface = pg.transform.scale(block_surface, (watermark_sz[0] * scale, watermark_sz[1] * scale))
                block_surface.set_alpha(alpha)
                self.watermarks.append(block_surface)
                
        # Icons
        icons = pg.image.load(self.paths['MapIcons']).convert_alpha() # 180*30
        self.icons = []
        
        icons_wd, icons_ht = icons.get_size()
        num_x, num_y, scale = 9, 1, 1.75
        icon_sz = (icons_wd // num_x, icons_ht // num_y)
        
        for row in range(num_y): # Crop Surface
            for col in range(num_x):
                top_left_x = col * icon_sz[0]
                top_left_y = row * icon_sz[1]
                block_surface = icons.subsurface((top_left_x, top_left_y, icon_sz[0], icon_sz[1]))
                block_surface = pg.transform.scale(block_surface, (icon_sz[0] * scale, icon_sz[1] * scale))
                self.icons.append(block_surface)
                
        # Generate pivots points (random)
        buildin_config = pd.read_sql(f"SELECT * FROM GAMEBUILDIN", paths['GAMEBUILDIN'])
        lys, pts = [int(i) for i in buildin_config[f"Level_{self.now_level}"][0].split(',')]
        self.generate_pivots(layers=lys, points=pts)

        for p in self.now_pivots: print(p.attr['layer'])        
        # event registering
        self.register_events()

    def register_events(self):
        pass
    
    def generate_pivots(self, layers: int, points: int, x_shift_range:int = 40, y_shift_range:int = 5):
        """Generate locations and paths for the game level, indexing from top to bottom and from left to right"""
        self.now_pivots, now_pivots = [], [] # [position, paths, type]
        
        for col in range(layers): # locations
            column = []
            p_dx = 275 + self.wd_lim * 0.65 * (col + 1) // layers
            for row in range(points):
                p_dy =  75 + self.menu.ht + self.ht_lim * 0.65 * (row + 1) // points
                if(randint(0, 1)) or row == points - 1 and len([p for p in column if p is not None]) == 0:
                    column.append([(p_dx + randint(-x_shift_range, x_shift_range), p_dy + randint(-y_shift_range, y_shift_range)), list(), randint(0, 5)])
                else:
                    column.append(None)
                    
            now_pivots.append(column)
        
        for col in range(0, layers - 1, 1): # paths
            column = now_pivots[col]
            column_next = [i for i, value in enumerate(now_pivots[col + 1]) if value is not None]
            points_next = len(column_next)
            path_index = 0
            
            for p in column:
                if p is None: continue
                pass_range = randint(1, points_next) if path_index != points_next - 1 else 1
                pass_end = path_index + pass_range if path_index + pass_range <= points_next else points_next
                for i in range(path_index, pass_end): p[1].append(column_next[i])
                path_index = pass_end - 1
            
            p_end = column.index([p for p in column if p is not None][-1])
            column[p_end][1] = [column_next[i] for i in range(column_next.index(column[p_end][1][0]), points_next, 1)]
            
        # Spawn Location
        if self.now_step == -1:
            now_pivots.insert(0, [[(240, 580), [i for i, value in enumerate(now_pivots[0]) if value is not None], 6]])
        
        # Boss Location
        for p in now_pivots[-1]:
            if p is not None: p[1] = [0]
        now_pivots.append([[(1740, 585), [], 7]]) ###
        
        '''
        for column in now_pivots:
            print(now_pivots.index(column), end=': ')
            for i in range(len(column)): print(f'({i})-{column[i]}', end=' / ')
            print()
        #'''
        
        for column in now_pivots:
            col = now_pivots.index(column)
            for p in [p for p in column if p is not None]:
                self.now_pivots.append(UI.Icon(self.icons[p[2]], p[0], 
                                               attr={'layer': col + (-1 if self.now_step == -1 else 0), 'paths': [now_pivots[col + 1][to][0] for to in p[1]], 'shift_x': 0, 'shift_y': 32}, 
                                               func=self.enter_room, args={p[2]}))
        
    def next_map(self):
        
        pass
    
    def enter_room(self, tp: int):
        print('enter room:', tp)
        pass
    
    def build(self, input, deltaTime):
        '''Build all logic and room icons''' 
        for p in self.now_pivots:
            p.attr['deltatime'] = deltaTime
            layer = p.attr['layer']
            if layer == -1: continue
            elif layer < self.now_step:
                print(layer)
                p.icon = self.icons[-1]
                p.attr['layer'] = -1
        
        self.render()
        return True

    def render(self):
        '''render all units'''
        self.screen.blit(self.bg, (0, 0))
        self.screen.blit(self.watermarks[self.now_level], self.watermark_pos)
        
        # dots draw
        # for column in self.now_pivots:
        #     for p in column:
        #         if p is not None:
        #             pg.draw.circle(self.screen, (0, 0, 0), p[0], 5.0)
        #             icon_rect = self.icons[p[2]].get_rect()
        #             self.screen.blit(self.icons[p[2]], (p[0][0] - icon_rect.width // 2, p[0][1] - icon_rect.height // 2 + 35))

        # icons draw (directly)
        # for col in range(len(self.now_pivots)):
        #     for row in range(len(self.now_pivots[col])):
        #         p = self.now_pivots[col][row]
        #         if p is not None:
        #             for to in p[1]:
        #                 pg.draw.line(self.screen, (64, 64, 44), p[0], self.now_pivots[col + 1][to][0], width=3)
                        
        #             icon_rect = self.icons[p[2]].get_rect()
        #             self.screen.blit(self.icons[p[2]], (p[0][0] - icon_rect.width // 2, p[0][1] - icon_rect.height // 2 + 35))
        
        # ui icons draw
        for p in self.now_pivots:
            for path in p.attr['paths']:
                pg.draw.line(self.screen, (64, 64, 44), p.place, path, width=3)
            pg.draw.circle(self.screen, (234, 234, 234), p.place, 3.0)
            if p.attr['layer'] == self.now_step: pstate = 'enable'
            else: pstate = 'disable'
            p.draw(self.screen, state=pstate)
            
        self.menu.draw(self.screen)
