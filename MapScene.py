from GameUtils import pg, pd
from GameUtils import UI, draw_dashed_line
from GameUtils import randint, choices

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
        self.now_enter = map_status['Enter'][0].split(',')
        self.now_level = int(map_status['Level'][0])
        self.enable_click = True
        print(f"MapScene - self.now_enter: {self.now_enter}") ### Determine whether entered room
        
        # Map bg, watermarks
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
        pivots_info = self.generate_pivots(layers=lys, points=pts, saved=map_status['Map'][0])
        paths['GAMESTATUS'].execute(f"UPDATE GAMESTATUS SET Map = '{pivots_info}';")
        
        # Event registering
        self.register_events()

    def register_events(self):
        pass
    
    def generate_pivots(self, layers: int, points: int, x_shift_range:int = 40, y_shift_range:int = 5, saved:str ='', sep='_',
                        defined_posibility:dict = { 0: [1, 0, 0, 0, 0, 0],
                                                    1: [5, 0, 3, 0, 2, 0],
                                                    2: [1, 8, 0.5, 0, 0, 0.5],
                                                    3: [0, 0, 0, 1, 0, 0],
                                                    4: [6, 3, 1, 0, 0, 0],
                                                    5: [3, 0, 1, 0, 0, 6],
                                                    6: [2.5, 2.5, 2.5, 2.5, 0, 0],
                                                    7: [3, 3, 3, 0, 1, 0],
                                                    8: [0, 0, 0, 0, 0, 1],}):
        """Generate locations and paths for the game level, indexing from top to bottom and from left to right"""
        self.now_pivots, now_pivots = [], [] # [position, paths, type]
        
        # Load Map pivots
        if len(saved):
            for pivot_data in saved.split('\n'):
                pt = [p_data.strip() for p_data in pivot_data.split(',')]
                to_pos = [float(tpos) for tpos in pt[6].split(sep) if len(tpos)]
                self.now_pivots.append(UI.Icon(icon=self.icons[int(pt[0])], place=tuple(float(pos) for pos in pt[1].split(sep)),
                                               attr={'layer': int(pt[2]), 'index': int(pt[3]), 'selected': bool(int(pt[4])),
                                                     'paths': [[int(to) for to in pt[5].split(sep) if len(to)],
                                                               [tuple([to_pos[i], to_pos[i + 1]]) for i in range(0, len(to_pos), 2)]],
                                                     'shift_x': int(pt[7]), 'shift_y': int(pt[8])},
                                               func=self.enter_room, args=[int(pt[0]), int(pt[3])], eventSystem=self.eventSys))
            return saved
        
        # OR Generate New
        for col in range(layers): # locations
            column = []
            p_dx = 275 + self.wd_lim * 0.65 * (col + 1) // layers
                
            for row in range(points):
                p_dy =  75 + self.menu.ht + self.ht_lim * 0.65 * (row + 1) // points
                if(randint(0, 1)) or row == points - 1 and len([p for p in column if p is not None]) == 0:
                    column.append([(p_dx + randint(-x_shift_range, x_shift_range), p_dy + randint(-y_shift_range, y_shift_range)), list(), 
                                   choices(range(len(defined_posibility[col])), weights=defined_posibility[col])[0]])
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
        now_pivots.append([[(1740, 585), [], 7]])
        
        map_data = list()
        for column in now_pivots:
            col = now_pivots.index(column)
            for p in [p for p in column if p is not None]:
                layer, index = col + (-1 if self.now_step == -1 else 0), column.index(p)
                point_to = [now_pivots[col + 1][to][0] for to in p[1]]
                map_data.append(', '.join([str(p[2]), sep.join(str(x) for x in p[0]), str(layer), 
                                       str(index), str(int(False)), sep.join(str(x) for x in p[1]), 
                                       sep.join(sep.join(str(y) for y in x) for x in point_to), '0', '2']))
                self.now_pivots.append(UI.Icon(icon=self.icons[p[2]], place=p[0], 
                                               attr={'layer': layer, 'index': index, 'selected': False,
                                                     'paths': [p[1], point_to], 'shift_x': 0, 'shift_y': 2}, 
                                               func=self.enter_room, args=[p[2], index], eventSystem=self.eventSys))
        return '\n'.join(map_data)

    def next_map(self):
        
        pass
    
    def enter_room(self, tp: int, pdex: int):
        room_attrs = {'room_index': tp, 'pivot_index': pdex, 'event index': ''}
        self.paths['GAMESTATUS'].execute(f"UPDATE GAMESTATUS set Enter = '{','.join(str(i) for i in room_attrs.values())}';")
        room_attrs.pop('pivot_index'); self.eventSys.trigger_event('generate_room_scene', **room_attrs)
        self.eventSys.trigger_event('switch_scene_instant', index='Room')
        
    def build(self, input, deltaTime):
        '''Build all logic and room icons''' 
        self.menu.attr['deltaTime'] = deltaTime
        
        for p in self.now_pivots:
            p.attr['deltaTime'] = deltaTime
            layer = p.attr['layer']
            if layer == -1: continue
            elif layer < self.now_step:
                p.icon_ = self.icons[-1]
                p.attr['layer'] = -1
        
        self.render()
        return True

    def render(self):
        '''render all units'''
        self.screen.blit(self.bg, (0, 0))
        self.screen.blit(self.watermarks[self.now_level], self.watermark_pos)
        
        # room icons draw
        for p in self.now_pivots:
            for path in p.attr['paths'][1]: draw_dashed_line(self.screen, p.place, path, thickness=3)
            pg.draw.circle(self.screen, (234, 234, 234), p.place, 4.0)
        current_pivot = [pivot for pivot in self.now_pivots if
                         pivot.attr['layer'] == self.now_step and pivot.attr['index'] == int(self.now_enter[1])]
        for p in self.now_pivots:
            pivot_state = 'disable'
            if self.now_step == -1: pivot_state = 'enable' if p.attr['layer'] == -1 else 'disable'
            elif p.attr['layer'] == current_pivot[0].attr['layer'] + 1 and p.attr['index'] in current_pivot[0].attr['paths'][0]: pivot_state = 'enable'
            if not self.enable_click: pivot_state = 'disable'
            p.draw(self.screen, state=pivot_state) ### Need Specific Enable and X Mark
        
        # Draw Menu
        self.menu.draw(self.screen)
        
    def destroy(self):
        pass
