from GameUtils import pg

class InitialScene:
    def __init__(self, screen:pg.surface, eventSystem, paths):
        # 初始化初始畫面的狀態和變數
        self.screen = screen
        self.eventSys = eventSystem
        self.paths = paths
        
        self.bg = pg.image.load(self.paths['InitialSceneBG']).convert()
        self.cloudEffects = [pg.image.load(self.paths['CloudEffect1']).convert_alpha(),
                            pg.image.load(self.paths['CloudEffect2']).convert_alpha(),
                            pg.image.load(self.paths['CloudEffect3']).convert_alpha()]
        for suf in self.cloudEffects: suf.set_alpha(200)
        self.cloudEffects_pos = [(900, 50), (40, 400), (800, 750)]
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
            
        self.render()

    def render(self):
        # 渲染初始畫面
        self.screen.blit(self.bg, (0, 0))
        for i in range(len(self.cloudEffects)):
            self.screen.blit(self.cloudEffects[i], self.cloudEffects_pos[i])
        
        pass
