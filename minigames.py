"""Три мини-игры за монеты. Никаких ставок. Поле 320x240."""
import math, random
import pygame
from . import assets
from .apartment import Roach

GAMES = [
    ('roach', 'Поймай таракана', 'items/ui_games', '20 секунд. Жми на тараканов — они сами напросились.'),
    ('catch', 'Лови обед', 'items/food_rat', 'Двигай тарелку мышью или стрелками. Мыло не лови!'),
    ('pairs', 'Найди пару', 'items/food_pelmeni', 'Вспомни, где что лежит. Меньше ходов — больше монет.'),
]

class RoachHunt:
    time_limit = 20000
    def __init__(self, game):
        self.game, self.score, self.left = game, 0, self.time_limit
        self.bugs, self.splats = [], []
        for _ in range(4):
            self.spawn()

    def spawn(self):
        b = Roach()
        b.x, b.y, b.speed = random.uniform(20, 300), random.uniform(20, 220), random.uniform(40, 70) + self.score * 3
        self.bugs.append(b)

    def down(self, x, y):
        for b in self.bugs:
            if math.hypot(b.x - x, b.y - y) < 20:
                self.splats.append((b.x, b.y))
                self.bugs.remove(b)
                self.score += 1
                self.game.audio.play('hit')
                self.spawn()
                if self.score % 6 == 0 and len(self.bugs) < 8:
                    self.spawn()
                return

    def update(self, dt):
        self.left -= dt
        for b in self.bugs:
            if random.random() < dt / 500:
                b.a += random.uniform(-1.4, 1.4)
            b.x += math.cos(b.a) * b.speed * dt / 1000
            b.y += math.sin(b.a) * b.speed * dt / 1000
            b.f += dt
            if not 14 <= b.x <= 306:
                b.a, b.x = math.pi - b.a, max(14, min(306, b.x))
            if not 14 <= b.y <= 226:
                b.a, b.y = -b.a, max(14, min(226, b.y))

    def draw(self, surf):
        surf.blit(assets.image('room/apartment'), (0, 0), (160, 240, 320, 240))
        for x, y in self.splats:
            surf.fill((74, 106, 28), (x - 5, y - 3, 10, 6))
            surf.fill((74, 106, 28), (x - 2, y - 6, 4, 12))
        for b in self.bugs:
            img = b.image(2)
            surf.blit(img, img.get_rect(center=(b.x, b.y)))

    @property
    def over(self):
        return self.left <= 0

    def coins(self):
        return min(40, self.score * 2)

class CatchLunch:
    time_limit = 25000
    def __init__(self, game):
        self.game, self.score, self.left = game, 0, self.time_limit
        self.px, self.wait, self.drops = 160, 0, []

    def move(self, x, y):
        self.px = max(30, min(290, x))
    down = move

    def key(self, key):
        if key == pygame.K_LEFT:
            self.move(self.px - 24, 0)
        elif key == pygame.K_RIGHT:
            self.move(self.px + 24, 0)

    def update(self, dt):
        self.left -= dt
        self.wait -= dt
        if self.wait < 0:
            self.wait = random.uniform(380, 700)
            soap = random.random() < .24
            name = 'items/item_soap' if soap else 'items/food_' + random.choice(['rat', 'bread', 'pelmeni', 'sprats', 'cake', 'noodles'])
            self.drops.append({'x': random.uniform(20, 300), 'y': -20.0, 'soap': soap, 'img': name, 'v': random.uniform(75, 125)})
        for d in self.drops[:]:
            d['y'] += d['v'] * dt / 1000
            if 196 < d['y'] < 222 and abs(d['x'] - self.px) < 30:
                self.score = max(0, self.score - 3) if d['soap'] else self.score + 1
                self.game.audio.play('no' if d['soap'] else 'poke')
                self.drops.remove(d)
            elif d['y'] > 260:
                self.drops.remove(d)

    def draw(self, surf):
        surf.blit(assets.image('room/apartment'), (0, 0), (160, 150, 320, 240))
        veil = pygame.Surface((320, 240), pygame.SRCALPHA)
        veil.fill((20, 8, 20, 115))
        surf.blit(veil, (0, 0))
        for d in self.drops:
            surf.blit(assets.image(d['img']), (d['x'] - 16, d['y'] - 16))
        surf.fill((28, 16, 12), (self.px - 30, 212, 60, 12))
        surf.fill((228, 230, 238), (self.px - 28, 214, 56, 6))
        surf.fill((184, 188, 200), (self.px - 20, 220, 40, 4))

    @property
    def over(self):
        return self.left <= 0

    def coins(self):
        return min(40, int(self.score * 1.5))

class Pairs:
    """Карточки 4x3; рисует и принимает нажатия интерфейс."""
    def __init__(self, game):
        self.game = game
        ids = ['rat', 'bread', 'soup', 'kissel', 'sprats', 'cake'] * 2
        random.shuffle(ids)
        self.deck, self.open, self.found = ids, [], set()
        self.moves, self.wait, self.over, self.score = 0, 0, False, 0

    def flip(self, i):
        if self.wait > 0 or i in self.found or i in self.open:
            return
        self.open.append(i)
        self.game.audio.play('click')
        if len(self.open) < 2:
            return
        self.moves += 1
        a, b = self.open
        if self.deck[a] == self.deck[b]:
            self.found |= {a, b}
            self.open = []
            self.game.audio.play('happy')
            if len(self.found) == 12:
                self.score, self.wait = max(1, 30 - self.moves), 600
        else:
            self.wait = 750

    def update(self, dt):
        if self.wait > 0:
            self.wait -= dt
            if self.wait <= 0:
                self.open = []
                if len(self.found) == 12:
                    self.over = True

    def coins(self):
        return max(6, 36 - (self.moves - 6) * 3)

CLASSES = {'roach': RoachHunt, 'catch': CatchLunch, 'pairs': Pairs}
