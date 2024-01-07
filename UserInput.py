import pygame as pg

class UserInput:
    def __init__(self) -> None:
        self.QUIT = -99
        self.NONE = 0
        self.MOUSE1DOWN = 1
        self.MOUSE1UP = -1
        self.MOUSEMOVE = 2
    
    def get_input(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return [self.QUIT, None]
            elif event.type == pg.MOUSEMOTION:
                return [self.MOUSEMOVE, event.pos]
            elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                return [self.MOUSE1DOWN, event.pos]
            elif event.type == pg.MOUSEBUTTONUP and event.button == 1:
                return [self.MOUSE1UP, event.pos]
        return [self.NONE, None]
userInput = UserInput()