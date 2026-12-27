"""Квартира: фон, лампа, телевизор, тараканы, мухи, темнота сна. Ремонт не предусмотрен."""
import math, random
import pygame
from . import assets

class Roach:
    def __init__(self):
        self.x, self.y = random.uniform(40, 600), random.uniform(345, 470)
        self.a, self.speed = random.uniform(0, 6.28), 18
        self.pause = self.turn = self.flee = self.f = 0

    def update(self, dt):
        s = dt / 1000
        self.flee = max(0, self.flee - dt)
        if self.pause > 0 and not self.flee:
            self.pause -= dt
            return
        self.turn -= dt
        if self.turn < 0:
            self.turn = random.uniform(400, 1800)
            self.a += random.uniform(-1.2, 1.2)
            self.speed = random.uniform(12, 42)
            if random.random() < .2:
                self.pause = random.uniform(600, 2400)
        v = 120 if self.flee else self.speed
        self.x += math.cos(self.a) * v * s
        self.y += math.sin(self.a) * v * s
        if not 12 <= self.x <= 628:
            self.a, self.x = math.pi - self.a, min(628, max(12, self.x))
        if not 330 <= self.y <= 474:
            self.a, self.y = -self.a, min(474, max(330, self.y))
        self.f += dt * (3 if self.flee else 1)

    def image(self, size=1):
        frame = assets.image('room/roach').subsurface(((int(self.f // 110) % 2) * 18, 0, 18, 12))
        if size != 1:
            frame = pygame.transform.scale_by(frame, size)
        return pygame.transform.rotate(frame, -math.degrees(self.a))

def _radial(radius, color, inner, outer, start=0.0):
    """Круговой градиент: alpha от inner в центре (до start) к outer на краю."""
    surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    surf.fill((*color, outer))
    for r in range(radius, 0, -3):
        k = max(0, (r / radius - start) / (1 - start))
        pygame.draw.circle(surf, (*color, int(inner + (outer - inner) * k)), (radius, radius), r)
    return surf

class Apartment:
    def __init__(self):
        self.roaches = [Roach() for _ in range(7)]
        self.t = self.dark = self.flicker = self.zt = 0
        self.z = []
        self.gloom = self.glow = self.moon = None

    def update(self, dt, sleeping):
        self.t += dt
        for r in self.roaches:
            r.update(dt)
        self.dark += ((1 if sleeping else 0) - self.dark) * min(1, dt / 500)
        if self.flicker > 0:
            self.flicker -= dt
        elif random.random() < dt / 6000:
            self.flicker = random.uniform(90, 310)
        if sleeping:
            self.zt -= dt
            if self.zt < 0:
                self.zt = 900
                self.z.append([198.0, 262.0, 0])
        for z in self.z:
            z[2] += dt
            z[0] += dt * .012
            z[1] -= dt * .022
        self.z = [z for z in self.z if z[2] < 2800 and sleeping]

    def scare(self, x, y):
        for r in self.roaches:
            if math.hypot(r.x - x, r.y - y) < 14:
                r.flee, r.a = 1400, math.atan2(r.y - y or 1, r.x - x or 1)
                return True
        return False

    def critters(self, world):
        for r in self.roaches:
            img = r.image()
            world.blit(img, img.get_rect(center=(int(r.x), int(r.y))))
        n = int(self.t // 120)
        for i in range(14):
            world.fill((150, 190, 185), (384 + (n * 7 + i * 13) % 26, 278 + (n * 11 + i * 5) % 21, 2, 1))

    def flies(self, world, outfit):
        spots = [(545, 340), (500, 345)] + ([(320, 240), (305, 290)] if outfit == 'rags' else [])
        for i, (x, y) in enumerate(spots):
            a = self.t / 260 + i * 2.1
            fx, fy = int(x + math.sin(a) * 18 + math.sin(a * 2.7) * 5), int(y + math.cos(a * 1.6) * 11)
            world.fill((18, 12, 8), (fx, fy, 2, 2))
            if int(self.t // 60) % 2:
                world.fill((190, 200, 215), (fx - 2, fy - 1, 2, 1))
                world.fill((190, 200, 215), (fx + 2, fy - 1, 2, 1))

    def light(self, world):
        if self.gloom is None:
            self.gloom = pygame.Surface((640, 480), pygame.SRCALPHA)
            self.gloom.fill((20, 8, 24, 150))
            spot = _radial(330, (20, 9, 27), 0, 150, .1)
            self.gloom.fill((0, 0, 0, 0), spot.get_rect(center=(295, 285)).clip(self.gloom.get_rect()))
            self.gloom.blit(spot, spot.get_rect(center=(295, 285)))
            self.glow = _radial(95, (255, 215, 115), 105, 0)
            self.moon = _radial(190, (90, 120, 220), 56, 0)
        world.blit(self.gloom, (0, 0))
        if self.flicker > 0 and int(self.t // 45) % 2:
            shade = pygame.Surface((640, 480), pygame.SRCALPHA)
            shade.fill((10, 4, 16, 40))
            world.blit(shade, (0, 0))
        elif self.dark < .98:
            self.glow.set_alpha(int(255 * (1 - self.dark)))
            world.blit(self.glow, self.glow.get_rect(center=(268, 201)))
        if self.dark > .01:
            night = pygame.Surface((640, 480), pygame.SRCALPHA)
            night.fill((8, 10, 38, int(172 * self.dark)))
            world.blit(night, (0, 0))
            self.moon.set_alpha(int(255 * self.dark))
            world.blit(self.moon, self.moon.get_rect(center=(340, 260)))

    def zzz(self, world):
        for x, y, age in self.z:
            f = assets.font(16 if age < 1000 else 24)
            for color, off in (((16, 22, 60), 1), ((216, 232, 255), 0)):
                img = f.render('Z', False, color)
                img.set_alpha(int(255 * min(1, (2800 - age) / 700)))
                world.blit(img, (int(x) + off - 4, int(y) + off - 12))
