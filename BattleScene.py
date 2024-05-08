from GameUtils import pg, pd, repeat
from GameUtils import StatusBar, Deck, ParticleSystem
from GameUtils import radians, sin, cos, outline_surface
from GameUtils import randint, choices

class BattleScene:
    def __init__(self, screen:pg.surface, eventSystem, paths, menu, settype: tuple[int, int]):
        '''Characters, Enemy, Card init'''
        self.screen = screen
        self.eventSys = eventSystem
        self.particleSys = ParticleSystem()
        self.paths = paths
        self.menu = menu
        self.wd_lim, self.ht_lim = screen.get_size()
        self.ht_lim -= self.menu.ht
        
        # Attributes
        map_status = pd.read_sql(f"SELECT * FROM GAMESTATUS", paths['GAMESTATUS'])
        self.now_level = int(map_status['Level'][0])
        self.tp = settype
        
        # Overlay
        self.alpha = 255
        self.overlay = pg.Surface(screen.get_size(), pg.SRCALPHA)

        # Battle bg
        bg_mapping = {
            0: '',
            1: 'FrontGateBG',
            2: '',
            3: '',
            4: '',
        }
        self.bg = pg.image.load(self.paths[bg_mapping[self.now_level]]).convert()
        self.bg_shft = repeat((0, 0))

        # Icons
        self.battleIcons = []
        battleIcons = pg.image.load(self.paths['BattleIcons']).convert_alpha()
        battleIcon_sz = (40, 45)
        for row in range(battleIcons.get_size()[1] // battleIcon_sz[1]):
            for col in range(battleIcons.get_size()[0] // battleIcon_sz[0]):
                self.battleIcons.append(battleIcons.subsurface((col * battleIcon_sz[0], row * battleIcon_sz[1], battleIcon_sz[0], battleIcon_sz[1])))
        
        self.exhaustCardIcon = pg.image.load(self.paths['ExhaustCardIcon']).convert_alpha()
        self.exhaustCardIcon_pos = (1820, 800)
        self.exhaustCardIcon_hovered = False
        
        # Character
        self.character = 1 ###
        self.character_health = {
            1: [84, 84],
            2: [0, 0],
            3: [0, 0],
            4: [0, 0],
        }[self.character]
        self.character_pos = (450, 562) 
        self.character_target_pos = self.character_pos
        self.character_sprite = []
        self.character_sprite_index = 0
        self.character_flipx = False
        self.character_on_single_action = False
        self.character_on_ultimate_action = False
        self.character_on_hurt_action = False
        self.character_on_party_action = False
        self.character_on_die_action = False
        self.character_partical_args = []
        self.character_sprite_dim = {
            1: [3, 3],
            2: [0, 0],
            3: [0, 0],
            4: [0, 0],
        }
        character_sprite = pg.image.load(self.paths[f'Character{self.character}']).convert_alpha()
        self.character_sprite_sz = (character_sprite.get_size()[0] // self.character_sprite_dim[self.character][1], character_sprite.get_size()[1] // self.character_sprite_dim[self.character][0])
        for row in range(self.character_sprite_dim[self.character][0]):
            for col in range(self.character_sprite_dim[self.character][1]):
                top_left_x = col * self.character_sprite_sz[0]
                top_left_y = row * self.character_sprite_sz[1]
                block_surface = character_sprite.subsurface((top_left_x, top_left_y, self.character_sprite_sz[0], self.character_sprite_sz[1]))
                self.character_sprite.append(block_surface)
        
        self.character_shadow = pg.Surface((180, 40), pg.SRCALPHA)
        self.character_shadow_pos = (self.character_pos[0] -95, 715)
        self.character_shadow_on_follow = False
        statusBar_outer_length, statusBar_outer_height = 320 , 45
        self.character_statusBar = StatusBar(self.character_health, (statusBar_outer_length, statusBar_outer_height), (self.character_pos[0] - statusBar_outer_length // 2,
                                              self.character_pos[1] - self.character_sprite_sz[1] // 2 - statusBar_outer_height * 2), is_character=True, shield_icon=self.battleIcons[0])
        self.character_statusBar_hide = False
        
        # Deck
        self.deck = Deck(self.paths[f'Deck{self.character}'], self.paths[f'Deck{self.character}_Icons'], self.character,
                         cards=None)
        
        # Energy Stone 
        self.energeStone = []
        energe_stones = pg.image.load(self.paths['EnergeStones']).convert_alpha()
        energe_stones_sz = (energe_stones.get_size()[0] // 4, energe_stones.get_size()[1] // 1)
        for i in range(4): self.energeStone.append(energe_stones.subsurface((energe_stones_sz[0] * i, 0, energe_stones_sz[0], energe_stones_sz[1])))
        self.energeStone = self.energeStone[self.character - 1]
        self.energeStone_pos = (30, 795)
        
        # Card Pile
        self.card_pile = []
        card_piles = pg.image.load(self.paths['CardPiles']).convert_alpha()
        card_pile_sz = (card_piles.get_size()[0] // 4, card_piles.get_size()[1] // 1)
        for i in range(4): self.card_pile.append(card_piles.subsurface((card_pile_sz[0] * i, 0, card_pile_sz[0], card_pile_sz[1])))
        self.card_pile = self.card_pile[self.character - 1]
        self.card_pile_pos = (30, 885)
        self.card_pile_hovered = False
        
        # DisCard Pile
        self.discard_pile = []
        discard_piles = pg.image.load(self.paths['DiscardPiles']).convert_alpha()
        discard_pile_sz = (discard_piles.get_size()[0] // 4, discard_piles.get_size()[1] // 1)
        for i in range(4): self.discard_pile.append(discard_piles.subsurface((discard_pile_sz[0] * i, 0, discard_pile_sz[0], discard_pile_sz[1])))
        self.discard_pile = self.discard_pile[self.character - 1]
        self.discard_pile_pos = (1710, 915)
        self.discard_pile_hovered = False
        
        # Ornamental Sprite ('src', (num: row, col), [init_pos: x, y])
        sprite_mapping = {
            0: ['', (0, 0), [0, 0]],
            1: ['BatSprite', (1, 14), [800, 320]],
            2: ['', (0, 0), [0, 0]],
            3: ['', (0, 0), [0, 0]],
            4: ['', (0, 0), [0, 0]],
        }
        Sprite = pg.image.load(self.paths[sprite_mapping[self.now_level][0]]).convert_alpha()
        self.sprite = [[], 0.0, sprite_mapping[self.now_level][2]]
        self.sprite_attr = dict()
        
        scale = 1
        self.sprite_sz = (Sprite.get_size()[0] // sprite_mapping[self.now_level][1][1], Sprite.get_size()[1] // sprite_mapping[self.now_level][1][0])
        for row in range(sprite_mapping[self.now_level][1][0]):
            for col in range(sprite_mapping[self.now_level][1][1]):
                top_left_x = col * self.sprite_sz[0]
                top_left_y = row * self.sprite_sz[1]
                block_surface = Sprite.subsurface((top_left_x, top_left_y, self.sprite_sz[0], self.sprite_sz[1]))
                block_surface = pg.transform.scale(block_surface, (self.sprite_sz[0] * scale, self.sprite_sz[1] * scale))
                self.sprite[0].append(block_surface)
        
        # event registering
        self.register_events()

    def register_events(self):
        self.eventSys.register_event_handler('character_action', self.character_action)
    
    def screen_shake(self, amplitude: int, intensity: int, init_way:int = 1):
        for _ in range(0, 3):
            for x_shft in range(0, amplitude, intensity):
                yield x_shft * init_way, randint(-1, 1)
            for x_shft in range(amplitude, 0, intensity):
                yield x_shft * init_way, randint(-1, 1)
            init_way *= -1
        while True: yield 0, 0

    def character_action(self, kwargs: dict):
        self.character_partical_args = []
        match kwargs['type']:
            case 'single':
                self.character_on_single_action = True
                self.character_target_pos = (self.character_target_pos[0] + kwargs['motion_dis'], self.character_target_pos[1])
                self.character_shadow_on_follow = True
                self.character_flipx = False if kwargs['motion_dis'] > 0 else True #  effect_pos1=(600, 600), effect_pos2=(700, 650)
                dx1, dy1 = kwargs['effect_pos1']; dx2, dy2 = kwargs['effect_pos2']; dist = ((dx2 - dx1) ** 2 + (dy2 - dy1) ** 2) ** 0.5
                self.character_partical_args = [(dx1, dy1), ((dx1 + dx2) / 2, (dy1 + dy2) / 2), (dx2, dy2), ((dx2 - dx1) / dist, (dy2 - dy1) / dist), # pos1, mid, pos2, vector
                                                kwargs.get('effect_speed', 500), 1, kwargs.get('effect_acclerate', 100), kwargs.get('effect_width_rate', 50), dist, False] # spd, w_rate, spd_arg, w_rate_arg, origin_dist, done
            case 'ultimate':
                self.character_on_ultimate_action = True
                self.character_target_pos = kwargs['dest']
                self.character_shadow_on_follow = False
                self.character_statusBar_hide = True
                self.character_flipx = False if kwargs['dest'][0] > self.character_pos[0] else True
                self.character_partical_args = [-40, 85, [1, 1], 260] # start_angle, end_angle, (width, sign), radius
            case 'hurt':
                self.character_on_hurt_action = True
                self.character_sprite_index = 6
            case 'party':
                self.character_on_party_action = True
            case 'die':
                self.character_on_die_action = True
    
    def handle_effect(self, input, deltaTime):
        
        match self.now_level:
            case 0: pass
            case 1: # Flying bat animation
                if 1 not in self.sprite_attr: self.sprite_attr[1] = [0.0, 1, 255] # time_elpase, transparency
                if self.sprite[2] == [800, 320]: # stay at init position
                    if (input[0] == 1 and ((input[1][0] - 825) ** 2 + (input[1][1] - 345) ** 2) ** 0.5 <= 20) \
                        or (self.sprite_attr[1][0] >= 45.0):
                        self.sprite_attr[1][0] = 0.0
                        self.sprite[2][1] += 1.0
                    else:
                        if self.sprite[1] < 1.0: self.sprite[1] = self.sprite[1] + deltaTime * 0.1 if self.sprite[1] + deltaTime * 0.1 < 2.0 else 0.0
                        else: self.sprite[1] = self.sprite[1] + deltaTime * 1.5 if self.sprite[1] + deltaTime * 1.5 < 2.0 else 0.0
                        self.sprite[1] = 0.0 if self.sprite[1] >= 2.0 else self.sprite[1]
                    self.sprite_attr[1][2] = 255 if self.sprite_attr[1][2] + deltaTime * 100 > 255 else self.sprite_attr[1][2] + deltaTime * 100
                else:
                    if self.sprite[2][0] > -100: # keep flying
                        self.sprite[2][0] -= deltaTime * 250 # x position
                        self.sprite[2][1] += self.sprite_attr[1][1] * choices([1, -1], weights=[9, 1])[0] * deltaTime * 120 # y position
                        if abs(self.sprite[2][1] - 320) >= 60: self.sprite_attr[1][1] *= -1
                        self.sprite[1] = 5.0 if self.sprite[1] + deltaTime * 15 >= 9.0 else self.sprite[1] + deltaTime * 15
                        self.sprite_attr[1][2] = 255
                        for _ in range(randint(1, 4)):
                            self.particleSys.create({
                                'type': 'square',
                                'position': (self.sprite[2][0] + self.sprite_sz[0] // 2, self.sprite[2][1] + self.sprite_sz[1] // 2),
                                'position_shift_rate': (randint(30, 100), randint(-50, 50)),
                                'lifeTime': 2,
                                'color': (0, 0, 0, 255),
                                'alpha_shift_rate': randint(-100, -40),
                                'width': randint(4, 8),
                                'width_shift_rate': -30,
                                })
                    elif self.sprite_attr[1][0] >= 30.0:
                        self.sprite_attr[1][0] = 0.0
                        self.sprite[2] = [800, 320]
                        self.sprite_attr[1][2] = 0
                
                self.sprite_attr[1][0] += deltaTime
                self.sprite[0][int(self.sprite[1])].set_alpha(int(self.sprite_attr[1][2]))
            case 2: pass
            case 3: pass
            case 4: pass
    
    def build(self, input, deltaTime):
        '''Build all''' 
        # Transparency
        self.alpha -= deltaTime * 300
        self.alpha = self.alpha if self.alpha >= 0 else 0 
        self.menu.attr['deltaTime'] = deltaTime
        
        # Handle Input
        if input[1] is not None:
            self.card_pile_hovered, self.discard_pile_hovered, self.exhaustCardIcon_hovered = False, False, False
            if self.card_pile.get_rect(topleft=(self.card_pile_pos)).collidepoint(input[1]):
                self.card_pile_hovered = True
            elif self.discard_pile.get_rect(topleft=(self.discard_pile_pos)).collidepoint(input[1]):
                self.discard_pile_hovered = True
            elif self.exhaustCardIcon.get_rect(topleft=(self.exhaustCardIcon_pos)).collidepoint(input[1]):
                self.exhaustCardIcon_hovered = True
        
        # if input[0] == 1:
        #     center, length, way = (1000, 600), 240, 1 if randint(0, 1) else -1
        #     if input[1][0] >= 960: self.eventSys.trigger_event('character_action', type='ultimate', dest=input[1])
        #     else: self.eventSys.trigger_event('character_action', type='single', motion_dis=100,
        #                                       effect_pos1=(center[0] - (way * length // 2), center[1] + randint(0, length * 3 // 4)),
        #                                       effect_pos2=(center[0] + (way * length // 2), center[1] - randint(0, length * 3 // 4)))
        if input[0] == 1:
            #'''
            for _ in range(randint(15, 25)):
                self.particleSys.create({
                    'type': 'circle',
                    'position': (input[1][0], input[1][1]),
                    'position_shift_rate': (randint(-50, 50), randint(-50, 50)),
                    'lifeTime': 3,
                    'color': (224, 224, 224, 224),
                    'alpha_shift_rate': randint(-200, -100),
                    'radius': randint(6, 10),
                    'radius_shift_rate': -15,
                    })
            #'''
            '''
            for _ in range(randint(10, 20)):
                self.particleSys.create({
                    'type': 'square',
                    'position': (input[1][0], input[1][1]),
                    'position_shift_rate': (randint(-50, 50), randint(-50, 50)),
                    'lifeTime': 4,
                    'color': (255, 255, 255, 255),
                    'alpha_shift_rate': randint(-100, -20),
                    'width': randint(6, 10),
                    'width_shift_rate': -15,
                    })
            '''
        
        # Character Sprite index
        dist_x, dist_y = self.character_target_pos[0] - self.character_pos[0], self.character_target_pos[1] - self.character_pos[1]
        dist = (dist_x ** 2 + dist_y ** 2) ** 0.5
        
        if self.character_on_single_action:
            input = (-1, input[1]) # release cursor focus
            if not self.character_partical_args[-1]: # Particals
                for _ in range(randint(30, 60)):
                    distx, disty = self.character_partical_args[0][0] - self.character_partical_args[2][0], self.character_partical_args[0][1] - self.character_partical_args[2][1]
                    dist_end, dist_thres = (distx ** 2 + disty ** 2) ** 0.5, 20
                    for y_shft in range(-int(self.character_partical_args[5] // 2), int(self.character_partical_args[5] // 2) + 1):
                        self.particleSys.create({
                            'type': 'square',
                            'position': (self.character_partical_args[0][0], self.character_partical_args[0][1] + y_shft),
                            'position_shift_rate': (randint(-10, 10), randint(-30, 30)),
                            'lifeTime': 1, 'color': choices([(220, 220, 220, 220), (214, 214, 214, 214), (208, 208, 208, 208)])[0],
                            'alpha_shift_rate': randint(-100, -20),
                            'width': randint(8, 16), 'width_shift_rate': -50,
                            })

                    self.character_partical_args[0] = (self.character_partical_args[0][0] + self.character_partical_args[3][0] * deltaTime * self.character_partical_args[4],
                                                       self.character_partical_args[0][1] + self.character_partical_args[3][1] * deltaTime * self.character_partical_args[4])
                    self.character_partical_args[4] += self.character_partical_args[6] * deltaTime
                    self.character_partical_args[5] += self.character_partical_args[7] * deltaTime
                    if self.character_partical_args[7] > 0 and abs(dist_end - self.character_partical_args[-2] / 2) < dist_thres: self.character_partical_args[7] *= -1
                    if self.character_partical_args[3][0] > 0: self.character_partical_args[-1] = True if self.character_partical_args[0][0] >= self.character_partical_args[2][0] else False
                    elif self.character_partical_args[3][0] < 0: self.character_partical_args[-1] = True if self.character_partical_args[0][0] <= self.character_partical_args[2][0] else False
                    if dist_end < dist_thres: self.character_partical_args[-1] = True
            if dist < 10 or (self.character_pos[0] > self.character_target_pos[0] and not self.character_flipx)\
                or (self.character_pos[0] < self.character_target_pos[0] and self.character_flipx):
                self.character_on_single_action = False
                self.character_target_pos = (450, 562)
            else:
                self.character_sprite_index = 0
                # self.character_shadow_pos = (self.character_pos[0] -95, self.character_shadow_pos[1])
                self.character_pos = (self.character_pos[0] + 1000 * deltaTime * (-1 if self.character_flipx else 1), self.character_pos[1])
        elif self.character_on_party_action:
            input = (-1, input[1]) # release cursor focus
            pass
        elif self.character_on_ultimate_action:
            input = (-1, input[1]) # release cursor focus
            if  dist > 20: # On moving
                self.character_sprite_index = 2
                self.character_pos[0] + (dist_x * deltaTime * 500 / dist)
                self.character_pos = (self.character_pos[0] + (dist_x * deltaTime * 1400 / dist), self.character_pos[1] + (dist_y * deltaTime * 1400 / dist))
                for _ in range(randint(5, 10)):
                    for x_shft in [-30, 30]:
                        self.particleSys.create({
                            'type': 'square', 'position': (self.character_pos[0] + x_shft, self.character_pos[1] + self.character_sprite_sz[1] // 2 - 5),
                            'position_shift_rate': (randint(-20, -5), randint(5, 15)),
                            'lifeTime': 1, 'color': (0, 0, 0, 255),
                            'alpha_shift_rate': randint(-40, -20),
                            'width': randint(6, 10), 'width_shift_rate': -50})   
            elif self.character_partical_args[0] <= self.character_partical_args[1]: # Play Animation & Effect
                self.character_sprite_index += (14 * deltaTime) if self.character_sprite_index + 14 * deltaTime <\
                    self.character_sprite_dim[self.character][0] * self.character_sprite_dim[self.character][1] else 0
                for _ in range(6):
                    angle = self.character_partical_args[0] if not self.character_flipx else -(180 + self.character_partical_args[0])
                    for _ in range(randint(10, 20)):
                        for shft_x in range(-int(self.character_partical_args[2][0] // 2), int(self.character_partical_args[2][0] // 2) + 1):
                            self.particleSys.create({
                                'type': 'square',
                                'position': (self.character_target_pos[0] + self.character_partical_args[3] * cos(radians(angle)) + shft_x * 6
                                             , self.character_target_pos[1] + self.character_partical_args[3] * sin(radians(angle))),
                                'position_shift_rate': (randint(-20, 20), randint(-15, -5)),
                                'lifeTime': 1, 'color': choices([(220, 220, 220, 220), (214, 214, 214, 214), (208, 208, 208, 208)])[0],
                                #choices([(162, 64, 23, 127), (164, 31, 16, 127), (164, 65, 16, 127)])[0], #choices([(255, 255, 255, 127), (204, 204, 204, 127), (236, 236, 236, 127)])[0], #choices([(153, 0, 0, 127), (244, 229, 93, 127), (242, 228, 123, 127)])[0],
                                'alpha_shift_rate': randint(-100, -20),
                                'width': randint(8, 16), 'width_shift_rate': -50,
                                })
                    self.character_partical_args[0] += 100 * deltaTime
                    if self.character_partical_args[2][1] > 0:
                        if self.character_partical_args[2][0] + 8 * deltaTime >= 10: self.character_partical_args[2][1] *= -1
                        else: self.character_partical_args[2][0] += 8 * deltaTime
                    else: self.character_partical_args[2][0] = self.character_partical_args[2][0] - 8 * deltaTime if self.character_partical_args[2][0] - 8 * deltaTime >= 1 else 1
                    self.character_partical_args[3] = self.character_partical_args[3] - 50 * deltaTime if self.character_partical_args[3] - 50 * deltaTime >= 1 else 1
            else: # Trigger hold back
                self.bg_shft = self.screen_shake(20, 5)
                self.character_on_ultimate_action = False
                self.character_sprite_index = 0
                self.character_target_pos = (450, 562)
        elif self.character_on_hurt_action:
            input = (-1, input[1]) # release cursor focus
            if self.character_sprite_index + 25 * deltaTime < 9: self.character_sprite_index += 25 * deltaTime
            else: self.character_on_hurt_action = False
        elif self.character_on_die_action:
            input = (-1, input[1]) # release cursor focus
            pass
        else: # Default
            if (dist_x ** 2 + dist_y ** 2) ** 0.5 > 10: # Move back
                self.character_pos = (self.character_pos[0] + (dist_x * deltaTime * 1200 / dist), self.character_pos[1] + (dist_y * deltaTime * 1200 / dist))
                if bool(dist_x > 0 and self.character_pos[0] > self.character_target_pos[0]) or\
                   bool(dist_x < 0 and self.character_pos[0] < self.character_target_pos[0]): self.character_pos = self.character_target_pos
            else: # Idle
                self.character_flipx = False
                self.character_statusBar_hide = False
                self.character_pos = self.character_target_pos
            self.character_shadow_pos = (self.character_pos[0] -95, self.character_shadow_pos[1])
            self.character_sprite_index = self.character_sprite_index + 2.5 * deltaTime if self.character_sprite_index + 2.5 * deltaTime < 3 else 0
        
        # Scene Effect
        self.handle_effect(input, deltaTime)

        # Render Scene Units
        self.render()
        
        # Render Particle
        self.particleSys.handle_particle(self.screen, deltaTime)
        
        # Build Deck
        on_drag = self.deck.build(self.screen, input, deltaTime)
        if on_drag: self.render_indicators()

        # Overlay
        self.overlay.fill((0, 0, 0, self.alpha))
        self.screen.blit(self.overlay, (0, 0))
        
        return True

    def render(self):
        '''render all units'''
        self.screen.fill((0, 0, 0, 255))
        self.screen.blit(self.bg, next(self.bg_shft))
        self.screen.blit(self.sprite[0][int(self.sprite[1])], self.sprite[2])
        
        # Buttons
        self.screen.blit(self.energeStone, self.energeStone_pos)
        self.screen.blit(self.card_pile, self.card_pile_pos)
        if self.card_pile_hovered:
            self.screen.blit(outline_surface(self.card_pile, (245, 245, 255, 200)), self.card_pile_pos)
        self.screen.blit(self.discard_pile, self.discard_pile_pos)
        if self.discard_pile_hovered:
            self.screen.blit(outline_surface(self.discard_pile, (245, 245, 255, 200)), self.discard_pile_pos)
        self.screen.blit(self.exhaustCardIcon, self.exhaustCardIcon_pos) # Add: Gray(OuterCircle) + Light Blue(Number)
        if self.exhaustCardIcon_hovered and randint(0, 1):
            for pos_shft in [[21, 42], [34, 44], [44, 46], [56, 48], [65, 51], ]:
                self.particleSys.create({
                    'type': 'square',
                    'position': (self.exhaustCardIcon_pos[0] + pos_shft[0] + randint(-4, 4),
                                 self.exhaustCardIcon_pos[1] + pos_shft[1] + randint(-4, 4)),
                    'position_shift_rate': (randint(-15, 20), randint(-40, 50)),
                    'lifeTime': 1,
                    'color': choices([(24, 24, 24, 200), (102, 36, 42, 200)])[0],
                    'alpha_shift_rate': randint(-160, -80),
                    'width': randint(4, 8),
                    'width_shift_rate': -8,
                    })
        
        # Character
        pg.draw.ellipse(self.character_shadow, (0, 0, 0, 128), self.character_shadow.get_rect())
        character_surf = self.character_sprite[int(self.character_sprite_index)] if not self.character_flipx\
            else pg.transform.flip(self.character_sprite[int(self.character_sprite_index)], True, False)
        if self.character_pos == self.character_target_pos or self.character_shadow_on_follow:
            self.screen.blit(self.character_shadow, self.character_shadow_pos)
        self.screen.blit(character_surf, character_surf.get_rect(center=self.character_pos))
        
        # temp_rect = pg.Rect(300, 360, 240, 360)
        # pg.draw.rect(self.screen, (255, 255, 255), temp_rect)

        # Status Bar
        if not self.character_statusBar_hide: self.character_statusBar.draw(self.screen)
        
        # Draw Menu
        self.menu.draw(self.screen)
        
    def render_indicators(self, sep_y:int = 775, sep_wide:int = 4):
        '''render auxiliary lines'''
        # cards white mask and card high light
        line_y, line_wide = sep_y, sep_wide
        sep_line = pg.Surface((1920, line_wide), pg.SRCALPHA)
        sep_line.fill((232, 232, 232, 100))
        
        sep_mask = pg.Surface((1920, 1080 - line_y - line_wide), pg.SRCALPHA)
        sep_mask.fill((232, 232, 232, 20))
        
        self.screen.blit(sep_line, (0, line_y))
        self.screen.blit(sep_mask, (0, line_y + line_wide))
