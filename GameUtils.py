import gc
import pygame as pg
import pandas as pd
from typing import Callable
from itertools import repeat
from math import pi
from math import radians, sin, cos, hypot, atan2, degrees
from random import randint, choices, uniform, shuffle

def draw_dashed_line(screen: pg.surface, p1: tuple[float, float], p2: tuple[float, float],
                     color:tuple[int, int, int] = (72, 72, 72),
                     dash_length:int = 10, gap_length:int = 10, thickness:int = 1,
                     moving:bool = False, deltaTime:float = 0, speed:float = 30, offset:float = 0):
    x, y = p1
    dx, dy = p2[0] - x, p2[1] - y
    d = hypot(dx, dy)
    norm_dx, norm_dy = dx / d, dy / d
    if d == 0: return offset    
    elif moving: offset = (offset + speed * deltaTime) % (dash_length + gap_length)
    
    curr_x, curr_y = x + norm_dx * offset, y + norm_dy * offset
    while True:
        end_x, end_y = curr_x + norm_dx * dash_length, curr_y + norm_dy * dash_length
        if hypot(end_x - x, end_y - y) > d: break
        pg.draw.line(screen, color, (curr_x, curr_y), (end_x, end_y), width=thickness)
        curr_x, curr_y = end_x + norm_dx * gap_length, end_y + norm_dy * gap_length
        if hypot(curr_x - x, curr_y - y) > d: break
    
    return offset

def outline_surface(surface: pg.Surface, color: tuple, fill:bool = False, only_outline:bool = True, width:int = 4):
    '''Target on opaque pixels of the surface'''
    sz_x, sz_y = surface.get_size()
    surf = pg.Surface((sz_x, sz_y), pg.SRCALPHA) if only_outline else surface.copy()
    mask = pg.mask.from_surface(surface, 0)
    
    if fill:
        for x in range(surface.get_width()):
            for y in range(surface.get_height()):
                if mask.get_at((x, y)):
                    surf.set_at((x, y), color)
    else:
        for pos in mask.outline():
            x_way, y_way = 1 if pos[0] >= sz_x // 2 else -1, 1 if pos[1] >= sz_y // 2 else -1
            for x_shft in range(0, width * x_way, x_way):
                for y_shft in range(0, width * y_way, y_way):
                    surf.set_at((pos[0] + x_shft, pos[1] + y_shft), color)
    return surf

def ellipse_outline_points(x_axis: int, y_axis: int): # Semi-horizontal axis, Semi-vertical axis
    '''Return outline pixel positions of an ellipse'''
    temp_surf = pg.Surface((x_axis * 2, y_axis * 2), pg.SRCALPHA)
    pg.draw.ellipse(temp_surf, (255, 255, 255), temp_surf.get_rect())
    return pg.mask.from_surface(temp_surf, 0).outline()

class Parameters:
    def __init__(self) -> None:
        self.deck = {
            1: {
                'src_dim': (1, 4),
                'init': [0] * 5 + [1] * 5 + [2] * 1, # initial deck
                0: {
                        'rarity': 0,
                        '-': self.pack_card_info(name='Slash', tp='single-enemy', cost=(1, 0), available=(False, True, True, True), attack=(0, 4)),
                        '+': self.pack_card_info(name='Slash', tp='single-enemy', cost=(1, 0), available=(False, True, True, True), attack=(0, 6)),
                },
                1: {
                        'rarity': 0,
                        '-': self.pack_card_info(name='Buckler', tp='single-self', cost=(1, 0), available=(True, False, False, False), defence=(6, 0)),
                        '+': self.pack_card_info(name='Buckler', tp='single-self', cost=(1, 0), available=(True, False, False, False), defence=(9, 0)),
                },
                2: {
                        'rarity': 0,
                        '-': self.pack_card_info(name='Pray', tp='single-self', cost=(1, 1), available=(True, False, False, False), buff=[['cure-1', ], list()]),
                        '+': self.pack_card_info(name='Pray', tp='single-self', cost=(1, 1), available=(True, False, False, False), buff=[['cure-2', ], list()]),
                },
            },
            2: {
                'src_dim': (0, 0),
            },
            3: {
                'src_dim': (0, 0),
            },
            4: {
                'src_dim': (0, 0),
            },
        }
        
    def pack_card_info(self, name: str, tp: str, cost: tuple[int, int], available:tuple[bool, bool, bool, bool],
                       buff:tuple[list, list] = None, debuff:tuple[list, list] = None, # Default List parameter only one instance Warnning! Change to None.
                       attack:tuple[int, int] = (0, 0), defence:tuple[int, int] = (0, 0), guardable:bool = True):
        return { 'name': name, 'type': tp, 'cost': cost, 'available': available, 'attack': attack, 'defence': defence, 
                'guardable': guardable, 'buff': buff if buff is not None else tuple([[], []]), 'debuff': debuff if debuff is not None else tuple([[], []]) }

