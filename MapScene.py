from GameUtils import pg

class MapScene:
    def __init__(self, screen:pg.surface, eventSystem, paths):
        # 初始化地圖路線畫面的狀態和變數
        self.screen = screen
        self.eventSys = eventSystem
        self.paths = paths
        self.wd_lim, self.ht_lim = screen.get_size()
        
        self.register_events()

    def register_events(self):
        # 處理地圖路線畫面的事件
        pass

    def build(self, input):
        # 更新地圖路線畫面的狀態
        
        self.render()

    def render(self):
        # 渲染地圖路線畫面
        pass
