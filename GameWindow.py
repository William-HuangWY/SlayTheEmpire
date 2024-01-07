from GameUtils import pg
from EventSystem import eventSystem
from UserInput import userInput

class GameWindow:
    def __init__(self, game_name:str = '', directory:str =  '.') -> None:
        pg.init()
        pg.display.set_caption(game_name)
        
        self.clock = pg.time.Clock() # 1920x1080
        self.screen = pg.display.set_mode((1920, 1080), pg.RESIZABLE)
        pass
    
    def handle_events(self):
        # 處理使用者輸入事件
        pass

    def update(self):
        # 更新遊戲狀態
        input = userInput.get_input() #;print(input)
        if input[0] == userInput.QUIT:
            pg.quit()
            return False
        
        eventSystem.handle_events()
        return True

    def render(self):
        # 渲染當前畫面
        pass