class UI:
    def __init__(self) -> None:
        pass

    class Text:
        def __init__(self, text: str, place: tuple[float, float],
                     size: tuple[float, float],
                     bg:tuple[int, int, int] = (-1, -1, -1),
                     fg:tuple[int, int, int] = (255, 255, 255),
                     padx:int = 0, eventSystem=None) -> None:
            self.eventSys = eventSystem
            self.text = text
            self.fg = fg
            self.bg = bg
            if bg == (-1, -1, -1): self.bg = None
            self.padx = padx
            self.len_rects = len(text)
            self.rect_wd = size[0] / len(text)
            self.rect_ht = size[1]
            self.rect_pos = [(place[0] + i * (self.rect_wd + padx), place[1]) for i in range(self.len_rects)]
            self.pix_wd, self.pix_ht = self.rect_wd / 5, self.rect_ht / 7 # pixel size
            
            self.alloc = {
                'A': [[0, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 1, 1, 1, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1]],
                
                'B': [[1, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 1, 1, 1, 0]],
                
                'C': [[0, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 1],
                      [0, 1, 1, 1, 0]],
                
                'D': [[1, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 1, 1, 1, 0]],
                
                'E': [[1, 1, 1, 1, 1],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 1, 1, 1, 0],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 1, 1, 1, 1]],
                
                'F': [[1, 1, 1, 1, 1],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 1, 1, 1, 0],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0]],
                
                'G': [[0, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 1, 1],
                      [1, 0, 0, 0, 1],
                      [0, 1, 1, 1, 0]],

                'H': [[1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 1, 1, 1, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1]],

                'I': [[1, 1, 1, 1, 1],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [1, 1, 1, 1, 1]],

                'J': [[0, 0, 0, 0, 1],
                      [0, 0, 0, 0, 1],
                      [0, 0, 0, 0, 1],
                      [0, 0, 0, 0, 1],
                      [0, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [0, 1, 1, 1, 0]],
                
                'K': [[1, 0, 0, 0, 1],
                      [1, 0, 0, 1, 0],
                      [1, 0, 1, 0, 0],
                      [1, 1, 0, 0, 0],
                      [1, 0, 1, 0, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 0, 1]],
                
                'L': [[1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 1, 1, 1, 1]],
                
                'M': [[1, 0, 0, 0, 1],
                      [1, 1, 0, 1, 1],
                      [1, 0, 1, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1]],
                
                'N': [[1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 1, 0, 0, 1],
                      [1, 0, 1, 0, 1],
                      [1, 0, 0, 1, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1]],
                                                         
                'O': [[0, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [0, 1, 1, 1, 0]],
                
                'P': [[1, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 1, 1, 1, 0],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0]],
                
                'Q': [[0, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 1, 0, 1],
                      [1, 0, 0, 1, 1],
                      [0, 1, 1, 1, 1]],

                'R': [[1, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1]],
                
                'S': [[0, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 0],
                      [0, 1, 1, 1, 0],
                      [0, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [0, 1, 1, 1, 0]],
                
                'T': [[1, 1, 1, 1, 1],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0]],
                
                'U': [[1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [0, 1, 1, 1, 0]],
                
                'V': [[1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [0, 1, 0, 1, 0],
                      [0, 0, 1, 0, 0]],
                
                'W': [[1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 1, 0, 1],
                      [1, 1, 0, 1, 1],
                      [1, 0, 0, 0, 1]],
                
                'X': [[1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [0, 1, 0, 1, 0],
                      [0, 0, 1, 0, 0],
                      [0, 1, 0, 1, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1]],
                
                'Y': [[1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [0, 1, 0, 1, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0]],
                
                'Z': [[1, 1, 1, 1, 1],
                      [0, 0, 0, 0, 1],
                      [0, 0, 0, 1, 0],
                      [0, 0, 1, 0, 0],
                      [0, 1, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 1, 1, 1, 1]],
                
                'a': [[0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 1, 1, 0, 0],
                      [0, 0, 0, 1, 0],
                      [0, 1, 1, 1, 0],
                      [1, 0, 0, 1, 0],
                      [0, 1, 1, 1, 0]],
                
                'b': [[0, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 1, 1, 0, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 1, 0],
                      [1, 1, 1, 0, 0]],
                
                'c': [[0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 1, 1, 0, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 1, 0],
                      [0, 1, 1, 0, 0]],
                
                'd': [[0, 0, 0, 0, 0],
                      [0, 0, 0, 1, 0],
                      [0, 0, 0, 1, 0],
                      [0, 1, 1, 1, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 1, 0],
                      [0, 1, 1, 1, 0]],
                
                'e': [[0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 1, 1, 0, 0],
                      [1, 0, 0, 1, 0],
                      [1, 1, 1, 1, 0],
                      [1, 0, 0, 0, 0],
                      [0, 1, 1, 1, 0]],
                
                'f': [[0, 0, 1, 1, 0],
                      [0, 1, 0, 0, 0],
                      [1, 1, 1, 1, 0],
                      [0, 1, 0, 0, 0],
                      [0, 1, 0, 0, 0],
                      [0, 1, 0, 0, 0],
                      [0, 1, 0, 0, 0]],
                
                'g': [[0, 0, 0, 0, 0],
                      [0, 1, 1, 1, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 1, 0],
                      [0, 1, 1, 1, 0],
                      [0, 0, 0, 1, 0],
                      [1, 1, 1, 0, 0]],
                
                'h': [[1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 1, 1, 0, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 1, 0]],
                
                'i': [[0, 0, 1, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0]],
                
                'j': [[0, 0, 0, 0, 0],
                      [0, 0, 0, 1, 0],
                      [0, 0, 0, 1, 0],
                      [0, 0, 0, 1, 0],
                      [0, 0, 0, 1, 0],
                      [1, 0, 0, 1, 0],
                      [0, 1, 1, 0, 0]],
                
                'k': [[0, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 1, 0],
                      [1, 1, 1, 0, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 1, 0]],
                
                'l': [[0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0]],
                
                'm': [[0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [1, 1, 1, 1, 0],
                      [1, 0, 1, 0, 1],
                      [1, 0, 1, 0, 1],
                      [1, 0, 1, 0, 1],
                      [1, 0, 1, 0, 1]],
                
                'n': [[0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [1, 1, 1, 0, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 1, 0]],
                
                'o': [[0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 1, 1, 0, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 1, 0],
                      [0, 1, 1, 0, 0]],
                
                'p': [[0, 0, 0, 0, 0],
                      [1, 1, 1, 0, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 1, 0],
                      [1, 1, 1, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0]],
                
                'q': [[0, 0, 0, 0, 0],
                      [0, 0, 1, 1, 1],
                      [0, 1, 0, 0, 1],
                      [0, 1, 0, 0, 1],
                      [0, 0, 1, 1, 1],
                      [0, 0, 0, 0, 1],
                      [0, 0, 0, 0, 1]],
                
                'r': [[0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 1, 1, 0, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0]],
                
                's': [[0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 1, 1, 1, 0],
                      [1, 0, 0, 0, 0],
                      [0, 1, 1, 0, 0],
                      [0, 0, 0, 1, 0],
                      [1, 1, 1, 0, 0]],
                
                't': [[0, 0, 0, 0, 0],
                      [0, 1, 0, 0, 0],
                      [1, 1, 1, 0, 0],
                      [0, 1, 0, 0, 0],
                      [0, 1, 0, 0, 0],
                      [0, 1, 0, 0, 0],
                      [0, 0, 1, 1, 0]],
                
                'u': [[0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 1, 0],
                      [0, 1, 1, 1, 0]],
                
                'v': [[0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [0, 1, 0, 1, 0],
                      [0, 0, 1, 0, 0]],
                
                'w': [[0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 0, 1, 0, 1],
                      [0, 1, 0, 1, 0]],
                
                'x': [[0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 1, 0],
                      [0, 1, 1, 0, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 1, 0]],
                
                'y': [[0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [1, 0, 0, 1, 0],
                      [1, 0, 0, 1, 0],
                      [0, 1, 1, 1, 0],
                      [0, 0, 0, 1, 0],
                      [1, 1, 1, 0, 0]],
                
                'z': [[0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [1, 1, 1, 1, 0],
                      [0, 0, 1, 0, 0],
                      [0, 1, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 1, 1, 1, 0]],
                
                '1': [[0, 0, 0, 1, 0],
                      [0, 0, 1, 1, 0],
                      [0, 1, 0, 1, 0],
                      [0, 0, 0, 1, 0],
                      [0, 0, 0, 1, 0],
                      [0, 0, 0, 1, 0],
                      [0, 0, 0, 1, 0]],
                
                '2': [[0, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [0, 0, 0, 0, 1],
                      [0, 0, 0, 1, 0],
                      [0, 0, 1, 0, 0],
                      [0, 1, 0, 0, 0],
                      [1, 1, 1, 1, 1]],
                 
                '3': [[0, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [0, 0, 0, 0, 1],
                      [0, 0, 1, 1, 0],
                      [0, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [0, 1, 1, 1, 0]],
                
                '4': [[0, 0, 0, 1, 1],
                      [0, 0, 1, 0, 1],
                      [0, 1, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [1, 1, 1, 1, 1],
                      [0, 0, 0, 0, 1],
                      [0, 0, 0, 0, 1]],
                
                '5': [[1, 1, 1, 1, 1],
                      [1, 0, 0, 0, 0],
                      [1, 0, 0, 0, 0],
                      [1, 1, 1, 1, 0],
                      [0, 0, 0, 0, 1],
                      [0, 0, 0, 0, 1],
                      [1, 1, 1, 1, 0]],                     

                '6': [[0, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 0],
                      [1, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [0, 1, 1, 1, 0]],
                
                '7': [[1, 1, 1, 1, 1],
                      [0, 0, 0, 0, 1],
                      [0, 0, 0, 0, 1],
                      [0, 0, 0, 1, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0]],
                
                '8': [[0, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [0, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [0, 1, 1, 1, 0]],
                
                '9': [[0, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [0, 1, 1, 1, 1],
                      [0, 0, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [0, 1, 1, 1, 0]],
                
                '0': [[0, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [1, 0, 0, 1, 1],
                      [1, 0, 1, 0, 1],
                      [1, 1, 0, 0, 1],
                      [1, 0, 0, 0, 1],
                      [0, 1, 1, 1, 0]],
                
                '+': [[0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 1, 1, 1, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0]],
                
                '-': [[0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 1, 1, 1, 0],
                      [0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0]],  

                '?': [[0, 1, 1, 1, 0],
                      [1, 0, 0, 0, 1],
                      [0, 0, 0, 0, 1],
                      [0, 0, 0, 1, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 0, 1, 0, 0]],
                
                '!': [[0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 0, 1, 0, 0]],
                
                '/': [[0, 0, 0, 0, 1],
                      [0, 0, 0, 1, 0],
                      [0, 0, 0, 1, 0],
                      [0, 0, 1, 0, 0],
                      [0, 1, 0, 0, 0],
                      [0, 1, 0, 0, 0],
                      [1, 0, 0, 0, 0]],
                
                '%': [[0, 0, 0, 0, 0],
                      [1, 1, 0, 0, 1],
                      [1, 1, 0, 1, 0],
                      [0, 0, 1, 0, 0],
                      [0, 1, 0, 1, 1],
                      [1, 0, 0, 1, 1],
                      [0, 0, 0, 0, 0]],
                
                ':': [[0, 0, 0, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 0, 0, 0]],
                
                '.': [[0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 0, 1, 0, 0]],
                
                '♥': [[0, 0, 0, 0, 0],
                      [0, 1, 0, 1, 0],
                      [1, 1, 1, 1, 1],
                      [1, 1, 1, 1, 1],
                      [0, 1, 1, 1, 0],
                      [0, 0, 1, 0, 0],
                      [0, 0, 0, 0, 0]],
                
                ' ': [[0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0],
                      [0, 0, 0, 0, 0]],
                            
                'NULL': [[1, 1, 1, 1, 1],
                         [0, 0, 0, 0, 0],
                         [1, 1, 1, 1, 1],
                         [0, 0, 0, 0, 0],
                         [1, 1, 1, 1, 1],
                         [0, 0, 0, 0, 0],
                         [1, 1, 1, 1, 1]],
            }
            self.build_rects()

        def build_rects(self):
            rects = dict()
            
            for i in range(self.len_rects):
                base_x, base_y = self.rect_pos[i]
                rects[i] = dict()
                rects[i]['bg'] = pg.Rect((base_x, base_y), (self.rect_wd + self.padx, self.rect_ht)) # background rect
                
                for row in range(7): # each pix
                    for col in range(5):
                        dx, dy = base_x + self.pix_wd * col, base_y + self.pix_ht * row
                        rects[i][f'{row}:{col}'] = pg.Rect((dx, dy), (self.pix_wd, self.pix_ht))
                        
            self.rects = rects

        def draw(self, screen: pg.surface):
            for i in range(self.len_rects):
                char = self.text[i]
                alloc = self.alloc["NULL"] if char not in self.alloc else self.alloc[char]
                
                if self.bg is not None: pg.draw.rect(screen, self.bg, self.rects[i]['bg'])
                for row in range(7): # each pix
                    for col in range(5):
                        if alloc[row][col]: pg.draw.rect(screen, self.fg, self.rects[i][f'{row}:{col}'])
                        elif self.bg is not None: pg.draw.rect(screen, self.bg, self.rects[i][f'{row}:{col}'])

    class Button:
        def __init__(self, text: str, place: tuple[float, float],
                     size: tuple[float, float],
                     bg:tuple[int, int, int] = (0, 0, 0),
                     fg:tuple[int, int, int] = (255, 255, 255),
                     shade: tuple[int, int, int] = (48, 48, 48),
                     highlight_fg:tuple[int, int, int] = (0, 128, 255),
                     highlight_bg:tuple[int, int, int] = (196, 196, 196),
                     hide_fg:tuple[int, int, int] = (172, 172, 172),
                     hide_bg:tuple[int, int, int] = (134, 114, 114),
                     text_padx:int = 0,
                     func:Callable[..., None] = None,
                     args:tuple = (), eventSystem=None) -> None:
            
            self.eventSys = eventSystem
            self.text = text
            self.place = place
            self.size = size
            self.fg = fg
            self.bg = bg
            self.text_padx = text_padx
            self.high_fg = highlight_fg
            self.high_bg = highlight_bg
            self.low_fg = hide_fg
            self.low_bg = hide_bg
            self.shade = shade
            
            self.pressed = False
            self.func = func
            self.args = args
            self.build_rects()
        
        def build_rects(self):
            dx, dy = self.place
            wd, ht = self.size
            padx, pady = wd / 25, ht / 25
            rects = list()
            rects.append(pg.Rect(self.place, (wd, ht))) # 0: shade
            rects.append(pg.Rect((dx + padx, dy + pady), (wd - 2 * padx, ht - 5 * pady))) # 1: outline
            rects.append(pg.Rect((dx + 2 * padx, dy + 2 * pady), (wd - 4 * padx, ht - 7 * pady))) # 2: text cover
            rects.append(UI.Text(self.text, (dx + 3 * padx, dy + 3 * pady), (wd - 6 * padx, ht - 9 * pady),
                                 self.bg, self.fg, self.text_padx, self.eventSys)) # -1: inner text
            self.rects = rects

        def on_click(self):
            if self.func is not None:
                  if self.args is not None: self.func(*self.args)
                  else: self.func()

        def draw(self, screen: pg.surface, state:str = 'enable'):
            match state:
                  case 'enable':
                        collid = self.rects[1].collidepoint(pg.mouse.get_pos())
                        pressed = pg.mouse.get_pressed()[0]
                        c_fg, c_bg = self.fg, self.bg
                        if collid: c_fg, c_bg = self.high_fg, self.high_bg
                        if self.pressed and not pressed and collid: self.on_click()
                        self.pressed = pressed
                        pg.draw.rect(screen, self.shade, self.rects[0]) # 0: shade
                        pg.draw.rect(screen, c_fg, self.rects[1]) # 1: outline
                        pg.draw.rect(screen, c_bg, self.rects[2]) # 2: text cover
                        self.rects[-1].fg, self.rects[-1].bg = c_fg, c_bg
                        self.rects[-1].draw(screen)# -1: inner text
                  case 'readonly': # (no highlight、not clickable)
                        pg.draw.rect(screen, self.shade, self.rects[0]) # 0: shade
                        pg.draw.rect(screen, self.fg, self.rects[1]) # 1: outline
                        pg.draw.rect(screen, self.bg, self.rects[2]) # 2: text cover
                        self.rects[-1].draw(screen)# -1: inner text
                  case 'disable': # (dim、not clickable)
                        pg.draw.rect(screen, self.shade, self.rects[0]) # 0: shade
                        pg.draw.rect(screen, self.low_fg, self.rects[1]) # 1: outline
                        pg.draw.rect(screen, self.low_bg, self.rects[2]) # 2: text cover
                        self.rects[-1].fg, self.rects[-1].bg = self.low_fg, self.low_bg
                        self.rects[-1].draw(screen)# -1: inner text

    class Icon:
        def __init__(self, icon: pg.surface, place: tuple[float, float], attr:dict = dict(),
                     func:Callable[..., None] = None, args:tuple = (), eventSystem=None):
            self.eventSys = eventSystem
            self.icon = icon
            self.icon_ = self.icon
            self.icon_sz = self.icon.get_size()
            self.place = place
            self.place_ = (place[0] + float(0 if 'shift_x' not in attr else attr['shift_x']),
                          place[1] + float(0 if 'shift_y' not in attr else attr['shift_y']))
            self.attr = attr
            self.set_deltatime(0)
            
            self.pressed = False
            self.icon_scale = [uniform(1.2, 0.95), 1]
            
            self.func = func
            self.args = args

        def set_deltatime(self, deltaTime: float):
            self.attr['deltaTime'] = deltaTime

        def on_click(self):
            self.icon_ = self.icon
            if self.func is not None:
                if self.args is not None: self.func(*self.args)
                else: self.func()

        def play_effect(self, difference=0.6, max_scale=[1.35, 0.95], shft=0):
            self.icon_ = pg.transform.scale(self.icon, (self.icon_sz[0] * (self.icon_scale[0] + shft),
                                                        self.icon_sz[1] * (self.icon_scale[0] + shft)))
            self.icon_scale[0] += difference * self.icon_scale[1] * self.attr['deltaTime']
            if self.icon_scale[0] >= max_scale[0]:
                self.icon_scale[0] = max_scale[0]
                self.icon_scale[1] *= -1
            elif self.icon_scale[0] <= max_scale[1]:
                self.icon_scale[0] = max_scale[1]
                self.icon_scale[1] *= -1

        def draw(self, screen: pg.surface, state:str = 'enable', highlightSizeAmplify=1):
            icon_rect = self.icon_.get_rect(center=self.place_)

            match state:
                case 'enable':
                    collid = icon_rect.collidepoint(pg.mouse.get_pos())
                    pressed = pg.mouse.get_pressed()[0]
                    if collid: self.play_effect(shft=highlightSizeAmplify)
                    else:  self.play_effect()
                    if self.pressed and not pressed and collid: self.on_click()
                    self.pressed = pressed
                case 'disable': 
                    pass

            icon_sz = self.icon_.get_size()
            screen.blit(self.icon_, (self.place_[0] - icon_sz[0] // 2, self.place_[1] - icon_sz[1] // 2))

    class Menu:
        def __init__(self, bg_path: str, icon_path: str, icon_slice: tuple[float, float], attr:dict = dict(), eventSystem=None) -> None:
            self.eventSys = eventSystem
            self.bg = pg.image.load(bg_path).convert_alpha()
            self.wd, self.ht = self.bg.get_size()
            self.pos = (0, 0)
            self.attr = attr
            self.curr_scene = 'Initial'
            self.set_deltatime(0)
            
            # Icons
            icons = pg.image.load(icon_path).convert_alpha() # (30*30)*N
            self.icons, scale = [], 1.75
            icons_wd, icons_ht = icons.get_size()
            icon_sz = (icons_wd // icon_slice[0], icons_ht // icon_slice[1])
            
            for row in range(icon_slice[1]): # Crop Surface
                  for col in range(icon_slice[0]):
                        top_left_x = col * icon_sz[0]
                        top_left_y = row * icon_sz[1]
                        block_surface = icons.subsurface((top_left_x, top_left_y, icon_sz[0], icon_sz[1]))
                        block_surface = pg.transform.scale(block_surface, (icon_sz[0] * scale, icon_sz[1] * scale))
                        self.icons.append(block_surface)
            
            self.rects = []
            self.build_rects()

        def build_rects(self):
            def rotation_effect(shft=0):
                if 'angle' not in setting_icon.attr: setting_icon.attr['angle'] = 0
                if shft == 0: setting_icon.attr['angle'] = 0
                else: setting_icon.attr['angle'] += 85 * self.attr['deltaTime']
                setting_icon.attr['angle'] = setting_icon.attr['angle'] % 360
                
                setting_icon.icon_ = pg.transform.scale(setting_icon.icon, (setting_icon.icon_sz[0] * (1 + shft),
                                                                            setting_icon.icon_sz[1] * (1 + shft)))
                setting_icon.icon_ = pg.transform.rotate(setting_icon.icon_, setting_icon.attr['angle'])
            def sway_effect(shft=0, speed = 5, max_sway = 15):
                if 'sway_time' not in map_icon.attr: map_icon.attr['sway_time'] = 0
                if 'sway_angle' not in map_icon.attr: map_icon.attr['sway_angle'] = 0
                if shft == 0: map_icon.attr['sway_time'] = map_icon.attr['sway_angle'] = 0
                else:
                    map_icon.attr['sway_time'] += speed * self.attr['deltaTime']
                    map_icon.attr['sway_angle'] = max_sway * sin(map_icon.attr['sway_time'])
                
                map_icon.icon_ = pg.transform.rotate(map_icon.icon, map_icon.attr['sway_angle'])

            setting_icon = UI.Icon(self.icons[0], (1845, 40), dict(), self.pop_setting_window, None, self.eventSys)
            setting_icon.play_effect = rotation_effect
            self.rects.append(setting_icon)
            
            map_icon = UI.Icon(self.icons[1], (1770, 36), dict(), self.view_map, None, self.eventSys)
            map_icon.play_effect = sway_effect
            self.rects.append(map_icon)

        def pop_setting_window(self):
            self.eventSys.trigger_event('call_setting', typeset=1)

        def view_map(self):
            if self.curr_scene == 'MapScene': return
            self.eventSys.trigger_event('MapScene_See')

        def set_deltatime(self, deltaTime: float):
            self.attr['deltaTime'] = deltaTime
        
        def draw(self, screen: pg.surface):
            screen.blit(self.bg, self.pos)
            
            for rect in self.rects: rect.draw(screen, highlightSizeAmplify=0.05)


class StatusBar:
    def __init__(self, health:list[int, int], master_size: tuple[int, int], place: tuple[float, float],
                 buff_icons:list = None, shield_icon:pg.surface = None, colors:dict = dict(), is_character:bool = False) -> None:
        self.place = place
        self.sz = master_size
        self.line_width = 3
        self.padx, self.pady = 40, 10
        
        self.uniq_rects = []
        self.surf = pg.Surface((master_size[0], master_size[1] + self.line_width * 2), pg.SRCALPHA)
        self.shield_icon = shield_icon
        self.buff_icons = buff_icons if buff_icons is not None else []
        
        self.bg_color = colors.get('bg_color', (24, 26, 35))
        self.outline_color = [colors.get('line_color', (165, 175, 185)), colors.get('shield_color', (56, 74, 74))]
        self.health_color = [colors.get('health_color', (118, 24, 31)), colors.get('health_with_shield_color', (0, 26, 35))]
        self.uniq_color = colors.get('uniq_color',  (51, 51, 153))
        
        self.is_character = is_character
        self.health_point, self.max_health = None, health[1]
        self.shield_point = None
        self.uniq_point = None
        
        self.status = {
            'attack_bias': 0, 'attack_scaling': 1,
            'defence_bias': 0, 'defence_scaling': 1,
            'debuff': [], 'buff': [],
        }
        
        # Draw rects on surface
        self.update_surface(health[0], 0, 4)
    
    def get_status(self, kw:str = None):
        if kw is not None: return self.status[kw]
        else: return self.status
    
    def update_status(self, kw:str = None, value = None, status:dict = None):
        if kw is not None: self.status[kw] = value
        elif status is not None: self.status = status
        else: pass

    def draw_background(self, b_color: tuple[int, int, int], sz_x: int, sz_y: int, uniq: bool, divide_sz: int = 4):
        pg.draw.rect(self.surf, b_color, pg.Rect((self.line_width, self.line_width), (self.line_width + self.padx, (sz_y * 2) // 3)))
        pg.draw.polygon(self.surf, b_color, [(self.line_width, self.line_width + (sz_y * 2) // 3),
                                           (self.line_width + self.padx, self.line_width + (sz_y * 2) // 3),
                                           (self.line_width + self.padx // 2, self.line_width + sz_y), (self.line_width + self.padx // 2, self.line_width + sz_y)])
        
        rest_length = sz_x - (self.line_width * 4 + self.padx)
        pg.draw.rect(self.surf, b_color, pg.Rect((self.line_width * 2 + self.padx, self.line_width * 3), (rest_length, self.pady)))
        
        if uniq:
            pg.draw.rect(self.surf, b_color, pg.Rect((self.line_width * 2 + self.padx, self.line_width * 4 + self.pady),
                                                   (rest_length / 2 + self.line_width, self.pady * 4 // 5)))

    def draw_rects(self, o_color: tuple[int, int, int], h_color: tuple[int, int, int], sz_x: int, sz_y: int, uniq: bool, divide_sz: int = 4):
        pg.draw.rect(self.surf, o_color, pg.Rect((self.line_width, 0), (self.padx, self.line_width)))
        pg.draw.rect(self.surf, o_color, pg.Rect((0, self.line_width), (self.line_width, (sz_y * 2) // 3)))
        pg.draw.rect(self.surf, o_color, pg.Rect((self.line_width + self.padx, self.line_width), (self.line_width, (sz_y * 2) // 3)))
        pg.draw.polygon(self.surf, o_color, [(0, self.line_width + (sz_y * 2) // 3), (self.line_width, self.line_width + (sz_y * 2) // 3),
                                           (self.line_width + self.padx // 2, self.line_width + sz_y), (self.line_width + self.padx // 2, self.line_width * 2 + sz_y)])
        pg.draw.polygon(self.surf, o_color, [(self.line_width + self.padx - 1, self.line_width + (sz_y * 2) // 3), (self.line_width * 2 + self.padx - 1, self.line_width + (sz_y * 2) // 3),
                                           (self.line_width + self.padx // 2, self.line_width * 2 + sz_y), (self.line_width + self.padx // 2, self.line_width + sz_y)])
        rest_length = sz_x - (self.line_width * 4 + self.padx)
        pg.draw.rect(self.surf, o_color, pg.Rect((0 + self.line_width * 2 + self.padx, self.line_width * 2), (rest_length, self.line_width)))
        pg.draw.rect(self.surf, o_color, pg.Rect((self.line_width * 2 + self.padx, self.line_width * 3 + self.pady), (rest_length, self.line_width)))
        pg.draw.rect(self.surf, o_color, pg.Rect((self.line_width * 2 + self.padx + rest_length, self.line_width * 3), (self.line_width, self.pady)))
        pg.draw.rect(self.surf, h_color, pg.Rect((self.line_width * 2 + self.padx, self.line_width * 3), (rest_length * self.health_point / self.max_health, self.pady)))

        if uniq:
            thicness = self.pady * 4 // 5
            
            for i in range(divide_sz):
                self.uniq_rects.append(pg.Rect((self.line_width * 3 + self.padx + (rest_length / 2) * (i + 1) / divide_sz - rest_length / 2 / divide_sz - (self.line_width if not i else 0),
                                                self.line_width * 4 + self.pady), (round(rest_length / 2 / divide_sz + (self.line_width if not i else 0)), thicness)))
            for i in range(self.uniq_point % (len(self.uniq_rects) + 1)):
                pg.draw.rect(self.surf, self.uniq_color, self.uniq_rects[i])
                 
            for i in range(divide_sz):
                pg.draw.rect(self.surf, o_color, pg.Rect((self.line_width * 3 + self.padx + (rest_length / 2) * (i + 1) / divide_sz,
                                                        self.line_width * 4 + self.pady), (self.line_width, thicness / 2)))
                pg.draw.rect(self.surf, o_color, pg.Rect((self.line_width * 3 + self.padx + (rest_length / 2) * (i + 1) / divide_sz - self.line_width,
                                                        self.line_width * 4 + self.pady + thicness / 2),(self.line_width, thicness / 2)))
            pg.draw.rect(self.surf, o_color, pg.Rect((self.line_width * 2 + self.padx, self.line_width * 4 + self.pady + thicness), (rest_length / 2, self.line_width)))
            
    def draw_icons(self, sz_x: int, sz_y: int, text_mid:tuple[int, int]):
        # Sheild Icon
        if self.shield_icon is not None: self.surf.blit(self.shield_icon, (self.line_width, self.line_width))
        UI.Text(str(self.shield_point), (8, 6), (31, 31), fg=(196, 196, 196)).draw(self.surf)
        
        # Text
        text = f'{self.health_point}/{self.max_health}'; text_sz = (15 * len(text), 16)
        text_mid = (text_mid[0] - text_sz[0] // 2, text_mid[1] - text_sz[1] // 2 - 2)
        text_shad_shft = (-2, 2) if self.is_character else (2, 2)
        UI.Text(text, (text_mid[0] + text_shad_shft[0], text_mid[1] + text_shad_shft[1]), text_sz, fg=(0, 0, 0)).draw(self.surf)
        UI.Text(text, text_mid, text_sz, fg=(255, 255, 255)).draw(self.surf)
        
        # Buff
        for buff in self.buff_icons:
            # ...
            pass
    
    def update_surface(self, hp_pt:int = None, shd_pt:int = None, uniq_pt:int = None):
        hp_pt = hp_pt if hp_pt is not None else self.health_point
        shd_pt = shd_pt if shd_pt is not None else self.shield_point
        uniq_pt = uniq_pt if uniq_pt is not None else self.uniq_point
        self.health_point, self.shield_point, self.uniq_point = hp_pt, shd_pt, uniq_pt
        
        self.surf.fill((0, 0, 0, 0)) # claer last draw
        self.draw_background(self.bg_color, self.sz[0], self.sz[1], self.is_character)
        self.draw_rects(self.outline_color[0 if shd_pt == 0 else 1], self.health_color[0 if shd_pt == 0 else 1], self.sz[0], self.sz[1], self.is_character)
        self.draw_icons(self.sz[0], self.sz[1],text_mid=(self.line_width * 2 + self.padx + (self.sz[0] - (self.line_width * 4 + self.padx)) // 2 - 1,
                                                            self.line_width * 3 + self.pady // 2))
        
    def draw(self, screen: pg.surface):
        screen.blit(self.surf, self.place)


class Deck:
    def __init__(self, deck_path: str, card_icon_path: str, deck_index: int,
                 indicator_cursors: tuple, indicator_nodes: tuple, character_status_check: Callable[..., None],
                 cards:list = None, eventSystem = None) -> None:
        self.cards = []
        
        # Card bg
        self.cards_bgs = []
        card_bgs = pg.image.load(deck_path).convert_alpha()
        card_sz = (card_bgs.get_size()[0] // 3, card_bgs.get_size()[1] // 1)
        for i in range(3): self.cards_bgs.append(card_bgs.subsurface((card_sz[0] * i, 0, card_sz[0], card_sz[1])))
        
        # Card Icon
        self.card_icons = []
        card_icons_dim = Parameters().deck[deck_index]['src_dim'] # (rows, cols)
        card_icons = pg.image.load(card_icon_path).convert_alpha()
        card_icon_sz = (card_icons.get_size()[0] // card_icons_dim[1],  card_icons.get_size()[1] // card_icons_dim[0])
        for row in range(card_icons_dim[0]):
            for col in range(card_icons_dim[1]):
                self.card_icons.append(card_icons.subsurface((col * card_icon_sz[0], row * card_icon_sz[1], card_icon_sz[0], card_icon_sz[1])))
        
        # Indicator
        self.card_outline = outline_surface(self.cards_bgs[0], (255, 205, 50, 120), width=2)
        self.card_outline_shft = (-105, -145)
        self.indicator_cursor, self.indicator_nodes = indicator_cursors, indicator_nodes
        self.reset_indicator_physics()

        # Card Objs
        cards # (all cards' information)
        self.card_index = 0
        self.card_hands = 6
        self.card_hands_bias = 0
        self.card_hands_max = 9
        self.character_status_check = character_status_check

        self.cards = [self.Card(self.cards_bgs[Parameters().deck[1][i]['rarity']],
                                self.card_icons[i], position=(240, 960),
                                card_attr=Parameters().deck[1][i],
                                get_master_status=character_status_check,eventSystem=eventSystem)
                      for i in Parameters().deck[1]['init']]
        shuffle(self.cards)
        self.calulate_card_posx()

    def calulate_card_posx(self, card_padx:int = 150):
         mid_vline = 960
         if (self.card_hands + self.card_hands_bias) % 2 == 0:
             self.card_posx = [mid_vline - card_padx // 2 - i * card_padx for i in range((self.card_hands + self.card_hands_bias) // 2 - 1, 0, -1)] +\
                     [mid_vline - card_padx // 2, mid_vline + card_padx // 2] +\
                     [mid_vline + card_padx // 2 + i * card_padx for i in range(1, (self.card_hands + self.card_hands_bias) // 2)]
         else: self.card_posx = [mid_vline + i * card_padx for i in range(-((self.card_hands + self.card_hands_bias) - 1) // 2, ((self.card_hands + self.card_hands_bias) - 1) // 2 + 1, 1)]
         
         temp_index = 0
         for card in self.cards[self.card_index : self.card_index + (self.card_hands + self.card_hands_bias)]:
              card.set_base(pos=(self.card_posx[temp_index], 960))
              temp_index += 1

    def reset_indicator_physics(self, last_mouse_x:int = 0):
        self.cursor_angle, self.cursor_max_angle = 0, 35
        self.cursor_last_x = last_mouse_x
        self.cursor_offset = (0, -22.5)
        self.cursor_physics = {
            'shift_amp': 0.6,
            'angle_velocity': 0,
            'damping': 0.98,
        }
    
    def update_indicator_physics(self, position: tuple, deltaTime):
        target_angle = max(-self.cursor_max_angle, min(self.cursor_max_angle, (position[0] - self.cursor_last_x) * self.cursor_physics['shift_amp']))
        self.cursor_physics['angle_velocity'] = (self.cursor_physics['angle_velocity'] - deltaTime * sin(radians(self.cursor_angle)) + (target_angle - self.cursor_angle) * deltaTime) * self.cursor_physics['damping']
        self.cursor_angle = max(-self.cursor_max_angle, min(self.cursor_max_angle, self.cursor_angle + self.cursor_physics['angle_velocity']))
        self.cursor_last_x = position[0]

    def draw_pointing_indicator(self, screen: pg.surface, p0: tuple[int, int], p3: tuple[int, int], node_type: int,
                                weight: float = 0.4, shift: float = 280, num_points:int = 61, node_gap:int = 3):
        p1 = (p0[0] + (p3[0] - p0[0]) * weight, p0[1] + (p3[1] - p0[1]) * weight + shift)
        p2 = (p3[0] - (p3[0] - p0[0]) * weight, p3[1] + shift)
        for t in range(0, num_points + 1, node_gap):
            t /= num_points
            pt = ((1-t)**3 * p0[0] + 3 * (1-t)**2 * t * p1[0] + 3 * (1-t) * t**2 * p2[0] + t**3 * p3[0],
                  (1-t)**3 * p0[1] + 3 * (1-t)**2 * t * p1[1] + 3 * (1-t) * t**2 * p2[1] + t**3 * p3[1])
            angle = atan2(3 * (1 - t)**2 * (p1[1] - p0[1]) + 6 * (1 - t) * t * (p2[1] - p1[1]) + 3 * t**2 * (p3[1] - p2[1]),
                          3 * (1 - t)**2 * (p1[0] - p0[0]) + 6 * (1 - t) * t * (p2[0] - p1[0]) + 3 * t**2 * (p3[0] - p2[0]))
            rotated_indicator_node = pg.transform.rotate(self.indicator_nodes[node_type], -90 - degrees(angle))
            screen.blit(rotated_indicator_node, rotated_indicator_node.get_rect(center=pt))

    def draw_card_outline(self, screen: pg.surface, position: tuple[int, int]):
        screen.blit(self.card_outline, (position[0] + self.card_outline_shft[0],
                                        position[1] + self.card_outline_shft[1]))
    
    def build(self, screen: pg.surface, focusFuncs: dict, userInput, deltaTime, threshold_y = 780):
        on_drag = False
        mx, my = pg.mouse.get_pos()
        mouse_pos = (mx, my if my < 1060 else 1060)
        focusing = [(idx, *f(mouse_pos)) for idx, f in focusFuncs.items()]
        enemies = [(item[0], item[2]) for item in focusing]
        focusing = [[item[0], item[2], item[3]] for item in focusing if item[1]]
        focusing = focusing[0] if focusing else None
        feedback = [card.interact(mouse_pos) for card in self.cards[self.card_index : self.card_index + (self.card_hands + self.card_hands_bias)]]
        dragging = [index for index, value in enumerate(feedback) if value[1]]
        if len(dragging): feedback = dragging[0]
        else: 
            feedback = [index for index, value in enumerate(feedback) if value[0]]
            feedback = feedback[-1] if len(feedback) else None
        
        for index in [i for i in range(self.card_index, self.card_index + (self.card_hands + self.card_hands_bias)) if i != feedback]:
            self.cards[index].draw(screen, interact=(False, userInput[0], focusing), mouse_pos=mouse_pos, deltaTime=deltaTime) #energe_cost:str = None
        if feedback is not None:
            on_drag, on_pointing = self.cards[feedback].draw(screen, interact=(True, userInput[0], focusing), mouse_pos=mouse_pos, deltaTime=deltaTime) #energe_cost:str = None
            if my < threshold_y: # blit card outline
                if self.cards[feedback].is_fixed_target: 
                    self.draw_card_outline(screen, self.cards[feedback].move_pos)
                    self.cards[feedback].set_targets(enemies)
            else: self.reset_indicator_physics(mx)
            if on_pointing:
                card_x, card_y = self.cards[feedback].base_pos
                self.update_indicator_physics(mouse_pos, deltaTime)
                rad, is_focusing = radians(self.cursor_angle), int(focusing is not None)
                if is_focusing: self.draw_card_outline(screen, self.cards[feedback].move_pos)
                rotated_indicator_cursor = pg.transform.rotate(self.indicator_cursor[is_focusing], -self.cursor_angle)
                rotated_indicator_cursor_rect = rotated_indicator_cursor.get_rect(center=(mx - self.cursor_offset[0] * cos(rad) + self.cursor_offset[1] * sin(rad),
                                                                                          my - self.cursor_offset[0] * sin(rad) - self.cursor_offset[1] * cos(rad)))
                self.draw_pointing_indicator(screen, (card_x, card_y - 40), (rotated_indicator_cursor_rect.centerx - 45 * sin(rad),
                                                                             rotated_indicator_cursor_rect.centery + 45 * cos(rad)), is_focusing)
                screen.blit(rotated_indicator_cursor, rotated_indicator_cursor_rect.topleft)
                
        return on_drag

    class Card:
        def __init__(self, bg: pg.surface, icon: pg.surface, position: tuple[int, int], card_attr: dict, get_master_status: Callable[..., None], eventSystem = None) -> None:
            self.src = dict()
            self.src['bg'] = bg 
            self.src['icon'] = icon
            self.energe_text_shft = (-97, -137)
            self.card_attr = card_attr
            self.get_vars = get_master_status
            self.set_attr(self.card_attr['-']) # un-upgraded
            self.surf = self.build_surf(bg=self.src['bg'], icon=self.src['icon'])
            self.eventSys = eventSystem

            self.drag, self.drag_last = False, False
            self.pointing, self.pointing_last = False, False
            self.move_pos = self.pointing_pos = position
            self.set_base(pos=position)
        
        def build_surf(self, bg: pg.surface, icon: pg.surface, energe_cost:int = None, text:str = ''):
            sz_x, sz_y = bg.get_size()
            surf = pg.Surface((sz_x, sz_y), pg.SRCALPHA)
            surf.blit(bg, (0, 0))
            surf.blit(icon, (35, 64))
            
            energe_cost = self.energe_cost if energe_cost is None else energe_cost
            ecf, ecf_ = (234, 234, 234), (196, 196, 196) # Need to determine GREEN/WHITE/RED
            UI.Text(str(energe_cost), (sz_x // 2 + self.energe_text_shft[0], sz_y // 2 + self.energe_text_shft[1]), (22, 22), fg=ecf_).draw(surf)
            UI.Text(str(energe_cost), (sz_x // 2 + self.energe_text_shft[0] - 1, sz_y // 2 + self.energe_text_shft[1] - 1), (21, 21), fg=ecf).draw(surf)
            
            # Card Text Content
            small_size, normal_size = (11, 15), (16, 21)
            title_sz = small_size
            tcf = (255, 255, 255) # if not upgraded else (118, 255, 118)
            UI.Text(self.title, (sz_x // 2 - len(self.title) * title_sz[0] // 2 + 1, 35 - title_sz[1] // 2 + 1), (len(self.title) * title_sz[0], title_sz[1]), fg=(32, 32, 32)).draw(surf)
            UI.Text(self.title, (sz_x // 2 - len(self.title) * title_sz[0] // 2, 35 - title_sz[1] // 2), (len(self.title) * title_sz[0], title_sz[1]), fg=tcf).draw(surf)
            # Illustration ...
            # UI.Text(...).draw(surf)
            
            return surf
        
        def set_attr(self, attr: dict):
            self.title = attr['name']
            self.energe_cost, self.spirit_cost = attr['cost']
            self.attack =  {
                'self': attr['attack'][0],
                'target': attr['attack'][1],
                'guardable': attr['guardable'],
            }
            self.defence = {
                'self': attr['defence'][0],
                'target': attr['defence'][1],
            }
            self.buff = {
                'self': attr['buff'][0],
                'target': attr['buff'][1],
            }
            self.debuff = {
                'self': attr['debuff'][0],
                'target': attr['debuff'][1],
            }

            tp = attr['type'].split('-')
            self.target = [i for i in range(3) if attr['available'][1:][i]]
            self.target_type = {
                'all': False not in attr['available'],
                'self-used': tp[1] == 'self',
                'on-all-enemies': (tp[0] != 'single') and (tp[1] == 'enemy') and (False not in attr['available'][1:]),
            }
            self.available_targets = list()
            self.is_fixed_target = True in self.target_type.values()

        def set_targets(self, enemy_ids: list):
            self.available_targets = enemy_ids

        def set_base(self, pos: tuple[int, int]):
            self.base_pos = pos

        def on_focus(self, mouse_pos:tuple[int, int], mouse_type: int, pointing_idx: int, pointing_pos: tuple[int, int], pointing_residual:int = 99999, threshold_y:int = 775):
            match mouse_type:
                case 1: self.drag = True
                case -1: self.drag = False

            if self.drag: # on dragging
                self.move_pos = mouse_pos
                self.eventSys.trigger_event('set_mouse', cursor_index=-1)
                if not self.is_fixed_target and mouse_pos[1] < threshold_y: # On Pointer
                    self.pointing = True
                    self.pointing_pos = mouse_pos
                    self.move_pos = (self.base_pos[0], self.base_pos[1] - 60)
                else: self.pointing = False
            else: # release
                if self.drag_last and self.is_fixed_target and mouse_pos[1] < threshold_y: self.execute()
                elif self.pointing_last and mouse_pos[1] < threshold_y: # Check Pointing Target
                    self.execute(pointing_idx, pointing_pos, pointing_residual)
                self.eventSys.trigger_event('set_mouse', cursor_index=1)
                self.move_pos = (self.base_pos[0], self.base_pos[1] - 40)
                self.pointing_pos = self.base_pos
                self.pointing = False

            self.drag_last = self.drag
            self.pointing_last = self.pointing
            
        def interact(self, mouse_pos: tuple[int, int]):
            return [self.surf.get_rect(center=(self.move_pos[0], self.move_pos[1])).collidepoint(mouse_pos), self.drag]

        def execute(self, selected_target:int = None, target_pos:tuple = None, threshold_damage:int = 0):
            self.eventSys.trigger_event('character_action', type='damaged', damage_value=self.attack['self'])
            self.eventSys.trigger_event('character_action', type='self-defence', defence_value=self.defence['self'])

            if self.is_fixed_target: # fixed target
                enemy_ids = [i[0] for i in self.available_targets]
                print(f'execute with fixed target: {self.target_type} => targets: {self.available_targets}')
                if self.target_type['self-used']:
                    pass # character buff/debuff effects (animation)
                elif self.target_type['on-all-enemies']:
                    self.eventSys.trigger_event('character_action', type='enemy-party',
                                                enemies=enemy_ids, attack_value=self.attack['target'], guardable=self.attack['guardable'],
                                                animation=False, pos=[(i[1][0], i[1][1][0]) for i in self.available_targets])
                    for e_id in enemy_ids: self.eventSys.trigger_event(f"enemy_{e_id}_action", type='self-defence', defence_value=self.defence['target'])
                    pass # enemies buff/debuff effects (non-animation)
                elif self.target_type['all']: pass ###
                return
            if selected_target is not None: # single target
                if self.attack['target'] != 0:
                    on_kill = (self.attack['target'] + self.get_vars('attack_bias')) * self.get_vars('attack_scaling') >= threshold_damage
                    if self.title.lower().endswith('slash') and threshold_damage != 0 and on_kill:
                        self.eventSys.trigger_event('character_action', type='ultimate', enemy_id=selected_target, dest=(target_pos[0] - 240, target_pos[1][1] - 180))
                    else:
                        length, way = 240, 1 if randint(0, 1) else -1
                        self.eventSys.trigger_event('character_action', type='single', motion_dist=100,
                                                    guardable=self.attack['guardable'], enemy_id=selected_target, attack_value=self.attack['target'],
                                                    effect_pos1=(target_pos[0] - (way * length // 2), target_pos[1][0] + randint(0, length * 3 // 4)),
                                                    effect_pos2=(target_pos[0] + (way * length // 2), target_pos[1][0] - randint(0, length * 3 // 4)),
                                                    # target debuff
                                                    )
                        pass # character buff without animation
                        pass # character debuff without animation
                else:
                    pass # character buff/debuff without animation
                    pass # enemies buff/debuff with animation but no attack effect

                self.eventSys.trigger_event(f"enemy_{selected_target}_action", type='self-defence', defence_value=self.defence['target'])

        def draw(self, screen: pg.surface, interact: tuple[bool, int, list], mouse_pos:tuple[int, int], deltaTime: float, energe_cost:str = None):
            # interact: (on_focus, mouse_state, idx_focusing)
            if self.move_pos != self.base_pos: # Linear Slide Back
                dx = self.base_pos[0] - self.move_pos[0]
                dy = self.base_pos[1] - self.move_pos[1]
                dis = (dx ** 2 + dy ** 2) ** 0.5
                self.move_pos = (self.move_pos[0] + (dx * deltaTime * 1000 / dis), self.move_pos[1] + (dy * deltaTime * 1000/ dis)) if dis > 10 else self.base_pos
                if bool(dx > 0 and self.move_pos[0] > self.base_pos[0]) or bool(dx < 0 and self.move_pos[0] < self.base_pos[0]) or\
                    bool(dy > 0 and self.move_pos[1] > self.base_pos[1]) or bool(dy > 0 and self.move_pos[1] < self.base_pos[1]): self.move_pos = self.base_pos

            if interact[0] or self.drag:
                self.on_focus(mouse_pos, interact[1], *(interact[2] if interact[2] else [None] * 2))
            
            if energe_cost is not None and energe_cost != self.energe_cost:
                self.surf = self.build_surf(self.src['bg'], self.src['icon'], energe_cost, '')
            screen.blit(self.surf, self.surf.get_rect(center=(self.move_pos)))

            return self.drag, self.pointing

class Character:
    def __init__(self, index: int, position: tuple[int, int], status: list,
                 src_paths: list, icons:dict = None, particleSystem = None, eventSystem = None) -> None:
        self.search_index = index
        self.sprite_dim = {
              1: [4, 3],
              2: [0, 0],
              3: [0, 0],
              4: [0, 0],
            }[self.search_index]
        sprite = pg.image.load(src_paths[f'Character{self.search_index}']).convert_alpha()
        self.sprite_sz = (sprite.get_size()[0] // self.sprite_dim[1], sprite.get_size()[1] // self.sprite_dim[0])
        self.sprite = []
        self.sprite_index = 0
        for row in range(self.sprite_dim[0]):
            for col in range(self.sprite_dim[1]):
                self.sprite.append(sprite.subsurface((col * self.sprite_sz[0], row * self.sprite_sz[1], self.sprite_sz[0], self.sprite_sz[1])))
        
        self.flipx = self.flipx_base = False
        self.fill_surf = outline_surface(self.sprite[self.sprite_index], (255, 255, 255, 255), fill=True)
        self.pos, self.base_pos, self.target_pos = position, position, position
        
        self.shad_pos, self.shad_sz = (self.pos[0] -95, self.pos[1] + 153), (180, 40)
        self.shadow = pg.Surface(self.shad_sz, pg.SRCALPHA)
        self.shadow_on_follow = False
        pg.draw.ellipse(self.shadow, (0, 0, 0, 128), self.shadow.get_rect())
                
        # Status (should load from db)
        self.alive = True
        # ... = status
        health = {
            1: [84, 84],
            2: [0, 0],
            3: [0, 0],
            4: [0, 0],
            }[self.search_index]
        statusBar_size = (300, 45)
        self.statusBar = StatusBar(health, (statusBar_size[0], statusBar_size[1]), 
                                   (self.pos[0] - statusBar_size[0] // 2, self.pos[1] - self.sprite_sz[1] // 2 - statusBar_size[1] * 2),
                                   is_character=True, shield_icon=icons.get('shield_icon', None))
        self.statusBar_hide = False
        
        self.action_args = []
        self.on_single_action, self.on_strengthen, self.on_ultimate_action, self.on_party_action = False, False, False, False
        self.on_hurt, self.on_die = False,  False
        
        self.particleSys, self.eventSys = particleSystem, eventSystem
        self.eventSys.register_event_handler('character_action', self.trigger_action)

    def caculate_action(self, args: dict, effect: dict = None):
        '''action value scaling and bias'''
        if args.get('attack_value', 0) != 0: # (attack_value)
            args['attack_value'] += self.statusBar.get_status('attack_bias')
            args['attack_value'] *= self.statusBar.get_status('attack_scaling')
            args['attack_value'] = int(args['attack_value'] + 0.5)

        if args.get('defence_value', 0) != 0: # (defence_value)
            args['defence_value'] += self.statusBar.get_status('defence_bias')
            args['defence_value'] *= self.statusBar.get_status('defence_scaling')
            args['defence_value'] = int(args['defence_value'] + 0.5)

        return args
    
    def trigger_action(self, kwargs: dict):
        self.action_args = []
        kwargs = self.caculate_action(kwargs, effect=None)
        match kwargs['type']:
            case 'single': #Attack/Buff/Debuff
                self.on_single_action = True
                self.shadow_on_follow = True
                self.target_pos = (self.target_pos[0] + kwargs.get('motion_dist', 100), self.target_pos[1])
                self.flipx = False if kwargs.get('motion_dist', 100) > 0 else True
                dx1, dy1 = kwargs.get('effect_pos1', (0, 0)); dx2, dy2 = kwargs.get('effect_pos2', (0, 0)); 
                dist = ((dx2 - dx1) ** 2 + (dy2 - dy1) ** 2) ** 0.5; dist = dist if dist != 0 else 1
                self.action_args = [(dx1, dy1), ((dx1 + dx2) / 2, (dy1 + dy2) / 2), (dx2, dy2), ((dx2 - dx1) / dist, (dy2 - dy1) / dist), # pos1, mid, pos2, vector
                                      kwargs.get('effect_speed', 500), 1, kwargs.get('effect_acclerate', 100), kwargs.get('effect_width_rate', 50), dist, False] # spd, w_rate, spd_arg, w_rate_arg, origin_dist, done
                self.eventSys.trigger_event(f"enemy_{kwargs['enemy_id']}_action", type='damaged', damage_value=kwargs.get('attack_value', 0), on_hp=not kwargs.get('guardable', True))
                pass # strengthen/weaken target
            case 'ultimate': #Kill
                self.on_ultimate_action = True
                self.shadow_on_follow = False
                self.statusBar_hide = True
                self.target_pos = kwargs['dest']
                self.flipx = False if kwargs['dest'][0] > self.pos[0] else True
                self.action_args = [-40, 85, [1, 1], 260, kwargs['enemy_id']] # start_angle, end_angle, (width, sign), radius, enemy_id
            case 'self-defence': #Defence
                self.statusBar.shield_point += kwargs.get('defence_value')
            case 'self-strengthen': #Buff
                self.on_strengthen = True
                self.action_args = [0, self.shad_sz[0] // 2, self.shad_sz[1] // 2] if kwargs.get('strengthen_animation', True) else [0] * 3
                pass # buffing
            case 'self-weaken': #Debuff
                pass # debuffing
            case 'enemy-party': # Attack (Debuff ?)
                self.on_party_action = True
                self.sprite_index = 9
                if kwargs.get('animation', False):
                    match self.search_index:
                        case 1: self.action_args = [kwargs.get('pos', []) if kwargs.get('attack_value', 0) != 0 else [], kwargs['enemies'], kwargs.get('attack_value', 0), kwargs.get('guardable', True), False]
                        case 2: pass
                        # ...
                else:
                    if kwargs.get('attack_value', 0) != 0:
                        self.on_party_action, self.sprite_index = 0, 0
                        self.on_single_action, self.shadow_on_follow = True, True
                        self.target_pos = (self.target_pos[0] + kwargs.get('motion_dist', 120), self.target_pos[1])
                        dx1, dy1 = kwargs.get('effect_pos1', (1000, 530 + randint(-20, 20))); dx2, dy2 = kwargs.get('effect_pos2', (1720, 550 - randint(-20, 20))); 
                        dist = ((dx2 - dx1) ** 2 + (dy2 - dy1) ** 2) ** 0.5; dist = dist if dist != 0 else 1
                        self.action_args = [(dx1, dy1), ((dx1 + dx2) / 2, (dy1 + dy2) / 2), (dx2, dy2), ((dx2 - dx1) / dist, (dy2 - dy1) / dist),
                                            kwargs.get('effect_speed', 600), 1, kwargs.get('effect_acclerate', 120), kwargs.get('effect_width_rate', 40), dist, False]
                        for e_id in kwargs['enemies']: self.eventSys.trigger_event(f'enemy_{e_id}_action', type='damaged', damage_value=kwargs.get('attack_value', 0), on_hp=not kwargs.get('guardable', True))
            case 'damaged': #DamageTaken/DamageBlocked
                damage_value = abs(kwargs.get('damage_value', 0))
                if not kwargs.get('on_hp', False):
                    kwargs['damage_value'] = damage_value - (self.statusBar.shield_point if self.statusBar.shield_point <= damage_value else damage_value)
                    self.statusBar.shield_point -= (damage_value if damage_value <= self.statusBar.shield_point else self.statusBar.shield_point)
                    self.statusBar.health_point -= (kwargs['damage_value'] if kwargs['damage_value'] <= self.statusBar.health_point else self.statusBar.health_point)
                else: self.statusBar.health_point -= damage_value

                if self.statusBar.health_point <= 0: # die
                    self.on_die = True
                    self.action_args = [0, *self.fill_surf.get_size()]
                    self.statusBar.health_point = 0
                elif kwargs['damage_value'] > 0: # hurt 
                    self.on_hurt = True
                    self.sprite_index = 6
                else: # blocked
                    pass

        self.statusBar.update_surface()

    def handle_action(self, deltaTime: float):
        dist_x, dist_y = self.target_pos[0] - self.pos[0], self.target_pos[1] - self.pos[1]
        dist = (dist_x ** 2 + dist_y ** 2) ** 0.5
        on_animate = False
        
        if not self.alive:
            on_animate = True
            pass
        
        elif self.on_die:
            on_animate = True
            self.sprite_index = 0
            shift_rate = 1 / 2.5
            if self.action_args[0] + self.action_args[2] * shift_rate * deltaTime < self.action_args[2]:
                for row in range(int(self.action_args[0]), int(self.action_args[0] + self.action_args[2] * shift_rate * deltaTime)):
                    for col in range(self.action_args[1]):
                        if self.fill_surf.get_at((col, row)) != (0, 0, 0, 0):
                            self.fill_surf.set_at((col, row), (0, 0, 0, 0))
                            if randint(0, 1): self.particleSys.create({'type': 'square', 
                                                        'position': (col + self.pos[0] - self.sprite_sz[0] // 2, row + self.pos[1] - self.sprite_sz[1] // 2), 
                                                        'position_shift_rate': (randint(-200, 0), randint(-10, 150)), 'lifeTime': 2,
                                                        'color': (255, 255, 255, 200),
                                                        'alpha_shift_rate': randint(-150, -100), 'width': randint(6, 12), 'width_shift_rate': -12,
                                                        })
                self.action_args[0] += self.action_args[2] * shift_rate * deltaTime
            else:
                self.on_die = False
                self.alive = False
        
        elif self.on_single_action:
            on_animate = True
            if not self.action_args[-1]: # Particals
                  for _ in range(randint(30, 60)):
                    distx, disty = self.action_args[0][0] - self.action_args[2][0], self.action_args[0][1] - self.action_args[2][1]
                    dist_end, dist_thres = (distx ** 2 + disty ** 2) ** 0.5, 20
                    
                    for y_shft in range(-int(self.action_args[5] // 2), int(self.action_args[5] // 2) + 1):
                        self.particleSys.create({
                            'type': 'square',
                            'position': (self.action_args[0][0], self.action_args[0][1] + y_shft),
                            'position_shift_rate': (randint(-10, 10), randint(-30, 30)),
                            'lifeTime': 1, 'color': choices([(220, 220, 220, 220), (214, 214, 214, 214), (208, 208, 208, 208)])[0],
                            'alpha_shift_rate': randint(-100, -20),
                            'width': randint(8, 16), 'width_shift_rate': -50,
                            })
                    
                    self.action_args[0] = (self.action_args[0][0] + self.action_args[3][0] * deltaTime * self.action_args[4],
                                             self.action_args[0][1] + self.action_args[3][1] * deltaTime * self.action_args[4])
                    self.action_args[4] += self.action_args[6] * deltaTime
                    self.action_args[5] += self.action_args[7] * deltaTime
                    if self.action_args[7] > 0 and abs(dist_end - self.action_args[-2] / 2) < dist_thres: self.action_args[7] *= -1
                    if self.action_args[3][0] > 0: self.action_args[-1] = True if self.action_args[0][0] >= self.action_args[2][0] else False
                    elif self.action_args[3][0] < 0: self.action_args[-1] = True if self.action_args[0][0] <= self.action_args[2][0] else False
                    if dist_end < dist_thres: self.action_args[-1] = True
            if dist < 10 or (self.pos[0] > self.target_pos[0] and not self.flipx) or (self.pos[0] < self.target_pos[0] and self.flipx):
                self.on_single_action = False
                self.target_pos = self.base_pos
            else:
                self.sprite_index = 0
                # self.shad_pos = (self.pos[0] -95, self.shad_pos[1])
                self.pos = (self.pos[0] + 1000 * deltaTime * (-1 if self.flipx else 1), self.pos[1])

        elif self.on_strengthen:
            on_animate = True
            self.sprite_index = self.sprite_index + 2.5 * deltaTime if self.sprite_index + 2.5 * deltaTime < 3 else 0
            for p in ellipse_outline_points(self.action_args[1], self.action_args[2]):
                if randint(0, 1) and p[1] > self.action_args[2]:
                    self.particleSys.create({'type': 'square', 'position': (self.shad_pos[0] + p[0], self.shad_pos[1] + p[1]), 
                                             'position_shift_rate': (randint(-10, 10), randint(-400, -100)), 'lifeTime': 1,
                                             'color': choices([(220, 220, 220, 220), (214, 214, 214, 214), (208, 208, 208, 208)])[0],
                                            #  'color': choices([(196, 240, 220, 200), (204, 255, 204, 200), (154, 255, 153, 200)])[0],
                                            #  'color': choices([(220, 220, 220, 220), (214, 214, 214, 214), (208, 208, 208, 208)])[0],
                                             'alpha_shift_rate': randint(-150, -100), 'width': randint(8, 16), 'width_shift_rate': -50,
                                             })
            if self.action_args[0] > 0.25: self.on_strengthen = False
            else: self.action_args[0] += deltaTime

        elif self.on_ultimate_action:
            on_animate = True
            if dist > 20: # On moving
                self.sprite_index = 2
                self.pos[0] + (dist_x * deltaTime * 500 / dist)
                self.pos = (self.pos[0] + (dist_x * deltaTime * 1400 / dist), self.pos[1] + (dist_y * deltaTime * 1400 / dist))
                for _ in range(randint(5, 10)):
                    for x_shft in [-30, 30]:
                        self.particleSys.create({
                              'type': 'square', 'position': (self.pos[0] + x_shft, self.pos[1] + self.sprite_sz[1] // 2 - 5),
                              'position_shift_rate': (randint(-20, -5), randint(5, 15)),
                              'lifeTime': 1, 'color': (0, 0, 0, 255),
                              'alpha_shift_rate': randint(-40, -20),
                              'width': randint(6, 10), 'width_shift_rate': -50}) 
            elif self.action_args[0] <= self.action_args[1]: # Play Animation & Effect
                self.sprite_index += (14 * deltaTime) if self.sprite_index + 14 * deltaTime < self.sprite_dim[0] * self.sprite_dim[1] else 0
                for _ in range(6):
                    angle = self.action_args[0] if not self.flipx else -(180 + self.action_args[0])
                    for _ in range(randint(10, 20)):
                        for shft_x in range(-int(self.action_args[2][0] // 2), int(self.action_args[2][0] // 2) + 1):
                            self.particleSys.create({
                                  'type': 'square',
                                  'position': (self.target_pos[0] + self.action_args[3] * cos(radians(angle)) + shft_x * 6,
                                               self.target_pos[1] + self.action_args[3] * sin(radians(angle))),
                                  'position_shift_rate': (randint(-20, 20), randint(-15, -5)),
                                  'lifeTime': 1, 'color': choices([(220, 220, 220, 220), (214, 214, 214, 214), (208, 208, 208, 208)])[0],
                                  #choices([(162, 64, 23, 127), (164, 31, 16, 127), (164, 65, 16, 127)])[0], #choices([(255, 255, 255, 127), (204, 204, 204, 127), (236, 236, 236, 127)])[0], #choices([(153, 0, 0, 127), (244, 229, 93, 127), (242, 228, 123, 127)])[0],
                                  'alpha_shift_rate': randint(-100, -20),
                                  'width': randint(8, 16), 'width_shift_rate': -50,
                                  })
                    self.action_args[0] += 100 * deltaTime
                    if self.action_args[2][1] > 0:
                        if self.action_args[2][0] + 8 * deltaTime >= 10: self.action_args[2][1] *= -1
                        else: self.action_args[2][0] += 8 * deltaTime
                    else: self.action_args[2][0] = self.action_args[2][0] - 8 * deltaTime if self.action_args[2][0] - 8 * deltaTime >= 1 else 1
                    self.action_args[3] = self.action_args[3] - 50 * deltaTime if self.action_args[3] - 50 * deltaTime >= 1 else 1
            else: # Trigger hold back
                self.eventSys.trigger_event('BattleScene_ShakeScreen')
                self.eventSys.trigger_event(f'enemy_{self.action_args[-1]}_action', type='damaged', damage_value=99999)
                self.on_ultimate_action = False
                self.sprite_index = 0
                self.target_pos = (450, 562)
                            
        elif self.on_party_action:
            on_animate = True
            if self.sprite_index < 10: 
                self.sprite_index += 1 * deltaTime
                match self.search_index:
                    case 1:
                        for _ in range(randint(1, 4)): # fireball partical
                            self.particleSys.create({'type': 'square', 'position': (self.pos[0] + 130, self.pos[1] - 40), 
                                                     'position_shift_rate': (randint(-40, 40), randint(-200, 20)), 'lifeTime': 2,
                                                     'color': choices([(255, 0, 0, randint(128, 255)), (250, 150, 0, randint(128, 255)), (50, 50, 50, randint(0, 128))])[0],
                                                    #  'color': choices([(0, 0, 255, randint(128, 255)), (0, 50, 255, randint(128, 255)), (50, 50, 50, randint(0, 128))])[0],
                                                     'alpha_shift_rate': randint(-150, -100), 'width': randint(6, 12), 'width_shift_rate': -12,
                                                     })
                    case 2: pass
                    # ...
            elif self.sprite_index + 8 * deltaTime < 12:
                self.sprite_index += 8 * deltaTime
                match self.search_index:
                    case 1: # explosion particle
                        if len(self.action_args[0]):
                            for pt in self.action_args[0]:
                                for _ in range(randint(50, 100)):
                                    self.particleSys.create({'type': 'square', 'position': (pt[0] + randint(-20, 20), pt[1]+ randint(-20, 20)), 'width': randint(12, 24), 'lifeTime': 3, 
                                                             'position_shift_rate': (randint(-120, 120), sin(uniform(0, 6.2832)) * randint(50, 150) + randint(-320, 160)), 
                                                             'color': choices([(255, 0, 0, randint(128, 255)), (250, 150, 0, randint(128, 255)), (50, 50, 50, randint(0, 128))])[0],
                                                             'alpha_shift_rate': randint(-100, -50), 'width_shift_rate': -28,
                                                            })
                    case 2: pass
                    # ...
                if not self.action_args[4]:
                    for e_id in self.action_args[1]: self.eventSys.trigger_event(f'enemy_{e_id}_action', type='damaged', damage_value=self.action_args[2], on_hp=not self.action_args[3])
                    self.action_args[4] = True
            else:  self.on_party_action = False

        elif self.on_hurt:
            on_animate = True
            if self.sprite_index + 25 * deltaTime < 9: self.sprite_index += 25 * deltaTime
            else: self.on_hurt = False
      
        else: # Default
            if (dist_x ** 2 + dist_y ** 2) ** 0.5 > 10: # Move back
                self.pos = (self.pos[0] + (dist_x * deltaTime * 1200 / dist), self.pos[1] + (dist_y * deltaTime * 1200 / dist))
                if bool(dist_x > 0 and self.pos[0] > self.target_pos[0]) or bool(dist_x < 0 and self.pos[0] < self.pos[0]): self.pos = self.target_pos
            else: # Idle
                self.flipx = self.flipx_base
                self.statusBar_hide = False
                self.pos = self.target_pos
            self.shad_pos = (self.pos[0] -95, self.shad_pos[1])
            self.sprite_index = self.sprite_index + 2.5 * deltaTime if self.sprite_index + 2.5 * deltaTime < 3 else 0

        return on_animate, self.on_die
  
    def draw(self, screen: pg.surface):
        if self.on_die:
            screen.blit(self.fill_surf, self.fill_surf.get_rect(center=self.pos))
        elif self.alive:
            surf = self.sprite[int(self.sprite_index)] if not self.flipx else pg.transform.flip(self.sprite[int(self.sprite_index)], True, False)
            if self.pos == self.target_pos or self.shadow_on_follow:
                screen.blit(self.shadow, self.shad_pos)
            screen.blit(surf, surf.get_rect(center=self.pos))
            if not self.statusBar_hide: self.statusBar.draw(screen)
        else: pass
        
    def clear_usage(self):
        self.eventSys.cancel_event_handler(event_type=f'character_action')
        pass

class EnemyParty:
    def __init__(self, source_path: str) -> None:
        self.src_path = source_path
        self.src_sz = (480, 480)
        
        self.enemies = dict()
        self.enemy_id = 0
        self.enemy_pos = [(1100, 580), (1360, 590), (1620, 600)]
        self.deltaTime = 0
    
    def set_enemy(self, index: int, position_index: int, particleSystem = None, eventSystem = None):
        source = pg.image.load(self.src_path).convert_alpha()
        sprite = []
        for row in range(index * 2, index * 2 + 2):
            for col in range(3):
                sprite.append(source.subsurface((col * self.src_sz[0], row * self.src_sz[1], self.src_sz[0], self.src_sz[1])))
        
        inital_status = { # hp, 
              0: (31, ),
              1: (103, ),
        }
        hitbox_size = {
            0: (160, 340),
            1: (200, 460),
        }
        position_shift = { # (shft_x, shft_y), (shad_w_shft, shad_h_shft), (shad_shft_x, shad_shft_y), (bar_w_shft, bar_h_shft), (bar_shft_x, bar_shft_y)
              0: ((0, 0), (0, 0), (-84, 120), (-120, 0), (-20, -25)),
              1: ((0, -55), (85, 5), (-135, 185), (20, 0), (-15, -45)),
        }
        self.enemies[self.enemy_id] = self.Enemy(self.enemy_id, sprite, (self.enemy_pos[position_index][0], self.enemy_pos[position_index][1]),
                                                 inital_status[index], hitbox_size[index], position_shift[index], particleSystem, eventSystem)
        self.enemy_id += 1

    def set_deltatime(self, deltaTime: float):
        self.deltaTime = deltaTime

    def get_enemy_pos(self, flag: str, shift:bool = False):
        if len(flag):
            match flag:
                case 'pos':
                    return [(self.enemies[e_id].pos[0] + (self.enemies[e_id].sprite_sz[0] // 2 if shift else 0),
                             self.enemies[e_id].pos[1] + (self.enemies[e_id].sprite_sz[1] // 2 if shift else 0)) for e_id in self.enemies]
                case 'shad_pos':
                    return [(self.enemies[e_id].shad_pos[0] + (self.enemies[e_id].shad_sz[0] // 2 if shift else 0),
                             self.enemies[e_id].shad_pos[1] + (self.enemies[e_id].shad_sz[1] // 2 if shift else 0)) for e_id in self.enemies]
            return []
        else: return [(self.enemies[e_id].pos[0] + (self.enemies[e_id].sprite_sz[0] // 2 if shift else 0),
                       self.enemies[e_id].pos[1] + (self.enemies[e_id].sprite_sz[1] // 2 if shift else 0)) for e_id in self.enemies]
    
    def render(self, screen: pg.surface):
        clear_ids = []
        for e_id in self.enemies:
            if not self.enemies[e_id].draw(screen, self.deltaTime): # Not alive
                print(f"Enemy-{e_id} die.")
                clear_ids.append(e_id)
        for ce_id in clear_ids:
            self.clear_usage(enemy_id=ce_id)
            
    def clear_usage(self, enemy_id:int = None):
        if enemy_id is not None:
            if enemy_id in self.enemies:
                self.enemies[enemy_id].eventSys.cancel_event_handler(event_type=f'enemy_{enemy_id}_action')
                del self.enemies[enemy_id]
        else:
            for e_id in self.enemies:
                self.enemies[e_id].eventSys.cancel_event_handler(event_type=f'enemy_{e_id}_action')
                self.enemies[e_id] = None
            del self.enemies
            self.enemies = dict()
  
    class Enemy:
        def __init__(self, id_num: int, sprite: list, position: tuple[float, float], status: tuple, measurement: tuple, shift:tuple, particleSystem = None, eventSystem = None) -> None:
            self.id = id_num
            self.sprite = sprite
            self.sprite_sz = sprite[0].get_size()
            self.sprite_index = randint(0, 2)
            self.sprite_rate = uniform(3.5, 4)
            self.flipx = self.flipx_base = False
            self.pos = self.base_pos = self.target_pos = (position[0] + shift[0][0], position[1] + shift[0][1])
            self.shad_sz, self.shad_pos, self.shad_shft = (160 + shift[1][0], 40 + shift[1][1]), (self.pos[0] + shift[2][0], self.pos[1] + shift[2][1]), shift[2]
            self.hitbox = pg.Rect(self.pos[0] - measurement[0] / 2, self.pos[1] - measurement[1] / 2, measurement[0], measurement[1])
            self.shadow = pg.Surface(self.shad_sz, pg.SRCALPHA)
            pg.draw.ellipse(self.shadow, (0, 0, 0, 128), self.shadow.get_rect())
            self.partical_args = []
            self.particleSys, self.eventSys = particleSystem, eventSystem
            
            # Status
            health = status[0]
            self.alpha = 255 # A pointer for alive (max: 255)
            statusBar_size = (320 + shift[3][0], 45 + shift[3][1])
            self.statusBar = StatusBar((health, health), statusBar_size, (self.pos[0] - statusBar_size[0] // 2 + shift[4][0], self.pos[1] - self.sprite_sz[1] // 2 + shift[4][1]),
                                       colors={'shield_color': (74, 56, 74), 'health_color': (125, 26, 125), 'health_with_shield_color': (64, 0, 64)})
            self.on_single, self.on_strengthen, self.on_hurt, self.on_die = False, False, False, False
            self.eventSys.register_event_handler(f'enemy_{id_num}_action', self.trigger_action)
        
        def caculate_action(self, args: dict, effect: dict = None):
            '''action value scaling and bias'''
            if args.get('attack_value', 0) != 0: # (attack_value)
                args['attack_value'] += self.statusBar.get_status('attack_bias')
                args['attack_value'] *= self.statusBar.get_status('attack_scaling')
                args['attack_value'] = int(args['attack_value'] + 0.5)

            if args.get('defence_value', 0) != 0: # (defence_value)
                args['defence_value'] += self.statusBar.get_status('defence_bias')
                args['defence_value'] *= self.statusBar.get_status('defence_scaling')
                args['defence_value'] = int(args['defence_value'] + 0.5)
                
            return args

        def trigger_action(self, kwargs: dict):
            self.partical_args = []
            kwargs = self.caculate_action(kwargs, effect=None)
            match kwargs['type']:
                case 'single':
                    self.on_single = True
                    self.partical_args = [0, kwargs.get('times', 1), kwargs.get('motion_dist', -90)]
                    self.flipx = False if self.partical_args[-1] < 0 else True
                    self.target_pos = (self.pos[0] + self.partical_args[-1], self.pos[1])
                    pass # strengthen/weaken character
                case 'self-defence':
                    self.statusBar.shield_point += kwargs.get('defence_value')
                case 'self-strengthen':
                    self.on_strengthen = True
                    self.partical_args = [0, self.shad_sz[0] // 2, self.shad_sz[1] // 2]
                    pass # buffing
                case 'self-weaken':
                    pass # debuffing
                case 'damaged':
                    damage_value = abs(kwargs.get('damage_value', 0))
                    if not kwargs.get('on_hp', False):
                        kwargs['damage_value'] = damage_value - (self.statusBar.shield_point if self.statusBar.shield_point <= damage_value else damage_value)
                        self.statusBar.shield_point -= (damage_value if damage_value <= self.statusBar.shield_point else self.statusBar.shield_point)
                        self.statusBar.health_point -= (kwargs['damage_value'] if kwargs['damage_value'] <= self.statusBar.health_point else self.statusBar.health_point)
                    else: self.statusBar.health_point -= damage_value

                    if self.statusBar.health_point <= 0: # die
                        self.on_die = True
                        self.statusBar.health_point = 0
                    elif kwargs['damage_value'] > 0: # hurt 
                        self.on_hurt = True
                        self.sprite_index = 3
                    else: # blocked
                        pass

            self.statusBar.update_surface()
        
        def on_focus(self, mouse_pos: tuple[int, int]):
            return self.hitbox.collidepoint(mouse_pos), (self.hitbox.center[0], (self.hitbox.center[1], self.hitbox.bottom)), (self.statusBar.health_point + self.statusBar.shield_point)
            
        def draw(self, screen: pg.surface, deltaTime: float):
            enemy_surf = self.sprite[int(self.sprite_index)] if not self.flipx else pg.transform.flip(self.sprite[int(self.sprite_index)], True, False)
            if self.alpha != 255: 
                enemy_surf.set_alpha(self.alpha)
                self.shadow.set_alpha(int(128 * self.alpha / 255))
            
            if self.on_die:
                self.pos = (self.base_pos[0] + randint(-2, 2), self.base_pos[1])
                self.alpha = self.alpha - (200 * deltaTime if 200 * deltaTime <= self.alpha else self.alpha)
            
            elif self.on_single:
                self.sprite_index = 0
                if self.target_pos != self.base_pos:
                    self.pos = (self.pos[0] + 1000 * deltaTime * (-1 if not self.flipx else 1), self.pos[1])
                    if bool(not self.flipx and self.pos[0] < self.target_pos[0]) or bool(self.flipx and self.pos[0] > self.target_pos[0]):
                        self.target_pos = self.base_pos
                        self.partical_args[0] += 1 # times
                else:
                    dist_x = self.target_pos[0] - self.pos[0]
                    self.pos = (self.pos[0] + deltaTime * 600 * (1 if dist_x > 0 else -1), self.pos[1])
                    if bool(dist_x > 0 and self.pos[0] > self.target_pos[0]) or bool(dist_x < 0 and self.pos[0] < self.pos[0]): self.pos = self.target_pos
                    if self.pos == self.target_pos: self.on_single = False
                    self.shad_pos = (self.pos[0] + self.shad_shft[0], self.pos[1] + self.shad_shft[1])
                    if self.partical_args[0] < self.partical_args[1] and abs(dist_x) <= abs(self.partical_args[-1] / 3):
                        self.target_pos = (self.base_pos[0] + self.partical_args[-1], self.pos[1]) # another hit
                        
            elif self.on_strengthen:
                self.sprite_index = self.sprite_index + self.sprite_rate * deltaTime if self.sprite_index + self.sprite_rate * deltaTime < 3 else 0
                for p in ellipse_outline_points(self.partical_args[1], self.partical_args[2]):
                    if randint(0, 1) and p[1] > self.partical_args[2]:
                        self.particleSys.create({'type': 'square', 'position': (self.shad_pos[0] + p[0], self.shad_pos[1] + p[1]), 
                                                 'position_shift_rate': (randint(-10, 10), randint(-400, -100)), 'lifeTime': 1,
                                                 'color': choices([(245, 135, 135, 200), (255, 116, 116, 200), (255, 82, 82, 200)])[0],
                                                #  'color': choices([(204, 111, 228, 220), (228, 111, 220, 220), (228, 111, 138, 220)])[0],
                                                 'alpha_shift_rate': randint(-150, -100), 'width': randint(8, 16), 'width_shift_rate': -50,
                                                 })
                if self.partical_args[0] > 0.3: self.on_strengthen = False
                else: self.partical_args[0] += deltaTime
                
            elif self.on_hurt:
                if self.sprite_index + 28 * deltaTime < 6: self.sprite_index += 28 * deltaTime
                else: self.on_hurt = False
                
            else: # Default
                self.sprite_index = self.sprite_index + self.sprite_rate * deltaTime if self.sprite_index + self.sprite_rate * deltaTime < 3 else 0
                self.flipx = self.flipx_base

            self.hitbox.center = self.pos
            screen.blit(self.shadow, self.shad_pos)
            screen.blit(enemy_surf, enemy_surf.get_rect(center=self.pos))
            # pg.draw.rect(screen, (255, 0, 0) if self.hitbox.collidepoint(pg.mouse.get_pos()) else (0, 255, 0), self.hitbox, 2)
            self.statusBar.draw(screen)
            return self.alpha > 0

class ParticleSystem:
    def __init__(self) -> None:
        self.particles = []
        self.background_particles = []
        self.delta_time = 0
    
    def set_deltatime(self, deltaTime: float):
        self.delta_time = deltaTime

    def create(self, kwargs: dict):
        self.particles.append(self.Particle(**kwargs))
    
    def create_background(self, kwargs: dict):
        self.background_particles.append(self.Particle(**kwargs))
    
    def handle_particle(self, screen):
        deleted = False
        for particle in self.particles[:]: 
            if not particle.draw(screen, self.delta_time):
                self.particles.remove(particle)
                deleted = True
                del particle
        if deleted: gc.collect()
        
    def handle_background_particle(self, screen):
        deleted = False
        for particle in self.background_particles[:]: 
            if not particle.draw(screen, self.delta_time):
                self.background_particles.remove(particle)
                deleted = True
                del particle
        if deleted: gc.collect()
    
    class Particle:
        def __init__(self, **kwargs) -> None:
            self.func = None
            self.tp = kwargs['type']
            self.pos = kwargs['position']
            self.pos_shft_rate = kwargs.get('position_shift_rate', (0, 0))
            self.color = kwargs.get('color', (255, 255, 255, 255))
            self.alpha_shft_rate = kwargs.get('alpha_shift_rate', 0)
            self.lifetime = kwargs.get('lifeTime', -1)
            self.time_elapse = 0.0

            match self.tp:
                 case 'circle':
                      self.radius = kwargs['radius']
                      self.radius_shft_rate = -0.1 if self.lifetime == -1 else (self.radius -  0.1) / self.lifetime
                      self.radius_shft_rate = kwargs.get('radius_shift_rate', self.radius_shft_rate)
                      self.func = self.build_circle
                 case 'square':
                      self.width = kwargs['width']
                      self.width_shft_rate = -0.1 if self.lifetime == -1 else (self.width -  0.1) / self.lifetime
                      self.width_shft_rate = kwargs.get('width_shift_rate', self.width_shft_rate)
                      self.func = self.build_square
        
        def build_circle(self, screen: pg.surface, deltaTime: float, min_radius:float = 0.2):
            surf = pg.Surface((self.radius * 2, self.radius * 2), pg.SRCALPHA)
            surf.fill((0, 0, 0, 0))
            pg.draw.circle(surf, self.color, (self.radius, self.radius), self.radius) #, width=1)
            screen.blit(surf, self.pos)
            
            # shift
            self.pos = (self.pos[0] + self.pos_shft_rate[0] * deltaTime, self.pos[1] + self.pos_shft_rate[1] * deltaTime)
            if self.alpha_shft_rate > 0: alpha = self.color[3] + self.alpha_shft_rate * deltaTime if self.color[3] + self.alpha_shft_rate * deltaTime <= 255 else 255
            else: alpha = self.color[3] + self.alpha_shft_rate * deltaTime if self.color[3] + self.alpha_shft_rate * deltaTime >= 0 else 0
            self.color = (self.color[0], self.color[1], self.color[2], alpha)
            self.radius = self.radius + self.radius_shft_rate * deltaTime if self.radius + self.radius_shft_rate * deltaTime >= min_radius else min_radius
            return self.radius >= min_radius and alpha > 0
        
        def build_square(self, screen: pg.surface, deltaTime: float, min_width: float = 0.2):
            surf = pg.Surface((self.width, self.width), pg.SRCALPHA)
            surf.fill(self.color)
            screen.blit(surf, self.pos)
            
            # shift
            self.pos = (self.pos[0] + self.pos_shft_rate[0] * deltaTime, self.pos[1] + self.pos_shft_rate[1] * deltaTime)
            if self.alpha_shft_rate > 0: alpha = self.color[3] + self.alpha_shft_rate * deltaTime if self.color[3] + self.alpha_shft_rate * deltaTime <= 255 else 255
            else: alpha = self.color[3] + self.alpha_shft_rate * deltaTime if self.color[3] + self.alpha_shft_rate * deltaTime >= 0 else 0
            self.color = (self.color[0], self.color[1], self.color[2], alpha)
            self.width = self.width + self.width_shft_rate * deltaTime if self.width + self.width_shft_rate * deltaTime >= min_width else min_width
            return self.width >= min_width and alpha > 0
              
        def draw(self, screen, deltaTime):
            if self.time_elapse >= self.lifetime and self.lifetime != -1: return False
            self.time_elapse += deltaTime
            return self.func(screen, deltaTime)
