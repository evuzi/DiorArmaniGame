"""Время суток: сутки в игре идут 4 минуты, начинаются в 8 утра."""
import math
import pygame
from . import assets

DAY = 240000
START = 8
#        с часа, небо, название, сила темноты, оттенок (r, g, b, a)
PHASES = [(0, 'night', 'ночь', 1.0, (20, 30, 90, 34)), (5, 'dawn', 'рассвет', .85, (255, 140, 120, 16)),
          (8, 'morning', 'утро', .7, (255, 230, 180, 10)), (11, 'day', 'день', .5, (255, 250, 230, 12)),
          (17, 'sunset', 'закат', .75, (255, 110, 30, 30)), (20, 'evening', 'вечер', .9, (90, 60, 150, 22)),
          (22, 'night', 'ночь', 1.0, (20, 30, 90, 34))]
FADE = .7          # часов на плавный переход

def hour(state):
    return (START + state['day_time'] / DAY * 24) % 24

def text(state):
    h = hour(state)
    return f'{int(h):02d}:{int(h % 1 * 6)}0'

def blend(h):
    """(прошлая фаза, текущая фаза, доля текущей)."""
    i = max(i for i, p in enumerate(PHASES) if p[0] <= h)
    return PHASES[i - 1] if i else PHASES[-1], PHASES[i], min(1.0, (h - PHASES[i][0]) / FADE)

def name(state):
    return blend(hour(state))[1][2]

def _sky(world, key, alpha):
    if key == 'night':          # ночное небо уже нарисовано в квартире
        return
    layer = assets.image('room/sky_' + key)
    layer.set_alpha(alpha)
    world.blit(layer, (0, 0))
    layer.set_alpha(255)

def draw_sky(world, h):
    old, new, k = blend(h)
    if k < 1:
        _sky(world, old[1], 255)
        if new[1] == 'night':
            night = assets.image('room/apartment')
            area = pygame.Rect(322, 150, 62, 80)
            piece = night.subsurface(area).copy()
            piece.set_alpha(int(255 * k))
            world.blit(piece, area)
            return
    _sky(world, new[1], int(255 * k))

def light(h):
    """(сила темноты, оттенок) с плавным переходом."""
    old, new, k = blend(h)
    mix = lambda a, b: a + (b - a) * k
    return mix(old[3], new[3]), tuple(int(mix(a, b)) for a, b in zip(old[4], new[4]))

def draw_clock(world, h):
    """Стрелки на часах с кукушкой."""
    cx, cy = 132, 184
    pygame.draw.circle(world, (40, 24, 12), (cx, cy), 12)
    pygame.draw.circle(world, (246, 238, 214), (cx, cy), 10)
    for n in range(12):
        a = n / 12 * math.tau
        world.fill((90, 64, 40), (cx + round(math.sin(a) * 8), cy - round(math.cos(a) * 8), 1, 1))
    for length, turn, width in ((5, (h % 12) / 12, 2), (8, h % 1, 1)):
        a = turn * math.tau
        pygame.draw.line(world, (24, 14, 8), (cx, cy), (cx + round(math.sin(a) * length), cy - round(math.cos(a) * length)), width)
