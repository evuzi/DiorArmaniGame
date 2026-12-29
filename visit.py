"""Гости из «Бобруйск знакомств»: зашёл, дал пять, перемотка на 3 часа и пошёл домой."""
import pygame
from . import assets, data, clock

WALK, HELLO, SKIP, BYE = 3000, 1600, 2800, 1600
FADE = 400
SKIP_AT = WALK + HELLO
LENGTH = WALK * 2 + HELLO + SKIP + BYE
HOURS = 3                      # столько игрового времени проходит за затемнением
DOOR, NEAR = 56, 208

class Visit:
    def __init__(self, game, gid):
        self.game, self.guest = game, data.GUESTS[gid]
        self.t, self.step, self.length = 0, 0, LENGTH
        self.skipped = False

    def update(self, dt):
        self.t += dt
        if not self.skipped and self.t >= SKIP_AT + FADE:      # экран уже тёмный
            self.skipped = True
            self.game.pass_time(clock.DAY * HOURS / 24)
        step = 0 if self.t < WALK else 1 if self.t < SKIP_AT + SKIP else 2
        if step != self.step:
            self.step = step
            if step == 1:
                self.game.player.react('joy', 'Здарова! Держи!')
                self.game.audio.play('hit')
            else:
                self.game.player.react('joy', 'Заходи ещё!')

    @property
    def dark(self):
        """Насколько тёмный экран: 0 — светло, 1 — темно."""
        inside = self.t - SKIP_AT
        if not 0 < inside < SKIP:
            return 0.0
        return min(1.0, inside / FADE, (SKIP - inside) / FADE)

    @property
    def over(self):
        return self.t >= self.length

    @property
    def x(self):
        """Гость идёт от двери к Владу, потом обратно."""
        back = self.length - WALK
        if self.t < WALK:
            return DOOR + (NEAR - DOOR) * self.t / WALK
        if self.t > back:
            return NEAR - (NEAR - DOOR) * min(1, (self.t - back) / WALK)
        return NEAR

    @property
    def guest_line(self):
        return self.guest['lines'][self.step] if self.t >= 600 else ''

    def draw(self, world):
        walking = self.t < WALK or self.t > self.length - WALK
        bob = int(self.t // 140) % 2 * 3 if walking else 0
        world.blit(assets.image(f'room/guest{self.guest["id"]}'), (int(self.x), 232 - bob))
        if not walking and self.t < SKIP_AT:          # «дай пять»
            x, y = int(self.x) + 70, 300
            sleeve = ((44, 44, 56), (224, 140, 48), (36, 144, 156))[self.guest['id']]
            for color, width in (((28, 16, 12), 12), (sleeve, 8)):
                pygame.draw.line(world, color, (x - 6, y + 10), (x + 14, y - 3), width)
            pygame.draw.circle(world, (28, 16, 12), (x + 19, y - 6), 7)
            pygame.draw.circle(world, (240, 188, 156), (x + 19, y - 6), 5)
            for dx, dy in ((0, -16), (12, -11), (-12, -11), (15, 1), (-15, 1)):
                pygame.draw.line(world, (255, 224, 110), (x + 20 + dx // 2, y - 8 + dy // 2), (x + 20 + dx, y - 8 + dy), 2)

def cards(game):
    result = []
    for g in data.GUESTS:
        picture = assets.image(f'room/guest{g["id"]}').subsurface((0, 0, 80, 66))
        picture = __import__('pygame').transform.scale_by(picture, 2)
        result.append({'title': f'{g["name"]}, {g["age"]}', 'text': g['about'], 'picture': picture,
                       'buttons': [('ПРИГЛАСИТЬ ДОМОЙ', lambda i=g['id']: game.invite(i), True, f'invite:{g["id"]}')]})
    return result
