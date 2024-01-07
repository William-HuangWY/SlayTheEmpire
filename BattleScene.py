from GameUtils import pg

class BattleScene:
    def __init__(self, screen:pg.surface, eventSystem):
        # 初始化戰鬥畫面的狀態和變數
        self.screen = screen
        self.eventSys = eventSystem
        
        self.register_events()
        pass

    def register_events(self):
        # 處理戰鬥畫面的事件
        pass
    
    def update(self, input):
        # 更新戰鬥畫面的狀態
        pass

    def render(self):
        # 渲染戰鬥畫面
        pass
