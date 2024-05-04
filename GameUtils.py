import pygame as pg
import pandas as pd
from typing import Callable
from itertools import repeat
from math import radians, sin, cos
from random import randint, choices, uniform

def draw_dashed_line(screen: pg.surface, p1: tuple[float, float], p2: tuple[float, float],
                     color:tuple[int, int, int] = (64, 64, 64), dash_length:int = 8, gap_length:int = 10, thickness:int = 1):
    x, y = p1
    dx, dy = p2[0] - x, p2[1] - y
    d, shft = (dx ** 2 + dy ** 2) ** 0.5, 1
    interval = (dash_length / d, gap_length / d)

    for i in range(int(d / (dash_length + gap_length)) * 2):
        if (i + shft) % 2 == 0:
             pg.draw.line(screen, color, (x, y), (x + dx * interval[0], y + dy * interval[0]), width=thickness)
             x += dx * interval[0]; y += dy * interval[0]
        else: x += dx * interval[1]; y += dy * interval[1]

def outline_surface(surface: pg.Surface, color: tuple, width:int = 4, only_outline:bool = True):
    '''Target on opaque pixels of the surface'''
    sz_x, sz_y = surface.get_size()
    surf = pg.Surface((sz_x, sz_y), pg.SRCALPHA) if only_outline else surface.copy()
    mask = pg.mask.from_surface(surface, 0)
    for pos in mask.outline():
        x_way, y_way = 1 if pos[0] >= sz_x // 2 else -1, 1 if pos[1] >= sz_y // 2 else -1
        for x_shft in range(0, width * x_way, x_way):
            for y_shft in range(0, width * y_way, y_way):
                surf.set_at((pos[0] + x_shft, pos[1] + y_shft), color)
    return surf
        
