"""Состояние, баланс, сон, камера и игровой цикл."""
import sys
import pygame
from . import assets, save, minigames
from .audio import Audio
from .player import Player
from .apartment import Apartment
from .ui import UI

DAY = 240000
MIN_W, MIN_H = 640, 540

class Game:
    def __init__(self):
        pygame.display.init()
        pygame.font.init()
        self.options = save.options()
        pygame.display.set_caption('Влад Диор Армани')
        self.window = None
        self.apply_screen()
        pygame.display.set_icon(assets.image('items/food_rat'))
        self.audio = Audio(self.options)
        self.world = pygame.Surface((640, 480)).convert()
        self.state = save.fresh()
        self.ui = UI(self)
        self.player = Player(self)
        self.apartment = Apartment()
        self.cam = (0.0, 0.0, 1.0)
        self.stage = self.screen.get_rect()
        self.in_menu, self.running = True, True
        self.slept, self.rested, self.save_in = 0, False, 0
        self.to_menu()

    # ---------- окно ----------
    def apply_screen(self):
        if self.options['fullscreen']:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            desk = pygame.display.get_desktop_sizes()[0]
            size = self.window or (min(1280, desk[0] - 40), min(800, desk[1] - 90))
            self.screen = pygame.display.set_mode((max(MIN_W, size[0]), max(MIN_H, size[1])), pygame.RESIZABLE)

    # ---------- состояние ----------
    def to_menu(self):
        self.commit()
        self.ui.close()
        self.in_menu = True
        self.state = save.load() or save.fresh()
        self.state['sleeping'] = False
        self.player.reset()

    def start(self, state):
        self.ui.close()
        self.state, self.in_menu = state, False
        self.slept, self.rested = 0, False
        self.player.reset()
        self.commit()
        if not state['sleeping']:
            new = state['day'] == 1 and state['day_time'] < 1000
            self.player.react('joy', 'Здарова! Я Влад. Корми.' if new else 'О, вернулся! А пожрать принёс?', 'happy')

    def commit(self):
        if getattr(self, 'in_menu', True) is False:
            save.store(self.state)

    def change(self, **delta):
        for k, v in delta.items():
            self.state[k] = max(0, min(100, self.state[k] + v))
        self.commit()

    def sleep(self):
        if self.player.busy:
            self.ui.toast('Дай доесть!')
            return False
        if self.state['energy'] > 95:
            self.player.react('angry', 'Не хочу спать! Я бодр как таракан.', 'no')
            return False
        self.state['sleeping'] = True
        self.slept, self.rested = 0, False
        self.player.play('sleep')
        self.player.say('Спокойной ночи, Геннадий…', 2500)
        self.audio.play('sleep')
        self.commit()
        return True

    def wake(self):
        s = self.state
        if not s['sleeping']:
            return False
        s['sleeping'] = False
        self.player.anim = 'idle'
        if self.slept > 8000:
            s['day'] += 1
            s['day_time'] = 0
        if s['energy'] < 60:
            self.change(mood=-8)
            self.player.react('angry', 'Кто разбудил?! Мне снилась крыса!', 'angry')
        else:
            self.player.react('joy', 'Выспался! Где мой хлеб с майонезом?', 'happy')
        self.commit()
        return True

    def start_game(self, gid):
        if self.state['sleeping']:
            self.ui.toast('Влад спит. Сначала разбуди его')
            return False
        if self.state['energy'] < 8:
            self.ui.toast('Нет сил играть. Уложи Влада спать')
            self.audio.play('no')
            return False
        self.change(energy=-8, hunger=3)
        self.ui.mini, self.ui.result = (gid, minigames.CLASSES[gid](self)), None
        return True

    def finish_game(self):
        gid, play = self.ui.mini
        p, score, coins = self.state['games'][gid], play.score, play.coins()
        record = score > p['best']
        p['plays'] += 1
        p['best'] = max(p['best'], score)
        self.state['coins'] += coins
        self.ui.result = (score, coins, record)
        self.change(mood=10 if coins else -3)
        self.audio.play('coin' if coins else 'sad')

    def tick(self, dt):
        s, k = self.state, dt / 1000
        if s['sleeping']:
            self.slept += dt
            s['energy'] = min(100, s['energy'] + 2.4 * k)
            s['hunger'] = min(100, s['hunger'] + .08 * k)
            if s['energy'] >= 100 and not self.rested:
                self.rested = True
                self.ui.toast('Энергия полная — можно будить')
        else:
            s['hunger'] = min(100, s['hunger'] + .22 * k)
            s['energy'] = max(0, s['energy'] - .09 * k)
            s['mood'] = max(0, s['mood'] - (.07 + (.16 if s['hunger'] > 70 else 0) + (.1 if s['energy'] < 20 else 0)) * k)
            s['day_time'] += dt
            if s['day_time'] >= DAY:
                s['day'] += 1
                s['day_time'] = 0
                self.ui.toast(f'Наступил день {s["day"]}')

    def update(self, dt):
        if not self.in_menu:
            self.tick(dt)
            self.player.update(dt)
            self.save_in -= dt
            if self.save_in < 0:
                self.save_in = 3000
                self.commit()
            if self.ui.mini and not self.ui.result:
                play = self.ui.mini[1]
                play.update(dt)
                if play.over:
                    self.finish_game()
        self.apartment.update(dt, self.state['sleeping'])
        self.ui.toast_t = max(0, self.ui.toast_t - dt)

    # ---------- отрисовка ----------
    def to_screen(self, x, y):
        cx, cy, s = self.cam
        return int((x - cx) * s + self.stage.x), int((y - cy) * s + self.stage.y)

    def to_world(self, x, y):
        cx, cy, s = self.cam
        return (x - self.stage.x) / s + cx, (y - self.stage.y) / s + cy

    def scene(self, stage):
        w, a = self.world, self.apartment
        w.blit(assets.image('room/apartment'), (0, 0))
        a.critters(w)
        if self.has_fungus():
            w.blit(assets.image('room/fungus'), (0, 0))
        if not self.in_menu:
            self.player.draw(w)
        a.flies(w, self.state['outfit'])
        a.light(w)
        a.zzz(w)
        cw, ch = stage.size
        s = max(cw / 640, ch / 480, min(cw / 330, ch / 250))
        s = min(s, cw / 230, ch / 215)
        vw, vh = cw / s, ch / s
        cx = 320 - vw / 2 if vw >= 640 else max(0, min(640 - vw, 320 - vw / 2))
        cy = 240 - vh / 2 if vh >= 480 else max(0, min(480 - vh, (270 if self.in_menu else 295) - vh / 2))
        self.cam = (cx, cy, s)
        area = pygame.Rect(int(cx), int(cy), int(vw) + 2, int(vh) + 2)
        # если окно шире комнаты, по краям продолжаем её отражением, без чёрных полос
        piece = pygame.Surface(area.size)
        piece.blit(w, (-area.x, -area.y))
        if area.x < 0 or area.right > 640:
            flipped = pygame.transform.flip(w, True, False)
            piece.blit(flipped, (-640 - area.x, -area.y))
            piece.blit(flipped, (640 - area.x, -area.y))
        big = pygame.transform.scale(piece, (round(area.w * s), round(area.h * s)))
        self.screen.set_clip(stage)
        self.screen.blit(big, (stage.x + round((area.x - cx) * s), stage.y + round((area.y - cy) * s)))
        self.screen.set_clip(None)

    def draw(self):
        scr, ui = self.screen, self.ui
        w, h = scr.get_size()
        ui.u = max(.8, min(2.0, min(w / 1100, h / 720)))
        ui.hits, ui.clip_overflow, ui.game_rect, ui.modal_rect = [], [], None, None
        scr.fill((42, 26, 16))
        top = 0 if self.in_menu else ui.hud(pygame.Surface((w, h)), w)
        self.stage = pygame.Rect(0, top, w, h - top)
        ui.hits = []
        self.scene(self.stage)
        if self.in_menu:
            ui.main_menu(scr, w, h)
        else:
            ui.hud(scr, w)
            ui.stage_overlay(scr, self.stage)
        if ui.panel:
            ui.modal(scr, scr.get_rect())
        ui.draw_toast(scr, w, h)

    def has_fungus(self):
        return not self.in_menu and bool(self.state['items'].get('fungus'))

    # ---------- ввод ----------
    def click_world(self, pos):
        s = self.state
        x, y = self.to_world(*pos)
        on_vlad = (140 < x < 298 and 245 < y < 320) if s['sleeping'] else (290 < x < 350 and 225 < y < 380)
        if on_vlad:
            self.player.poke()
        elif self.has_fungus() and not s['sleeping'] and 224 < x < 266 and 306 < y < 373:
            self.player.say('Аркадий, не пялься. Да, это я тебя купил.')
        elif self.apartment.scare(x, y):
            self.audio.play('squeak')
            if not s['sleeping'] and not self.player.busy:
                self.player.react('surprise', 'Не трогай Геннадия! Он тут прописан.')
        elif s['sleeping']:
            return
        elif 442 < x < 518 and 178 < y < 338:
            self.player.say('Шкаф как шкаф. Открывай кнопкой сверху.')
        elif 372 < x < 432 and 268 < y < 345:
            self.player.say('Опять показывают снег. Люблю эту передачу.')
        elif y > 330:
            self.player.react('angry', 'Мусор не трогать! Это коллекция.', 'no')

    def handle(self, e):
        ui = self.ui
        if e.type == pygame.QUIT:
            self.quit()
        elif e.type == pygame.VIDEORESIZE and not self.options['fullscreen']:
            self.window = (e.w, e.h)
            if e.w < MIN_W or e.h < MIN_H:
                self.apply_screen()
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_F11:
                self.options['fullscreen'] = not self.options['fullscreen']
                save.store_options(self.options)
                self.apply_screen()
            elif e.key == pygame.K_ESCAPE and ui.panel:
                ui.close()
            elif ui.mini and hasattr(ui.mini[1], 'key'):
                ui.mini[1].key(e.key)
        elif e.type == pygame.MOUSEWHEEL and ui.panel:
            ui.scroll = max(0, min(ui.max_scroll, ui.scroll - e.y * 60))
        elif e.type == pygame.MOUSEMOTION:
            ui.mouse = e.pos
            if ui.drag is not None:
                ui.scroll = max(0, min(ui.max_scroll, ui.scroll - e.rel[1]))
            self._mini('move', e.pos)
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            ui.mouse, ui.pressed = e.pos, True
            for rect, action, key in reversed(ui.hits):
                if rect.collidepoint(e.pos):
                    action()
                    return
            if ui.panel:
                if ui.game_rect and ui.game_rect.collidepoint(e.pos):
                    self._mini('down', e.pos)
                elif ui.modal_rect and ui.modal_rect.collidepoint(e.pos):
                    ui.drag = e.pos
                elif not ui.mini:
                    ui.close()
            elif not self.in_menu and self.stage.collidepoint(e.pos):
                self.click_world(e.pos)
        elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
            ui.pressed, ui.drag = False, None

    def _mini(self, method, pos):
        ui = self.ui
        if ui.mini and not ui.result and ui.game_rect and hasattr(ui.mini[1], method):
            r = ui.game_rect
            getattr(ui.mini[1], method)((pos[0] - r.x) * 320 / r.w, (pos[1] - r.y) * 240 / r.h)

    def quit(self):
        self.commit()
        self.running = False

    def step(self, dt, events):
        for e in events:
            self.handle(e)
        self.update(dt)
        self.draw()

    def run(self):
        clock = pygame.time.Clock()
        while self.running:
            dt = min(1000, clock.tick(40))
            self.step(dt, pygame.event.get())
            pygame.display.flip()
        self.commit()
        pygame.quit()
