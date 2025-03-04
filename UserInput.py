from GameUtils import pg

class UserInput:
    def __init__(self) -> None:
        self.QUIT = -99
        self.NONE = 0
        self.MOUSE1DOWN = 1
        self.MOUSE1UP = -1
        self.MOUSEMOVE = 2
    
    def get_input(self):
        event_get, event_pos = list(), None
        for event in pg.event.get():
            if event.type == pg.QUIT: return [self.QUIT, None]
            elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                event_pos = event.pos; event_get.append(self.MOUSE1DOWN)
            elif event.type == pg.MOUSEBUTTONUP and event.button == 1:
                event_pos = event.pos; event_get.append(self.MOUSE1UP)
            elif event.type == pg.MOUSEMOTION:
                event_pos = event.pos; event_get.append(self.MOUSEMOVE)
        return [min(list(set(event_get))), event_pos] if len(event_get) else [self.NONE, None]
