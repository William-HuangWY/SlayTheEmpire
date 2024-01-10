from GameUtils import pg

class InitialScene:
    def __init__(self, screen:pg.surface, eventSystem, paths):
        # 初始化初始畫面的狀態和變數
        self.screen = screen
        self.eventSys = eventSystem
        self.paths = paths
        self.wd_lim, self.ht_lim = screen.get_size()
        
        self.bg = pg.image.load(self.paths['InitialSceneBG']).convert()
        self.cloudEffects = [pg.image.load(self.paths['CloudEffect1']).convert_alpha(),
                            pg.image.load(self.paths['CloudEffect2']).convert_alpha(),
                            pg.image.load(self.paths['CloudEffect3']).convert_alpha()]
        for suf in self.cloudEffects: suf.set_alpha(200)
        self.cloudEffects_pos = [(900, 50), (40, 400), (600, 750)]
        self.cloudEffects_speed = [-80, 40, -70]
        self.register_events()

    def register_events(self):
        # 處理初始畫面的事件
        pass

    def build(self, input, deltaTime):
        # 更新初始畫面的狀態
        if input[0] == 1:
            print(1, input[1])
        if input[0] == -1:
            print(-1, input[1])
        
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

    def render(self):
        "render all units"
        self.screen.blit(self.bg, (0, 0))
        for i in range(len(self.cloudEffects)):
            self.screen.blit(self.cloudEffects[i], self.cloudEffects_pos[i])
        
        pass
