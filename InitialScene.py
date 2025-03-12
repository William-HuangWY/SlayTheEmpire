from GameUtils import pg, pd
from GameUtils import UI
from tkinter import messagebox

class InitialScene:
    def __init__(self, screen: pg.surface, eventSystem, paths):
        '''Welcome page includes MenuUI and Anim'''
        self.screen = screen
        self.eventSys = eventSystem
        self.paths = paths
        self.wd_lim, self.ht_lim = screen.get_size()
        self.has_save = True if len(pd.read_sql(f"SELECT * FROM GAMESTATUS", paths['GAMESTATUS'])['Map'][0]) else False
        
        # Overlay
        self.alpha = 255
        self.overlay = pg.Surface(screen.get_size(), pg.SRCALPHA)
        
        # UI
        title = 'Slay The Empire'
        self.bg = pg.image.load(self.paths['InitialSceneBG']).convert()
        self.title = UI.Text(title, (100, 100), (1050, 112), padx=4, fg=(224, 224, 42), eventSystem=self.eventSys)
        self.title_ = UI.Text(title, (113, 112), (1024, 105), padx=4, fg=(104, 52, 52), eventSystem=self.eventSys)
        
        self.start_btn = UI.Button('START', (105, 320), (297, 100), bg=(204, 102, 52), fg=(212, 212, 212), shade=(90, 45, 45), func=lambda: self.start_game(), eventSystem=self.eventSys)
        self.continue_btn = UI.Button('CONTINUE', (90, 500), (532, 100), bg=(180, 180, 40), fg=(212, 212, 212), shade=(90, 45, 45), func=lambda: self.start_game(load_save=True), eventSystem=self.eventSys)
        self.option_btn = UI.Button('OPTION', (100, 700), (360, 100), bg=(104, 164, 164), fg=(212, 212, 212), shade=(90, 45, 45), func=lambda: self.pop_setting_window(), eventSystem=self.eventSys)
        self.quit_btn = UI.Button('QUIT', (115, 880), (242, 100), bg=(144, 42, 42), fg=(212, 212, 212), shade=(90, 45, 45), func=lambda: self.quit_game(), eventSystem=self.eventSys)
        
        clouds = pg.image.load(self.paths['Clouds']).convert_alpha()
        self.cloudEffects = [clouds.subsurface((0, 350 * py, 1200, 350)) for py in range(3)]
        for suf in self.cloudEffects: suf.set_alpha(200)
        self.cloudEffects_pos = [(900, 50), (40, 400), (600, 750)]
        self.cloudEffects_speed = [-80, 40, -70]
        
        # Event registering
        self.game_active = True
        self.register_events()

    def register_events(self):
        pass
    
    def start_game(self, load_save:bool = False):
        reload, entered, status = False, False, pd.read_sql(f"SELECT * FROM GAMESTATUS", self.paths['GAMESTATUS'])
        if not load_save and self.has_save:
            confirm = messagebox.askyesno("Confirmation", "Are you sure to abandon last game save ?\n (Reload Is Required)")
            if confirm:
                columns = status.columns
                default_status = ['-1', '1', '-1,0,(0)', '-1,', '0', '', '', '', '', '']
                self.paths['GAMESTATUS'].execute(f"DELETE FROM GAMESTATUS;")
                self.paths['GAMESTATUS'].commit()
                self.paths['GAMESTATUS'].execute(f"INSERT INTO GAMESTATUS ({', '.join(columns)}) VALUES ({', '.join(['?' for _ in columns])});", default_status)
                self.paths['GAMESTATUS'].commit()
                reload = True
            else: return
        elif self.has_save:
            room_entered = status['Enter'][0].split(',')
            room_attrs = {'room_index': room_entered[0], 'event_info': room_entered[-1]}
            if bool(int(room_attrs['event_info'].strip('()')[0])):
                self.eventSys.trigger_event('generate_room_scene', **room_attrs)
                entered = True
        
        self.alpha = 255
        self.eventSys.trigger_event('switch_scene', index='MapScene')
        if reload:
            self.eventSys.trigger_event('game_reload')
            self.eventSys.trigger_event('switch_scene_instant', index='Initial')
        elif entered:
            self.eventSys.trigger_event('switch_scene', index='Room')
            
    def quit_game(self):
        self.game_active = False

    def pop_setting_window(self):
        self.eventSys.trigger_event('call_setting', typeset=0)
            
    def build(self, userInput, deltaTime):
        '''Build all logic and effect movement''' 
        # Transparency
        self.alpha -= deltaTime * 200
        self.alpha = self.alpha if self.alpha >= 0 else 0
        
        # Update effect positons
        shift = 100
        for i in range(len(self.cloudEffects)):
            pos_x, pos_y = self.cloudEffects_pos[i]
            move_speed = self.cloudEffects_speed[i]
            if abs(pos_x) > self.wd_lim:
                if pos_x < 0 and move_speed < 0: pos_x = self.wd_lim + shift
                elif pos_x > 0 and move_speed > 0: pos_x = -(self.wd_lim + shift)
            self.cloudEffects_pos[i] = (pos_x + move_speed * deltaTime, pos_y)
        
        self.render()
        self.overlay.fill((0, 0, 0, self.alpha))
        self.screen.blit(self.overlay, (0, 0))
        return self.game_active

    def render(self):
        '''render all units'''
        self.screen.blit(self.bg, (0, 0))
        for i in range(len(self.cloudEffects)):
            self.screen.blit(self.cloudEffects[i], self.cloudEffects_pos[i])
            
        self.title_.draw(self.screen)
        self.title.draw(self.screen)
        
        self.start_btn.draw(self.screen, state='enable')
        self.continue_btn.draw(self.screen, state='enable' if self.has_save else 'disable')
        self.option_btn.draw(self.screen, state='enable')
        self.quit_btn.draw(self.screen, state='enable')
    
    def destroy(self):
        pass
