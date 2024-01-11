from GameUtils import pg

class TransitionAnim:
    def __init__(self, screen:pg.surface, eventSystem, next_sence: str, lifetime:float = 3.0) -> None:
        self.screen = screen
        self.eventSys = eventSystem
        
        self.next_sence = next_sence
        self.lifetime = lifetime
        self.time_elapse = 0.0
        self.timestamp1 = lifetime * 1 / 3
        self.timestamp2 = lifetime * 2 / 3
        
    def build(self, input, deltaTime):
        self.time_elapse += deltaTime
        
        if self.time_elapse <= self.timestamp1:
            pass
        elif self.time_elapse <= self.timestamp2:
            pass
        elif self.time_elapse <= self.lifetime:
            pass
        else: self.eventSys.trigger_event('switch_sence_instant', index=self.next_sence)
            
        return True
        