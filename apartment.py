"""Квартира: фон, лампа, радио, тараканы, мухи, темнота сна. Ремонт не предусмотрен."""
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
        self.glow_bulb = self.sky_mask = None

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

    def radio(self, world):
        """Пока играет музыка: ноты, огоньки и волны от динамика."""
        beat = int(self.t // 240)
        for i in range(4):
            h = 2 + (beat * (i + 3) + i * 5) % 6
            world.fill((110, 240, 120), (391 + i * 4, 238 - h, 2, h))
        for i in range(3):
            if (beat + i) % 3 == 0:
                pygame.draw.arc(world, (255, 232, 150), (362 - i * 4, 228 - i * 4, 26 + i * 8, 22 + i * 8), 1.8, 4.4, 2)
        for i in range(3):
            k = (self.t / 1800 + i / 3) % 1
            x = int(372 + i * 12 + math.sin(k * 7 + i) * 7)
            y = int(224 - k * 46)
            color = ((255, 224, 110), (140, 220, 255), (255, 150, 200))[i]
            world.fill((20, 12, 10), (x - 1, y + 5, 7, 6)); world.fill(color, (x, y + 6, 5, 4))
            world.fill(color, (x + 4, y - 3, 2, 10)); world.fill(color, (x + 6, y - 3, 3, 3))

    def garland(self, world):
        """Гирлянда под потолком и огоньки на ёлке."""
        colors = ((255, 70, 70), (90, 230, 110), (255, 220, 80), (90, 170, 255))
        beat = int(self.t // 450)
        bulbs = []
        for x0 in range(20, 560, 90):
            pts = [(x0 + i * 9, 160 + round(math.sin(i / 10 * math.pi) * 13)) for i in range(11)]
            pygame.draw.lines(world, (20, 30, 18), False, pts)
            bulbs += pts[1::3]
        bulbs += [(139, 327), (156, 345), (137, 362), (158, 367)]
        for i, (x, y) in enumerate(bulbs):
            color = colors[i % 4]
            if (i + beat) % 3:
                if self.glow_bulb is None:
                    self.glow_bulb = {}
                if color not in self.glow_bulb:
                    self.glow_bulb[color] = _radial(9, color, 90, 0)
                world.blit(self.glow_bulb[color], (x - 9, y - 6))
            else:
                color = tuple(c // 3 for c in color)
            world.fill((30, 24, 16), (x - 1, y, 3, 2))
            world.fill(color, (x - 2, y + 2, 5, 5))

    def snow(self, world):
        """Снег за окном идёт всегда: рисуется только там, где на картинке небо."""
        area = pygame.Rect(322, 150, 70, 82)
        if self.sky_mask is None:
            sky = assets.image('room/sky_day').subsurface(area)
            self.sky_mask = pygame.mask.from_surface(sky, 1).to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))
        layer = pygame.Surface(area.size, pygame.SRCALPHA)
        for i in range(70):
            speed = 9 + i % 5 * 4
            y = (i * 37 + self.t * speed / 1000) % (area.h + 4) - 2
            x = (i * 53 + math.sin(self.t / 900 + i) * 4) % area.w
            big = 2 if i % 7 == 0 else 1
            layer.fill((250, 252, 255, 255 if i % 3 else 190), (int(x), int(y), big, big))
        layer.blit(self.sky_mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        world.blit(layer, area)

    def flies(self, world, outfit):
        spots = [(545, 340), (500, 345)] + ([(320, 240), (305, 290)] if outfit == 'rags' else [])
        for i, (x, y) in enumerate(spots):
            a = self.t / 260 + i * 2.1
            fx, fy = int(x + math.sin(a) * 18 + math.sin(a * 2.7) * 5), int(y + math.cos(a * 1.6) * 11)
            world.fill((18, 12, 8), (fx, fy, 2, 2))
            if int(self.t // 60) % 2:
                world.fill((190, 200, 215), (fx - 2, fy - 1, 2, 1))
                world.fill((190, 200, 215), (fx + 2, fy - 1, 2, 1))

    def light(self, world, daylight=(1.0, (0, 0, 0, 0))):
        if self.gloom is None:
            self.gloom = pygame.Surface((640, 480), pygame.SRCALPHA)
            self.gloom.fill((20, 8, 24, 150))
            spot = _radial(330, (20, 9, 27), 0, 150, .1)
            self.gloom.fill((0, 0, 0, 0), spot.get_rect(center=(295, 285)).clip(self.gloom.get_rect()))
            self.gloom.blit(spot, spot.get_rect(center=(295, 285)))
            self.glow = _radial(95, (255, 215, 115), 105, 0)
            self.moon = _radial(190, (90, 120, 220), 56, 0)
        strength, tint = daylight
        self.gloom.set_alpha(int(255 * strength))
        world.blit(self.gloom, (0, 0))
        if tint[3]:
            wash = pygame.Surface((640, 480), pygame.SRCALPHA)
            wash.fill(tint)
            world.blit(wash, (0, 0))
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
