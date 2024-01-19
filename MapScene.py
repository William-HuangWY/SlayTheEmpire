from GameUtils import pg

class MapScene:
    def __init__(self, screen:pg.surface, eventSystem, paths):
        '''Map generation and status'''
        self.screen = screen
        self.eventSys = eventSystem
        self.paths = paths
        self.wd_lim, self.ht_lim = screen.get_size()
        
        self.register_events()

    def register_events(self):
        pass

    def build(self, input, deltaTime):
        # 更新地圖路線畫面的狀態
        
        self.render()
        return True

    def render(self):
        # 渲染地圖路線畫面
        self.screen.fill((165, 175, 100))
        pass
