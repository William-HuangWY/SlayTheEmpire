from GameUtils import pg, pd, repeat
from GameUtils import UI, Character, EnemyParty, Deck
from GameUtils import ParticleSystem
from GameUtils import outline_surface
from GameUtils import randint, choices

class BattleScene:
    def __init__(self, screen: pg.surface, eventSystem, paths, menu, settype: tuple[int, int, int]):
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

        # Battle Status Icons
        self.battleIcons = []
        battleIcons = pg.image.load(self.paths['BattleIcons']).convert_alpha()
        battleIcon_sz = (40, 45)
        for row in range(battleIcons.get_size()[1] // battleIcon_sz[1]):
            for col in range(battleIcons.get_size()[0] // battleIcon_sz[0]):
                self.battleIcons.append(battleIcons.subsurface((col * battleIcon_sz[0], row * battleIcon_sz[1], battleIcon_sz[0], battleIcon_sz[1])))

        # Character
        self.character_index = 1
        self.character = Character(index=self.character_index, position=(440, 562), status=[],
                                   src_paths=self.paths, icons={'shield_icon': self.battleIcons[0],},
                                   particleSystem=self.particleSys, eventSystem=self.eventSys)
        
        # Enemy
        self.enemy_party = EnemyParty(source_path=self.paths['Monsters'])
        self.enemy_party.set_enemy(index=0, position_index=0, particleSystem=self.particleSys, eventSystem=self.eventSys)
        self.enemy_party.set_enemy(index=0, position_index=2, particleSystem=self.particleSys, eventSystem=self.eventSys)
        self.enemy_party.set_enemy(index=1, position_index=1, particleSystem=self.particleSys, eventSystem=self.eventSys)
        
        # Deck
        self.deck = Deck(self.paths[f'Deck{self.character_index}'], self.paths[f'Deck{self.character_index}_Icons'], self.character_index,
                         indicator_cursors=(self.battleIcons[1], self.battleIcons[2]), indicator_nodes=(self.battleIcons[3], self.battleIcons[4]),
                         cards=None, eventSystem=self.eventSys)
        
        # User Button Icons
        def particleFountain_effect(shft=0):
            if shft != 0 and randint(0, 1):
                for pos_shft in [[21, 42], [34, 44], [44, 46], [56, 48], [65, 51],]:
                    self.particleSys.create({
                        'type': 'square',
                        'position': (1820 + pos_shft[0] + randint(-4, 4), 800 + pos_shft[1] + randint(-4, 4)),
                        'position_shift_rate': (randint(-15, 20), randint(-40, 50)),
                        'lifeTime': 1, 'color': choices([(24, 24, 24, 200), (102, 36, 42, 200)])[0],
                        'alpha_shift_rate': randint(-160, -80), 'width': randint(4, 8), 'width_shift_rate': -8,
                        })
        def outline_effect(shft=0, base_image=None, pos=None, color=(245, 245, 255, 200)):
            if shft != 0 and base_image != None and pos != None:
                self.screen.blit(outline_surface(base_image, color), pos)
        def none_effect(shft=0):
            pass

        self.buttons = []
        self.buttons_show = {
            0: True, # exhaustCardIcon
            1: True, # energeStones
            2: True, # cardPile
            3: True, # discardPile
            4: False, # forwardButton
        }
        exhaustCardIcon = pg.image.load(self.paths['ExhaustCardIcon']).convert_alpha()
        self.buttons.append(UI.Icon(icon=exhaustCardIcon, attr=dict(), func=None, args=None, eventSystem=self.eventSys,
                                    place=(1820 + exhaustCardIcon.get_size()[0] // 2, 800 + exhaustCardIcon.get_size()[1] // 2)))
        self.buttons[0].play_effect = particleFountain_effect # Add: Gray(OuterCircle) + Light Blue(Number)
        
        energeStones, energe_stones = list(), pg.image.load(self.paths['EnergeStones']).convert_alpha()
        energe_stones_sz = (energe_stones.get_size()[0] // 4, energe_stones.get_size()[1] // 1)
        for i in range(4): energeStones.append(energe_stones.subsurface((energe_stones_sz[0] * i, 0, energe_stones_sz[0], energe_stones_sz[1])))
        self.buttons.append(UI.Icon(icon=energeStones[self.character_index - 1], func=None, eventSystem=self.eventSys,
                                    # attr={'outline_surf': outline_surface(energeStones[self.character_index - 1], (245, 245, 255, 200))},
                                    place=(30 + energe_stones_sz[0] // 2, 795 + energe_stones_sz[1] // 2)))
        self.buttons[1].play_effect = none_effect
        
        self.card_pile, card_piles = list(), pg.image.load(self.paths['CardPiles']).convert_alpha()
        card_pile_sz = (card_piles.get_size()[0] // 4, card_piles.get_size()[1] // 1)
        for i in range(4): self.card_pile.append(card_piles.subsurface((card_pile_sz[0] * i, 0, card_pile_sz[0], card_pile_sz[1])))
        self.buttons.append(UI.Icon(icon=self.card_pile[self.character_index - 1], attr=dict(), func=None, eventSystem=self.eventSys,
                                    place=(30 + card_pile_sz[0] // 2, 885 + card_pile_sz[1] // 2)))
        self.buttons[2].play_effect = lambda **kwargs: outline_effect(shft=kwargs.get('shft', 0), base_image=self.card_pile[self.character_index - 1], pos=(30, 885))
        
        self.discard_pile, discard_piles = list(), pg.image.load(self.paths['DiscardPiles']).convert_alpha()
        discard_pile_sz = (discard_piles.get_size()[0] // 4, discard_piles.get_size()[1] // 1)
        for i in range(4): self.discard_pile.append(discard_piles.subsurface((discard_pile_sz[0] * i, 0, discard_pile_sz[0], discard_pile_sz[1])))
        self.buttons.append(UI.Icon(icon=self.discard_pile[self.character_index - 1], attr=dict(), func=None, eventSystem=self.eventSys,
                                    place=(1710 + discard_pile_sz[0] // 2, 915 + discard_pile_sz[1] // 2)))
        self.buttons[3].play_effect = lambda **kwargs: outline_effect(shft=kwargs.get('shft', 0), base_image=self.discard_pile[self.character_index - 1], pos=(1710, 915))
        
        forward_button = pg.image.load(self.paths['ForwardButton']).convert_alpha()
        self.buttons.append(UI.Icon(icon=forward_button, attr=dict(), func=self.next_room, eventSystem=self.eventSys, place=(1600, 520)))
        self.buttons[4].play_effect = lambda **kwargs: outline_effect(shft=kwargs.get('shft', 0), base_image=forward_button, pos=(1460, 475), color=(245, 245, 116, 200))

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
        self.eventSys.register_event_handler('BattleScene_ShakeScreen', self.trigger_screen_shake)
    
    def screen_shake(self, amplitude: int, intensity: int, init_way:int = 1):
        for _ in range(0, 3):
            for x_shft in range(0, amplitude, intensity):
                yield x_shft * init_way, randint(-1, 1)
            for x_shft in range(amplitude, 0, intensity):
                yield x_shft * init_way, randint(-1, 1)
            init_way *= -1
        while True: yield 0, 0
   
    def trigger_screen_shake(self, kwargs: dict):
        self.bg_shft = self.screen_shake(20, 5)
        
    def handle_effect(self, userInput, deltaTime):
        
        match self.now_level:
            case 0: pass
            case 1: # Flying bat animation
                if 1 not in self.sprite_attr: self.sprite_attr[1] = [0.0, 1, 255] # time_elpase, transparency
                if self.sprite[2] == [800, 320]: # stay at init position
                    if (userInput[0] == 1 and ((userInput[1][0] - 825) ** 2 + (userInput[1][1] - 345) ** 2) ** 0.5 <= 20) \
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
                            self.particleSys.create_background({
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
    
    def next_room(self):
        self.eventSys.trigger_event('MapScene_Return')

    def build(self, userInput, deltaTime):
        '''Build all''' 
        # Transparency & DeltaTime sharing
        self.alpha -= deltaTime * 300
        self.alpha = self.alpha if self.alpha >= 0 else 0 
        self.menu.set_deltatime(deltaTime)
        self.enemy_party.set_deltatime(deltaTime)
        self.particleSys.set_deltatime(deltaTime)
        
        # Handle Input
        # if userInput[0] == 1:
        #     center, length, way = (1000, 600), 240, 1 if randint(0, 1) else -1
        #     if userInput[1][0] >= 960: self.eventSys.trigger_event('character_action', type='ultimate', dest=userInput[1])
        #     else: self.eventSys.trigger_event('character_action', type='single', motion_dist=100,
        #                                       effect_pos1=(center[0] - (way * length // 2), center[1] + randint(0, length * 3 // 4)),
        #                                       effect_pos2=(center[0] + (way * length // 2), center[1] - randint(0, length * 3 // 4)))
        if userInput[0] == 1 and userInput[1][1] > self.menu.ht:
            # if self.character.alive and not self.character.on_die:
            #     self.eventSys.trigger_event('character_action', type='damaged', damage_value=10)
            # self.eventSys.trigger_event('character_action', type='party', pos=self.enemy_party.get_enemy_pos('pos'))
            # self.eventSys.trigger_event('enemy_0_action', type='single', times=2)
            # self.eventSys.trigger_event('enemy_0_action', type='damaged', damage_value=10)
            #'''
            for _ in range(randint(10, 20)):
                self.particleSys.create({
                    'type': 'circle',
                    'position': (userInput[1][0], userInput[1][1]),
                    'position_shift_rate': (randint(-20, 20), randint(-20, 20)),
                    'lifeTime': 3,
                    'color': (224, 224, 224, 224),
                    'alpha_shift_rate': randint(-200, -100),
                    'radius': randint(4, 8),
                    'radius_shift_rate': -15,
                    })
            #'''
            '''
            for _ in range(randint(10, 20)):
                self.particleSys.create({
                    'type': 'square',
                    'position': (userInput[1][0], userInput[1][1]),
                    'position_shift_rate': (randint(-50, 50), randint(-50, 50)),
                    'lifeTime': 4,
                    'color': (255, 255, 255, 255),
                    'alpha_shift_rate': randint(-100, -20),
                    'width': randint(6, 10),
                    'width_shift_rate': -15,
                    })
            '''

        # Scene Effect
        self.handle_effect(userInput, deltaTime)

        # Render Scene Units
        character_on_animate, character_on_die = self.character.handle_sprite_index(deltaTime) # handle character sprite index
        if character_on_animate: userInput = (-1, None) # release cursor focus
        self.render(character_on_die)
        
        # Build Deck
        on_drag = self.deck.build(self.screen, {e_id : enemy.on_focus for e_id, enemy in self.enemy_party.enemies.items()}, userInput, deltaTime)
        # if on_drag: self.render_indicators()

        # Render Particle
        self.particleSys.handle_particle(self.screen)
        
        # Overlay
        self.overlay.fill((0, 0, 0, self.alpha))
        self.screen.blit(self.overlay, (0, 0))
        
        return True

    def render(self, red_ovelay:bool = False):
        '''render all units'''
        self.screen.fill((0, 0, 0, 255))
        self.screen.blit(self.bg, next(self.bg_shft))
        self.screen.blit(self.sprite[0][int(self.sprite[1])], self.sprite[2])
        self.particleSys.handle_background_particle(self.screen)
        
        # Character & Enemy
        self.enemy_party.render(self.screen)
        if red_ovelay: self.screen.fill((165, 40, 40)) # red overlay
        self.character.draw(self.screen)
        
        # Buttons
        for btn in self.buttons:
            if not self.buttons_show[self.buttons.index(btn)]: continue
            btn.draw(self.screen, state='enable')
            
        # temp_rect = pg.Rect(800, 400, 480, 480)
        # pg.draw.rect(self.screen, (255, 255, 255), temp_rect)
        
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

    def destroy(self):
        self.eventSys.cancel_event_handler(event_type='BattleScene_ShakeScreen')
        self.character.clear_usage()
        self.enemy_party.clear_usage()
        del self.particleSys
        pass
