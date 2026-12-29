"""Смена в магазине (до 5 минут): покупатели, крыса и подростки с телефонами."""
import math, random
import pygame
from . import assets

SHIFT_MS = 300000
MAX_PAY = 220              # потолок выручки за смену (плюс премия 20)
TEEN_PATIENCE = 12000
GOODS = {
    'bread': ('Хлеб', 'items/food_bread'), 'milk': ('Молоко', 'items/goods_milk'), 'sausage': ('Колбаса', 'items/goods_sausage'),
    'mayo': ('Майонез', 'items/goods_mayo'), 'pelmeni': ('Пельмени', 'items/food_pelmeni'), 'sprats': ('Шпроты', 'items/food_sprats'),
    'noodles': ('Лапша', 'items/food_noodles'), 'cake': ('Торт', 'items/food_cake'), 'kvass': ('Квас', 'items/item_kvass'),
}
THANKS = ['Пакет нужен?', 'Карта есть? И не надо.', 'Приходите ещё. Или нет.', 'Сдачу крысами возьмёте?']
MISTAKES = ['Ой, это не то.', 'Ценник врал!', 'Я стажёр!', 'Сами ищите!']
SHOUTS = ['Убрал телефон!', 'Я не контент!', 'Кыш от кассы!', 'Маме расскажу!', 'Швабру видел?!', 'Лайк себе поставь!']