# class GameSave:
#       def __init__(self) -> None:
#            pass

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
                if char not in self.alloc: alloc = self.alloc["NULL"]
                else: alloc = self.alloc[char]
                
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
                        pg.draw.rect(screen, c_bg, self.rects[2]) # 1: text cover
                        self.rects[-1].fg, self.rects[-1].bg = c_fg, c_bg
                        self.rects[-1].draw(screen)# -1: inner text
                  case 'readonly': # (no highlight、not clickable)
                        pg.draw.rect(screen, self.shade, self.rects[0]) # 0: shade
                        pg.draw.rect(screen, self.fg, self.rects[1]) # 1: outline
                        pg.draw.rect(screen, self.bg, self.rects[2]) # 1: text cover
                        self.rects[-1].draw(screen)# -1: inner text
                  case 'disable': # (dim、not clickable)
                        pg.draw.rect(screen, self.shade, self.rects[0]) # 0: shade
                        pg.draw.rect(screen, self.low_fg, self.rects[1]) # 1: outline
                        pg.draw.rect(screen, self.low_bg, self.rects[2]) # 1: text cover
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
            self.attr['deltaTime'] = 0
            
            self.pressed = False
            self.icon_scale = [uniform(1.2, 0.95), 1]
            
            self.func = func
            self.args = args

        def on_click(self):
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
                  case 'disable': pass
                  
            screen.blit(self.icon_, icon_rect.topleft)

    class Menu:
        def __init__(self, bg_path: str, icon_path: str, icon_slice: tuple[float, float], attr:dict = dict(), eventSystem=None) -> None:
            self.eventSys = eventSystem
            self.bg = pg.image.load(bg_path).convert_alpha()
            self.wd, self.ht = self.bg.get_size()
            self.pos = (0, 0)
            self.attr = attr
            self.attr['deltaTime'] = 0
            
            # Icons
            icons = pg.image.load(icon_path).convert_alpha() # (30*30)*N
            self.icons, scale = [], 1.75
            icons_wd, icons_ht = icons.get_size()
            icon_sz = (icons_wd // icon_slice[0], icons_ht // icon_slice[1])
            
            for row in range(icon_slice[0]): # Crop Surface
                  for col in range(icon_slice[1]):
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

            setting_icon = UI.Icon(self.icons[0], (1840, 40), dict(), self.pop_setting_window, None, self.eventSys)
            setting_icon.play_effect = rotation_effect
            self.rects.append(setting_icon)

        def pop_setting_window(self):
            self.eventSys.trigger_event('call_setting', typeset=1)

        def draw(self, screen: pg.surface):
            screen.blit(self.bg, self.pos)
            
            for rect in self.rects: rect.draw(screen, highlightSizeAmplify=0.05)


class StatusBar:
    def __init__(self, health:list[int, int], size: tuple[int, int], place: tuple[float, float], is_character: bool, buff_icons:list = [], shield_icon = None) -> None:
        self.rects, self.uniq_rects, self.polygon = [], [], []
        self.bg_rect, self.bg_polygon = [], []
        self.health = health
        base_x, base_y = place
        self.place = place
        sz_x, sz_y = size
        self.padx, self.pady = padx, pady = 40, 10
        self.line_width = line_width = 3
        self.sheld_icon, self.sheld_icon_pos = shield_icon, (base_x + line_width, base_y + line_width)
        self.shield_point = 0
        self.uniq_point = 0
        self.buff_icons = buff_icons
        self.rest_length = rest_length = sz_x - (line_width * 4 + padx)
        
        if is_character:
            # sheid
            self.rects.append(pg.Rect((base_x + line_width, base_y), (padx, line_width)))
            self.rects.append(pg.Rect((base_x, base_y + line_width), (line_width, (sz_y * 2) //3)))
            self.rects.append(pg.Rect((base_x + line_width + padx, base_y + line_width), (line_width, (sz_y * 2) // 3)))
            self.polygon.append([(base_x, base_y + line_width + (sz_y * 2) // 3), (base_x + line_width, base_y + line_width + (sz_y * 2) // 3),
                                 (base_x + line_width + padx // 2, base_y + line_width + sz_y), (base_x + line_width + padx // 2, base_y + line_width * 2 + sz_y)])
            self.polygon.append([(base_x + line_width + padx - 1, base_y + line_width + (sz_y * 2) // 3), (base_x + line_width * 2 + padx - 1, base_y + line_width + (sz_y * 2) // 3),
                                 (base_x + line_width + padx // 2, base_y + line_width * 2 + sz_y), (base_x + line_width + padx // 2, base_y + line_width + sz_y)])
            
            self.bg_rect.append(pg.Rect((base_x + line_width, base_y + line_width), (padx, (sz_y * 2) // 3)))
            self.bg_polygon.append([(base_x + line_width, base_y + line_width + (sz_y * 2) // 3),
                                    (base_x + line_width + padx, base_y + line_width + (sz_y * 2) // 3),
                                    (base_x + line_width + padx // 2, base_y + line_width + sz_y)])
            
            # bars
            divide_sz = 4
            self.rects.append(pg.Rect((base_x + line_width * 2 + padx, base_y + line_width * 2), (rest_length, line_width)))
            self.rects.append(pg.Rect((base_x + line_width * 2 + padx, base_y + line_width * 3 + pady), (rest_length, line_width)))
            self.rects.append(pg.Rect((base_x + line_width * 2 + padx + rest_length, base_y + line_width * 3), (line_width, pady)))
            self.bg_rect.append(pg.Rect((base_x + line_width * 2 + padx, base_y + line_width * 3), (rest_length, pady)))
            
            thicness = pady * 4 // 5
            for i in range(divide_sz):
                  dx = base_x + line_width * 3 + padx + (rest_length / 2) * (i + 1) / divide_sz
                  self.rects.append(pg.Rect((dx, base_y + line_width * 4 + pady), (line_width, thicness / 2)))
                  self.rects.append(pg.Rect((dx - line_width, base_y + line_width * 4 + pady + thicness / 2), (line_width, thicness / 2)))
                  self.uniq_rects.append(pg.Rect((dx - rest_length / 2 / divide_sz - (line_width if not i else 0), base_y + line_width * 4 + pady),
                                                 (round(rest_length / 2 / divide_sz + (line_width if not i else 0)), thicness)))
                  
            self.rects.append(pg.Rect((base_x + line_width * 2 + padx, base_y + line_width * 4 + pady + thicness), (rest_length / 2, line_width)))
            self.bg_rect.append(pg.Rect((base_x + line_width * 2 + padx, base_y + line_width * 4 + pady), (rest_length / 2 + line_width, thicness)))
            
        else: 
            pass

    def draw(self, screen: pg.surface, line_color:tuple[int, int, int] = (175, 185, 195), shield_color: tuple[int, int, int] = (56, 74, 74),
             bg_color:tuple[int, int, int] = (24, 26, 35), health_color: tuple[int, int, int] = (125, 26, 35), health_with_shield_color: tuple[int, int, int] = (0, 26, 35),
             uniq_color: tuple[int, int, int] = (51, 51, 153)):
        outline_color = shield_color if self.shield_point > 0 else line_color
        for points in self.bg_polygon: pg.draw.polygon(screen, bg_color, points)
        for rect in self.bg_rect: pg.draw.rect(screen, bg_color, rect)
        pg.draw.rect(screen, health_color if self.shield_point == 0 else health_with_shield_color, 
                     pg.Rect((self.place[0] + self.line_width * 2 + self.padx, self.place[1] + self.line_width * 3), (self.rest_length * self.health[0] / self.health[1], self.pady)))
        for i in range(self.uniq_point % (len(self.uniq_rects) + 1)): pg.draw.rect(screen, uniq_color, self.uniq_rects[i])
        if self.sheld_icon is not None:
            screen.blit(self.sheld_icon, self.sheld_icon_pos)
            UI.Text(str(self.shield_point), (self.place[0] + 8, self.place[1] + 6),
                    (31, 31), fg=(196, 196, 196)).draw(screen)
        for points in self.polygon: pg.draw.polygon(screen, outline_color, points)
        for rect in self.rects: pg.draw.rect(screen, outline_color, rect)
             
        # Buff
        for buff in self.buff_icons:
            # ...
            pass
        
      
class Deck:
    def __init__(self, deck_path: str, card_icon_path: str, deck_index: int, cards:list = None) -> None:
        self.cards = []
        
        # Card bg
        self.cards_bgs = []
        card_bgs = pg.image.load(deck_path).convert_alpha()
        card_sz = (card_bgs.get_size()[0] // 3, card_bgs.get_size()[1] // 1)
        for i in range(3): self.cards_bgs.append(card_bgs.subsurface((card_sz[0] * i, 0, card_sz[0], card_sz[1])))
        
        # Card Icon
        self.card_icons = []
        card_icons_dim = { # (rows, cols)
            0: (0, 0),
            1: (1, 3),
            2: (0, 0),
            3: (0, 0),
            4: (0, 0),
        }
        card_icons = pg.image.load(card_icon_path).convert_alpha()
        card_icon_sz = (card_icons.get_size()[0] // card_icons_dim[deck_index][1],  card_icons.get_size()[1] // card_icons_dim[deck_index][0])
        for row in range(card_icons_dim[deck_index][0]):
            for col in range(card_icons_dim[deck_index][1]):
                self.card_icons.append(card_icons.subsurface((col * card_icon_sz[0], row * card_icon_sz[1], card_icon_sz[0], card_icon_sz[1])))
        
        # Card Objs
        cards # (all cards' information)
        self.card_index = 0
        self.card_hands = 6
        self.card_hands_max = 9

        temp_num = 12
        self.cards = [self.Card(self.cards_bgs[i % 3], self.card_icons[i % 2], position=(240, 960), energe_cost=1) for i in range(temp_num)]
        self.calulate_card_posx()

    def calulate_card_posx(self, card_padx:int = 150):
         mid_vline = 960
         if self.card_hands % 2 == 0:
             self.card_posx = [mid_vline - card_padx // 2 - i * card_padx for i in range(self.card_hands // 2 - 1, 0, -1)] +\
                     [mid_vline - card_padx // 2, mid_vline + card_padx // 2] +\
                     [mid_vline + card_padx // 2 + i * card_padx for i in range(1, self.card_hands // 2)]
         else: self.card_posx = [mid_vline + i * card_padx for i in range(-(self.card_hands - 1) // 2, (self.card_hands - 1) // 2 + 1, 1)]
         
         temp_index = 0
         for card in self.cards[self.card_index : self.card_index + self.card_hands]:
              card.set_base(pos=(self.card_posx[temp_index], 960))
              temp_index += 1

    def build(self, screen: pg.surface, input, deltaTime):
        on_drag = False
        mx, my = pg.mouse.get_pos() 
        mouse_pos = (mx, my if my < 1060 else 1060)
        feedback = [card.interact(mouse_pos) for card in self.cards[self.card_index : self.card_index + self.card_hands]]
        dragging = [index for index, value in enumerate(feedback) if value[1]]
        if len(dragging): feedback = dragging[0]
        else: 
              feedback = [index for index, value in enumerate(feedback) if value[0]]
              feedback = feedback[-1] if len(feedback) else None
        
        for index in [i for i in range(self.card_index, self.card_index + self.card_hands) if i != feedback]:
              self.cards[index].draw(screen, interact=(False, input[0]), mouse_pos=mouse_pos, deltaTime=deltaTime) #energe_cost:str = None
        if feedback is not None:
              on_drag = self.cards[feedback].draw(screen, interact=(True, input[0]), mouse_pos=mouse_pos, deltaTime=deltaTime) #energe_cost:str = None

        return on_drag


    class Card:
        def __init__(self, bg: pg.surface, icon: pg.surface, position: tuple[int, int], energe_cost: int) -> None:
            self.bg = bg
            self.icon = icon
            self.icon_sft = (0, -46)
            self.energe_cost = energe_cost
            self.energe_text_sht = (-97, -137)

            self.drag = False
            self.move_pos = position
            self.set_base(pos=position)
        
        def on_focus(self, mouse_type: int, mouse_pos:tuple[int, int]):
            match mouse_type:
                  case 1: self.drag = True
                  case -1: self.drag = False
            if self.drag: self.move_pos = mouse_pos
            else: self.move_pos = (self.base_pos[0], self.base_pos[1] - 40)
      
        def set_base(self, pos: tuple[int, int]):
            self.base_pos = pos
        
        def interact(self, mouse_pos: tuple[int, int]):
            return [self.bg.get_rect(center=(self.move_pos[0], self.move_pos[1])).collidepoint(mouse_pos), self.drag]

        def draw(self, screen: pg.surface, interact: tuple[bool, int], mouse_pos:tuple[int, int], deltaTime: float, energe_cost:str = None):
            # interact: (on_focus, mouse_state)
            if self.move_pos != self.base_pos: # Linear Slide Back
                 dx = self.base_pos[0] - self.move_pos[0]
                 dy = self.base_pos[1] - self.move_pos[1]
                 dis = (dx ** 2 + dy ** 2) ** 0.5
                 self.move_pos = (self.move_pos[0] + (dx * deltaTime * 1000 / dis), self.move_pos[1] + (dy * deltaTime * 1000/ dis)) if dis > 10 else self.base_pos

            if interact[0] or self.drag: self.on_focus(interact[1], mouse_pos)
            cx, cy = self.move_pos
            
            screen.blit(self.bg, self.bg.get_rect(center=(cx, cy)))
            screen.blit(self.icon, self.icon.get_rect(center=(cx + self.icon_sft[0], cy + self.icon_sft[1])))
            energe_cost = self.energe_cost if energe_cost is None else energe_cost

            # (Drop of FPS !!)
            UI.Text(str(energe_cost), (cx + self.energe_text_sht[0], cy + self.energe_text_sht[1]), (22, 22), fg=(196, 196, 196)).draw(screen)
            UI.Text(str(energe_cost), (cx + self.energe_text_sht[0] - 1, cy + self.energe_text_sht[1] - 1), (21, 21), fg=(234, 234, 234)).draw(screen)
            
            # Card Text Content
            # UI.Text(...).draw(screen)
            
            return self.drag

class ParticleSystem:
    def __init__(self) -> None:
        self.particles = []
    
    def create(self, kwargs: dict):
        self.particles.append(self.Particle(**kwargs))
    
    def handle_particle(self, screen, deltaTime):
        self.particles = [particle for particle in self.particles if particle.draw(screen, deltaTime)]
    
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