from GameUtils import pg
from GameUtils import sin
from GameUtils import pi, uniform

class TransitionAnim:
    def __init__(self, screen: pg.surface, eventSystem, paths, next_scene: str, lifetime:float = 3.0, bg_index:int = 1) -> None:
        resolution = screen.get_size()
        self.screen = screen
        self.eventSys = eventSystem
        self.paths = paths
        
        self.next_scene = next_scene
        self.lifetime = lifetime
        self.time_elapse = 0.0
        
        # Overlay
        self.alpha = 0
        self.overlay = pg.Surface(screen.get_size(), pg.SRCALPHA)
        
        # Bg
        self.bg = pg.image.load(self.paths[f'TransitionBG{bg_index}']).convert()
        
        # Ornamental Sprite
        num_row, num_col = 2, 6
        self.torch_clip = [0.0, 6.0] # index, max_index
        self.torch_blocks = []
        
        TorchSprite = pg.image.load(self.paths['TorchSprite']).convert_alpha() # 1920x640
        sprite_wd, sprite_ht = TorchSprite.get_size()
        sprite_sz = (sprite_wd // num_col, sprite_ht // num_row)
        
        scale = 2
        for row in range(num_row):
            for col in range(num_col):
                top_left_x = col * sprite_sz[0]
                top_left_y = row * sprite_sz[1]
                block_surface = TorchSprite.subsurface((top_left_x, top_left_y, sprite_sz[0], sprite_sz[1]))
                block_surface = pg.transform.scale(block_surface, (sprite_sz[0] * scale, sprite_sz[1] * scale))
                self.torch_blocks.append(block_surface)
                
        sprite_sz = tuple([i * scale for i in sprite_sz])
        self.torch_pos = (resolution[0] // 2 - sprite_sz[0] // 2 + 50, resolution[1] // 2 - sprite_sz[1] // 2 - 46)
        
        # Loading BarRect
        self.bar_origin_wd = 660
        self.Bar_sz = (660, 16)
        self.Bar_pos = (632, 698)
        
        # Randomness Variables
        self.last_jump = 0
        
        # Pepper salt (X)
        # ...
        
    def build(self, userInput, deltaTime, fadding:float = 1.0):
        '''build all logic and sprite index'''        
        # Transparency
        self.alpha -= deltaTime * 200
        self.alpha = max(self.alpha, 0)
        
        # Modify deltaTime non-linearly
        jump_multiplier = 1.0
        wave_effect = 0.8 + 0.2 * sin(self.time_elapse * pi * 2)
        non_linear_t = (sin((min(self.time_elapse / self.lifetime, 1) - 0.5) * pi) + 1) / 1.5 + 0.3  
        if uniform(0, 1) < 0.5 and self.time_elapse - self.last_jump > 0.5:
            jump_multiplier = uniform(0.1, 2.5)
            self.last_jump = self.time_elapse

        deltaTime *= max(0.5, non_linear_t * jump_multiplier * wave_effect)
        self.time_elapse += deltaTime

        shift_x = self.bar_origin_wd * (deltaTime / self.lifetime)
        self.Bar_sz = (self.Bar_sz[0] - shift_x, self.Bar_sz[1])
        self.Bar_pos = (self.Bar_pos[0] + shift_x, self.Bar_pos[1])
        
        self.render()
        self.torch_clip[0] = 0.0 if self.torch_clip[0] >= self.torch_clip[1] - 1.0 else self.torch_clip[0] + deltaTime * 8
        if self.time_elapse >= self.lifetime and self.time_elapse < self.lifetime + fadding: self.alpha = self.alpha + deltaTime * 500
        elif self.time_elapse >= self.lifetime + fadding: self.eventSys.trigger_event('switch_scene_instant', index=self.next_scene)
        self.alpha = min(self.alpha, 255)
        
        self.overlay.fill((0, 0, 0, self.alpha))
        self.screen.blit(self.overlay, (0, 0))
        
        return True
    
    def render(self):
        '''render all units'''
        self.screen.blit(self.bg, (0, 0))
        self.screen.blit(self.torch_blocks[int(self.torch_clip[0]) % 6], self.torch_pos) # torch light
        self.screen.blit(self.torch_blocks[int(self.torch_clip[0]  % 6 + 6)], self.torch_pos) # torch
        pg.draw.rect(self.screen, (136, 136, 136), pg.Rect(self.Bar_pos, self.Bar_sz)) # bar

    def destroy(self):
        pass