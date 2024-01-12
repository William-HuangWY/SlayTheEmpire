from GameUtils import pg

class TransitionAnim:
    def __init__(self, screen:pg.surface, eventSystem, paths, next_sence: str, lifetime:float = 3.0) -> None:
        resolution = screen.get_size()
        self.screen = screen
        self.eventSys = eventSystem
        self.paths = paths
        
        self.next_sence = next_sence
        self.lifetime = lifetime
        self.time_elapse = 0.0
        
        # Torch
        num_x, num_y = 6, 2
        self.torch_clip = [0.0, 6.0] # index, max_index
        self.torch_blocks = []
        
        TorchSprite = pg.image.load(self.paths['TorchSprite']).convert_alpha() # 1920*640
        sprite_wd, sprite_ht = TorchSprite.get_size()
        sprite_sz = (sprite_wd // num_x, sprite_ht // num_y)
        self.torch_pos = (resolution[0] // 2 - sprite_sz[0] // 2 - 15, resolution[1] // 2 - sprite_sz[1] // 2)
        
        for row in range(num_y):
            for col in range(num_x):
                top_left_x = col * sprite_sz[0]
                top_left_y = row * sprite_sz[1]
                block_surface = TorchSprite.subsurface((top_left_x, top_left_y, sprite_sz[0], sprite_sz[1]))
                self.torch_blocks.append(block_surface)
                
        # ♥
        # ...
        
        # Timestamps
        self.timestamp1 = lifetime * 1 / 3
        self.timestamp2 = lifetime * 2 / 3
        
        
    def build(self, input, deltaTime):
        self.time_elapse += deltaTime
        
        if self.time_elapse <= self.timestamp1: # door open
            pass
        elif self.time_elapse <= self.timestamp2: # None
            pass
        elif self.time_elapse <= self.lifetime: # door close
            pass
        else: self.eventSys.trigger_event('switch_sence_instant', index=self.next_sence)
        
        self.render()
        self.torch_clip[0] = 0.0 if self.torch_clip[0] >= self.torch_clip[1] -1.0 else self.torch_clip[0] + (deltaTime / 0.135)
        
        return True
    
    def render(self):
        '''render all units'''
        self.screen.fill((16, 16, 16))
        self.screen.blit(self.torch_blocks[int(self.torch_clip[0])], self.torch_pos) # torch light
        self.screen.blit(self.torch_blocks[int(self.torch_clip[0] + 6)], self.torch_pos) # torch