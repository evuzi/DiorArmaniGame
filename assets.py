import os, sys
import pygame

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
_images, _fonts, _scaled = {}, {}, {}

def image(name):
    if name not in _images:
        img = pygame.image.load(os.path.join(ROOT, name + '.png'))
        _images[name] = img.convert_alpha() if pygame.display.get_surface() else img
    return _images[name]

def scaled(name, w, h):
    key = (name, w, h)
    if key not in _scaled:
        _scaled[key] = pygame.transform.scale(image(name), (w, h))
    return _scaled[key]

def font(size):
    if size not in _fonts:
        _fonts[size] = pygame.font.Font(os.path.join(ROOT, 'fonts', 'Tiny5.ttf'), size)
    return _fonts[size]
