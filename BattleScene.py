from GameUtils import pg

class BattleScene:
    def __init__(self, screen:pg.surface, eventSystem, paths):
        # 初始化戰鬥畫面的狀態和變數
        self.screen = screen
        self.eventSys = eventSystem
        self.paths = paths
        self.wd_lim, self.ht_lim = screen.get_size()
        
        self.register_events()

    def register_events(self):
        pass
    
    def build(self, input, deltaTime):
        # 更新戰鬥畫面的狀態
        
        self.render()
        return True

    def render(self):
        # 渲染戰鬥畫面
        pass
