from GameUtils import pg

class GameHandler:
    def __init__(self, game_name='Slay The Empire', directory='.', wd=800, ht=500) -> None:
        pg.init()
        pg.display.set_caption(game_name)
        pass
    
    def handle_events(self):
        # 處理使用者輸入事件
        pass

    def update(self):
        # 更新遊戲狀態
        pass

    def render(self):
        # 渲染當前畫面
        pass