class Shift:
    def __init__(self, game):
        self.game = game
        self.left, self.served, self.mistakes, self.earned = SHIFT_MS, 0, 0, 0
        self.wait = self.clock = 0
        self.customer = -1
        self.event = None                         # None, 'rat' или 'teens'
        self.next_event, self.event_in = 'rat', random.uniform(18000, 25000)
        self.rats, self.chased, self.videos = 0, 0, 0
        self.next_customer()

    # ---------- покупатели ----------
    def next_customer(self):
        self.customer = random.choice([i for i in range(4) if i != self.customer])
        self.order = random.sample(list(GOODS), 2 if self.served >= 5 and random.random() < .5 else 1)
        self.size = len(self.order)
        self.patience = self.max_patience = max(5000, 9000 - self.served * 150) + 1500 * (self.size - 1)
        self.enter, self.wait = 1.0, 0
        self.new_choices()

    def new_choices(self):
        others = random.sample([g for g in GOODS if g != self.order[0]], 3)
        self.choices = others + [self.order[0]]
        random.shuffle(self.choices)

    def pick(self, good):
        if self.event or self.wait > 0 or self.over or good not in self.choices:
            return
        player, audio = self.game.player, self.game.audio
        if good != self.order[0]:
            self.mistakes += 1
            self.patience -= 2000
            player.react('angry', random.choice(MISTAKES), 'no')
            return
        self.order.pop(0)
        if self.order:
            audio.play('click')
            self.new_choices()
            return
        self.served += 1
        self.earned = min(MAX_PAY, self.earned + 2 + (self.size - 1))
        player.react('joy', random.choice(THANKS), 'coin')
        self.wait = 900             # пока пробивается чек

    # ---------- события ----------
    def start_event(self, kind):
        self.event = kind
        self.mop = 0
        if kind == 'rat':
            self.rat = {'x': 200.0, 'y': 380.0, 'vx': 75.0, 'vy': 28.0, 'hits': 0, 'time': 11000, 'jerk': 0}
            self.game.player.react('surprise', 'КРЫСА! Держи ужин!', 'squeak')
        else:
            self.teens = [{'img': 0, 'x': 176.0, 'hp': 3, 'push': 0}, {'img': 1, 'x': 404.0, 'hp': 3, 'push': 0}]
            self.teen_time, self.likes, self.flash = TEEN_PATIENCE, 0, 0
            self.game.player.react('angry', 'Э! Меня не снимать!', 'angry')

    def end_event(self):
        self.next_event = 'teens' if self.event == 'rat' else 'rat'
        self.event = None
        self.event_in = random.uniform(28000, 42000)
        self.patience = self.max_patience            # покупатель подождал

    def click(self, x, y):
        game = self.game
        if self.event == 'rat':
            r = self.rat
            if abs(x - r['x']) > 28 or abs(y - r['y']) > 22:
                return
            r['hits'] += 1
            if r['hits'] < 3:
                r['vx'] = -r['vx'] * 1.3
                r['vy'] = random.choice((-1, 1)) * random.uniform(30, 70)
                game.audio.play('squeak')
                game.player.react('surprise', ('Схватил за хвост!', 'Почти поймал!')[r['hits'] - 1])
            else:
                self.rats += 1
                game.state['raw_rats'] += 1
                game.commit()
                game.player.react('joy', 'Попалась! Вечером в кляр.', 'happy')
                game.ui.toast('Крыса отправлена в инвентарь')
                self.end_event()
        elif self.event == 'teens':
            for t in self.teens:
                if t['hp'] > 0 and t['x'] <= x <= t['x'] + 64 and 290 <= y <= 420:
                    t['hp'] -= 1
                    t['push'] = 260
                    self.mop = 420
                    game.player.react('angry', random.choice(SHOUTS), 'hit')
                    break
            if all(t['hp'] <= 0 for t in self.teens):
                self.chased += 1
                game.change(mood=8)
                game.player.react('joy', 'Вот так! Без хайпа!', 'happy')
                game.ui.toast('Подростки сбежали. Настроение выше')
                self.end_event()

    def update_event(self, dt):
        s = dt / 1000
        if self.event == 'rat':
            r = self.rat
            r['time'] -= dt
            r['jerk'] -= dt
            if r['jerk'] < 0:
                r['jerk'] = random.uniform(350, 900)
                r['vy'] = random.uniform(-55, 55)
            r['x'] += r['vx'] * s
            r['y'] += r['vy'] * s
            if not 195 <= r['x'] <= 445:
                r['vx'], r['x'] = -r['vx'], max(195, min(445, r['x']))
            if not 355 <= r['y'] <= 412:
                r['vy'], r['y'] = -r['vy'], max(355, min(412, r['y']))
            if r['time'] <= 0:
                self.game.player.react('sad', 'Сбежала… Был бы ужин.', 'sad')
                self.end_event()
        else:
            self.teen_time -= dt
            self.likes += dt * .09
            self.flash -= dt
            if self.flash < -1100:
                self.flash = 90
                self.game.audio.play('click')
            for t in self.teens:
                t['push'] = max(0, t['push'] - dt)
            if self.game.player.anim == 'idle':
                self.game.player.play('angry')
            if self.teen_time <= 0:
                self.videos += 1
                self.earned = max(0, self.earned - 10)
                self.game.change(mood=-12)
                self.game.player.react('sad', 'Всё. Я теперь мем.', 'sad')
                self.game.ui.toast('Ролик улетел в сеть: −10 монет')
                self.end_event()

    # ---------- ход смены ----------
    def update(self, dt):
        self.left -= dt
        self.clock += dt
        self.mop = max(0, getattr(self, 'mop', 0) - dt)
        if self.event:
            self.update_event(dt)
            return
        self.enter = max(0, self.enter - dt / 300)
        self.event_in -= dt
        if self.event_in <= 0 and self.wait <= 0 and self.left > 12000:
            self.start_event(self.next_event)
            return
        if self.wait > 0:
            self.wait -= dt
            if self.wait <= 0:
                self.next_customer()
            return
        self.patience -= dt
        if self.patience <= 0:
            self.mistakes += 1
            self.game.player.react('sad', 'Ушёл и даже не попрощался.', 'sad')
            self.next_customer()

    @property
    def over(self):
        return self.left <= 0

    def pay(self):
        """Выручка плюс премия за смену почти без ошибок."""
        return self.earned + (20 if self.served >= 20 and self.mistakes <= 2 else 0)

    # ---------- отрисовка ----------
    def draw(self, world):
        world.blit(assets.image('room/store'), (0, 0))
        self.game.player.draw(world)
        if self.mop:                                  # Влад машет шваброй
            ang = math.sin(self.clock / 55) * .7 - .2
            x0, y0 = 345, 325
            x1, y1 = x0 + math.sin(ang) * 80, y0 - math.cos(ang) * 80
            pygame.draw.line(world, (40, 24, 12), (x0, y0), (x1, y1), 5)
            pygame.draw.line(world, (176, 124, 68), (x0, y0), (x1, y1), 3)
            for i in range(-12, 13, 3):
                pygame.draw.line(world, (190, 196, 204), (x1, y1), (x1 + i, y1 - 12 + abs(i) // 2), 2)
        world.blit(assets.image('room/counter'), (0, 0))
        if self.event == 'teens':
            self.draw_teens(world)
            return
        x = 386 + int(self.enter * 140)
        y = 298 + (1 if (self.clock // 500) % 2 else 0)
        world.blit(assets.image(f'room/customer{self.customer}'), (x, y))
        if self.event == 'rat':
            r = self.rat
            frame = assets.image('room/rat').subsurface(((int(self.clock // 90) % 2) * 40, 0, 40, 22))
            if r['vx'] < 0:
                frame = pygame.transform.flip(frame, True, False)
            pygame.draw.ellipse(world, (20, 30, 60), (r['x'] - 17, r['y'] + 8, 34, 6))
            world.blit(frame, (int(r['x']) - 20, int(r['y']) - 11))
        elif self.order and not self.enter:
            w = 40 * len(self.order) + 8
            box = pygame.Rect(x + 32 - w // 2, 250, w, 44)
            pygame.draw.rect(world, (255, 248, 228), box)
            pygame.draw.rect(world, (28, 16, 12), box, 2)
            pygame.draw.polygon(world, (28, 16, 12), [(x + 27, 293), (x + 37, 293), (x + 32, 299)])
            for i, good in enumerate(self.order):
                world.blit(assets.image(GOODS[good][1]), (box.x + 8 + i * 40, box.y + 4))
                if i:
                    world.fill((120, 100, 80), (box.x + 4 + i * 40, box.y + 8, 1, 28))
            k = max(0, self.patience / self.max_patience)
            pygame.draw.rect(world, (28, 16, 12), (box.x, box.y - 8, box.w, 6))
            color = (88, 160, 56) if k > .5 else (216, 154, 32) if k > .25 else (200, 60, 40)
            pygame.draw.rect(world, color, (box.x + 1, box.y - 7, int((box.w - 2) * k), 4))

    def draw_teens(self, world):
        for t in self.teens:
            if t['hp'] <= 0:
                continue
            side = -1 if t['img'] == 0 else 1
            x = int(t['x'] + side * (t['push'] / 26 + (3 - t['hp']) * 3))
            world.blit(assets.image(f'room/teen{t["img"]}'), (x, 298 + (int(self.clock // 300 + t['img']) % 2) * 2))
            for i in range(3):                        # сколько раз ещё шугнуть
                pygame.draw.rect(world, (28, 16, 12), (x + 19 + i * 10, 292, 8, 6))
                if i < t['hp']:
                    pygame.draw.rect(world, (224, 64, 48), (x + 20 + i * 10, 293, 6, 4))
            if self.flash > 0:
                cx, cy = x + 32, 353
                for dx, dy in ((14, 0), (0, 14), (10, 10), (10, -10)):
                    pygame.draw.line(world, (255, 255, 240), (cx - dx, cy - dy), (cx + dx, cy + dy), 2)
