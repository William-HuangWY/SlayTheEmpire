from GameUtils import pg

class MapScene:
    def __init__(self, screen:pg.surface, eventSystem):
        # 初始化地圖路線畫面的狀態和變數
        self.screen = screen
        self.eventSys = eventSystem
        
        self.register_events()
        pass

    def register_events(self):
        # 處理地圖路線畫面的事件
        pass

    def update(self, input):
        # 更新地圖路線畫面的狀態
        pass

    def render(self):
        # 渲染地圖路線畫面
        pass
