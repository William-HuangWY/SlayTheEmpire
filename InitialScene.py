from GameUtils import pg

class InitialScene:
    def __init__(self, screen:pg.surface, eventSystem):
        # 初始化初始畫面的狀態和變數
        self.screen = screen
        self.eventSys = eventSystem
        
        self.register_events()
        pass

    def register_events(self):
        # 處理戰鬥畫面的事件
        pass

    def update(self, input):
        # 更新初始畫面的狀態
        if input[0] == 1:
            print(input[1])
        pass

    def render(self):
        # 渲染初始畫面
        pass
