from GameUtils import *

class GameWindow:
    def __init__(self, game_name:str = '', directory:str =  '') -> None:
        pg.init()
        pg.display.set_caption(game_name)
        
        self.clock = pg.time.Clock() # 1920x1080
        self.screen = pg.display.set_mode((1920, 1080), 0) # NOTRESIZABLE
        
        self.eventSystem = EventSystem()
        self.userInput = UserInput()
        
        # Scenes
        self.init_menu = InitialScene(self.screen, self.eventSystem)
    
    def handle_events(self):
        # 處理使用者輸入事件
        pass

    def update(self):
        # 更新遊戲狀態
        input = self.userInput.get_input() #;print(input)
        if input[0] == self.userInput.QUIT:
            pg.quit()
            return False
        
        self.init_menu.update(input)
        self.eventSystem.handle_events()
        return True

    def render(self):
        # 渲染當前畫面
        pass