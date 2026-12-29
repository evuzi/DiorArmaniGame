"""Интерфейс: кнопки, показатели, окна, меню, реплики. Всё пересчитывается под размер окна."""
import pygame
from . import assets, data, inventory, wardrobe, minigames, save, work, visit, telegram, clock, gena
from .audio import TRACKS

VERSION = '1.9'
INK, WOOD_D, WOOD, WOOD_L = (28,16,12), (63,36,20), (107,64,38), (168,116,72)
PAPER, PAPER_D, PAPER_L, GOLD = (236,220,180), (205,183,133), (255,246,218), (240,192,64)
NAV = [('games', 'ИГРЫ'), ('sleep', 'СОН'), ('inventory', 'ИНВЕНТАРЬ'), ('settings', 'НАСТРОЙКИ')]
TITLES = {'gena': 'ГЕННАДИЙ', 'race': 'ТАРАКАНЬИ БЕГА', 'food': 'ХОЛОДИЛЬНИК', 'shop': 'МАГАЗИН ОДЕЖДЫ', 'door': 'ДВЕРЬ', 'radio': 'РАДИО', 'games': 'ИГРЫ', 'wardrobe': 'ШКАФ', 'inventory': 'ИНВЕНТАРЬ', 'settings': 'НАСТРОЙКИ', 'confirm': 'НОВАЯ ИГРА', 'work': 'РАБОТА В «ДИКСИ»', 'payday': 'СМЕНА ОКОНЧЕНА',
          'phone': 'ТЕЛЕФОН', 'delivery': 'ДОСТАВКА ЕДЫ', 'dating': 'БОБРУЙСК ЗНАКОМСТВА'}
PHONE = ('phone', 'delivery', 'dating')

def wrap(text, font, width):
    lines, line = [], ''
    for word in text.split():
        probe = (line + ' ' + word).strip()
        if font.size(probe)[0] <= width:
            line = probe
            continue
        if line:
            lines.append(line)
        while font.size(word)[0] > width and len(word) > 1:       # очень длинное слово
            cut = len(word) - 1
            while cut > 1 and font.size(word[:cut])[0] > width:
                cut -= 1
            lines.append(word[:cut])
            word = word[cut:]
        line = word
    return lines + ([line] if line else [])

class UI:
    def __init__(self, game):
        self.game = game
        self.panel, self.tab, self.mini, self.result = None, 'mine', None, None
        self.scroll, self.max_scroll, self.drag = 0, 0, None
        self.toast_text, self.toast_t = '', 0
        self.bet = gena.BETS[0]
        self.hits = []            # (rect, действие, ключ) — заполняется при отрисовке
        self.clip_overflow = []   # подписи, не поместившиеся в кнопку (для самопроверки)
        self.u, self.mouse, self.pressed = 1, (-1, -1), False
        self.game_rect = self.modal_rect = None

    # ---------- общее ----------
    def font(self, k=1.0):
        return assets.font(max(16, int(round(20 * self.u * k / 2)) * 2))

    def toast(self, text):
        self.toast_text, self.toast_t = text, 2400

    def open(self, name):
        self.panel, self.mini, self.result, self.scroll = name, None, None, 0

    def close(self):
        self.panel = self.mini = self.result = None

    def text(self, surf, text, font, color, center=None, topleft=None, shadow=None):
        img = font.render(text, False, color)
        rect = img.get_rect(center=center) if center else img.get_rect(topleft=topleft)
        if shadow:
            surf.blit(font.render(text, False, shadow), rect.move(2, 2))
        surf.blit(img, rect)
        return rect

    def button(self, surf, rect, label, action, key, enabled=True, on=False, icon=None, stacked=False, clip=None, k=1.0, isz=0):
        rect = pygame.Rect(rect)
        live = rect if clip is None else rect.clip(clip)
        hover = enabled and live.collidepoint(self.mouse)
        down = hover and self.pressed
        face = GOLD if on else (255, 239, 194) if hover else PAPER
        if not enabled:
            face = (150, 144, 130)
        r = rect.move(0, 3 if down else -1 if hover else 0)
        pygame.draw.rect(surf, (20, 10, 6), r.move(0, 4))
        pygame.draw.rect(surf, face, r)
        pygame.draw.rect(surf, PAPER_L if enabled else (176, 170, 156), (r.x + 3, r.y + 3, r.w - 6, 3))
        pygame.draw.rect(surf, PAPER_D if enabled else (116, 110, 100), (r.x + 3, r.bottom - 7, r.w - 6, 4))
        pygame.draw.rect(surf, INK, r, 3)
        size = self.font(k).get_height()
        font = self.font(k)
        iw = 0
        if icon:
            iw = isz or 16 * max(1, int(size // 16))
        room = r.w - 12 - (0 if stacked or not iw else iw + 6)
        while font.size(label)[0] > room and size > 12:            # не даём подписи вылезти
            size -= 2
            font = assets.font(size)
        if font.size(label)[0] > room:
            self.clip_overflow.append(label)
        img = font.render(label, False, INK)
        if icon and stacked:
            total = iw + img.get_height()
            top = r.centery - total // 2 - 2
            surf.blit(assets.scaled(icon, iw, iw), (r.centerx - iw // 2, top))
            surf.blit(img, img.get_rect(midtop=(r.centerx, top + iw)))
        else:
            total = img.get_width() + (iw + 6 if icon else 0)
            x = r.centerx - total // 2
            if icon:
                surf.blit(assets.scaled(icon, iw, iw), (x, r.centery - iw // 2 - 2))
                x += iw + 6
            surf.blit(img, img.get_rect(midleft=(x, r.centery - 2)))
        if enabled and action and live.w > 0 and live.h > 0:
            self.hits.append((live, action, key))

    # ---------- верхняя панель ----------
    def hud(self, surf, w):
        u, s = self.u, self.game.state
        gap, fh = int(6 * u), self.font().get_height()
        cols = 4 if w >= 700 * u else 2
        bh = int(fh + 20 * u)
        full = min(w, int(1200 * u))
        x0 = (w - full) // 2
        bw = (full - gap * (cols + 1)) / cols
        rows_b = 4 // cols
        sc = 4 if w >= 700 * u else 2
        sh = int(fh + 24 * u)
        rows_s = 4 // sc
        height = gap + rows_b * (bh + gap) + rows_s * (sh + gap) + 4
        pygame.draw.rect(surf, WOOD_D, (0, 0, w, height))
        pygame.draw.rect(surf, INK, (0, height - 4, w, 4))
        for i, (name, label) in enumerate(NAV):
            if name == 'sleep' and s['sleeping']:
                label = 'ПОДЪЁМ'
            rect = (x0 + gap + (i % cols) * (bw + gap), gap + (i // cols) * (bh + gap), bw, bh)
            self.button(surf, rect, label, lambda n=name: self.nav(n), 'nav:' + name,
                        on=self.panel == name, icon='items/ui_' + name)
        sw = (full - gap * (sc + 1)) / sc
        top = gap + rows_b * (bh + gap)
        small = self.font(.85)
        stats = [('hunger', 'Голод'), ('mood', 'Настроение'), ('energy', 'Энергия'), ('coin', 'Монеты')]
        for i, (key, label) in enumerate(stats):
            r = pygame.Rect(x0 + gap + (i % sc) * (sw + gap), top + (i // sc) * (sh + gap), sw, sh)
            pygame.draw.rect(surf, (42, 23, 12), r)
            pygame.draw.rect(surf, INK, r, 2)
            isz = 16 * max(1, int(sh // 20))
            surf.blit(assets.scaled('items/ui_' + key, isz, isz), (r.x + 6, r.centery - isz // 2))
            tx, tw = r.x + isz + 14, r.w - isz - 22
            self.text(surf, label, small, PAPER, topleft=(tx, r.y + 3))
            if key == 'coin':
                value = small.render(str(s['coins']), False, GOLD)
                surf.blit(value, value.get_rect(topright=(tx + tw, r.y + 3)))
                continue
            v = round(s[key])
            num = small.render(str(v), False, PAPER)
            surf.blit(num, num.get_rect(topright=(tx + tw, r.y + 3)))
            good = 100 - v if key == 'hunger' else v
            color = (200, 60, 40) if good < 25 else (216, 154, 32) if good < 55 else (88, 160, 56)
            bar = pygame.Rect(tx, r.bottom - int(10 * u) - 4, tw, int(10 * u))
            pygame.draw.rect(surf, (19, 10, 5), bar)
            pygame.draw.rect(surf, color, (bar.x, bar.y, bar.w * v / 100, bar.h))
            pygame.draw.rect(surf, INK, bar, 2)
        return height

    def nav(self, name):
        g = self.game
        g.audio.play('click')
        if g.shift and name != 'settings':
            self.toast('Ты на смене! Сначала доработай')
        elif g.visit and name != 'settings':
            self.toast('У тебя гости! Подожди')
        elif name == 'sleep':
            self.close()
            g.wake() if g.state['sleeping'] else g.sleep()
        else:
            self.open(name)

    # ---------- поверх сцены ----------
    def stage_overlay(self, surf, stage):
        g, u = self.game, self.u
        stamp = f'День {g.state["day"]} · {clock.text(g.state)}'
        if not g.shift:
            stamp += f' · {clock.name(g.state)}'
        day = self.font(.9).render(stamp, False, PAPER)
        box = day.get_rect(topleft=(stage.x + 14, stage.y + 10))
        pygame.draw.rect(surf, INK, box.inflate(16, 8))
        surf.blit(day, box)
        if g.shift:
            self.work_overlay(surf, stage)
        elif g.visit:
            self.visit_overlay(surf, stage)
        elif not g.state['sleeping']:
            bw, bh = int(250 * u), int(self.font().get_height() + 22 * u)
            self.button(surf, (stage.right - bw - 10, stage.bottom - bh - 12, bw, bh), 'ДОСТАТЬ ТЕЛЕФОН', g.open_phone, 'phone')
        if g.player.speech and not (g.visit and g.visit.dark):
            sleeping = g.state['sleeping']
            x, y = g.to_screen(190 if sleeping else 300 if g.shift else 320, 250 if sleeping else 216)
            f = self.font()
            lines = wrap(g.player.speech, f, min(int(340 * u), stage.w - 48))
            lh = f.get_height()
            bw, bh = max(f.size(l)[0] for l in lines) + 24, lh * len(lines) + 14
            bx = max(stage.x + 6, min(stage.right - bw - 6, x - bw // 2))
            by = max(stage.y + 6, y - bh - 10)
            tail = max(bx + 14, min(bx + bw - 14, x))
            pygame.draw.rect(surf, (255, 248, 228), (bx, by, bw, bh))
            pygame.draw.rect(surf, INK, (bx, by, bw, bh), 3)
            pygame.draw.polygon(surf, INK, [(tail - 8, by + bh - 1), (tail + 8, by + bh - 1), (tail, by + bh + 10)])
            for i, l in enumerate(lines):
                self.text(surf, l, f, INK, center=(bx + bw / 2, by + 7 + lh * i + lh / 2))
        if g.state['sleeping']:
            bw, bh = min(int(320 * u), stage.w - 40), int(self.font(1.2).get_height() + 24 * u)
            self.button(surf, (stage.centerx - bw // 2, stage.bottom - bh - 16, bw, bh), 'РАЗБУДИТЬ',
                        lambda: g.wake(), 'wake', k=1.2)

    def visit_overlay(self, surf, stage):
        v, u = self.game.visit, self.u
        f = self.font()
        if v.dark:
            veil = pygame.Surface(stage.size, pygame.SRCALPHA)
            veil.fill((6, 4, 10, int(255 * v.dark)))
            surf.blit(veil, stage.topleft)
            if v.dark > .6:
                lines = wrap(f'Прошло 3 часа…', self.font(1.4), stage.w - 40) + [''] + wrap(v.guest['did'], f, stage.w - 40)
                lh = self.font(1.4).get_height()
                for i, l in enumerate(lines):
                    self.text(surf, l, self.font(1.4) if i == 0 else f, GOLD if i == 0 else PAPER,
                              center=(stage.centerx, stage.centery - lh * len(lines) / 2 + lh * i))
            return
        title = f.render(f'В гостях: {v.guest["name"]}', False, PAPER)
        r = title.get_rect(midbottom=(stage.centerx, stage.bottom - int(34 * u)))
        pygame.draw.rect(surf, INK, r.inflate(20, 10))
        surf.blit(title, r)
        bar = pygame.Rect(stage.centerx - int(150 * u), r.bottom + int(12 * u), int(300 * u), int(10 * u))
        pygame.draw.rect(surf, INK, bar.inflate(4, 4))
        pygame.draw.rect(surf, GOLD, (bar.x, bar.y, bar.w * min(1, v.t / v.length), bar.h))
        line = v.guest_line
        if line:
            small = self.font(.9)
            lines = wrap(line, small, int(260 * u))
            lh = small.get_height()
            bw, bh = max(small.size(l)[0] for l in lines) + 22, lh * len(lines) + 12
            x, y = self.game.to_screen(v.x + 40, 232)
            bx = max(stage.x + 6, min(stage.right - bw - 6, x - int(bw * .8)))
            by = max(stage.y + 6, y - bh + int(40 * u))
            pygame.draw.rect(surf, (226, 240, 255), (bx, by, bw, bh))
            pygame.draw.rect(surf, INK, (bx, by, bw, bh), 3)
            for i, l in enumerate(lines):
                self.text(surf, l, small, INK, center=(bx + bw / 2, by + 6 + lh * i + lh / 2))

    def phone_frame(self, surf, area):
        """Корпус телефона; возвращает область экрана."""
        u, g = self.u, self.game
        pw = min(int(470 * u), area.w - 16)
        ph = min(int(780 * u), area.h - 16)
        p = pygame.Rect(area.centerx - pw // 2, area.centery - ph // 2, pw, ph)
        self.modal_rect = p
        rad = int(28 * u)
        pygame.draw.rect(surf, (18, 18, 24), p, border_radius=rad)
        pygame.draw.rect(surf, (90, 92, 108), p, 3, border_radius=rad)
        pygame.draw.rect(surf, (50, 52, 64), (p.centerx - 40, p.y + 7, 80, 7), border_radius=4)
        screen = pygame.Rect(p.x + 10, p.y + 22, p.w - 20, p.h - 34)
        pygame.draw.rect(surf, (52, 40, 88), screen, border_radius=10)
        cs = int(self.font().get_height() + 12 * u)
        self.button(surf, (screen.right - cs - 6, screen.y + 8, cs, cs), '×', self.close, 'close')
        room = screen.w - cs - 20
        if self.panel != 'phone':
            self.button(surf, (screen.x + 6, screen.y + 8, cs, cs), '<', lambda: self.open('phone'), 'back')
            room -= cs + 8
        title, size = TITLES[self.panel], self.font().get_height()
        f = self.font()
        while f.size(title)[0] > room and size > 12:
            size -= 2
            f = assets.font(size)
        x = screen.x + (cs + 14 if self.panel != 'phone' else 12)
        self.text(surf, title, f, PAPER_L, topleft=(x, screen.y + 8 + (cs - f.get_height()) // 2), shadow=INK)
        return pygame.Rect(screen.x + 6, screen.y + cs + 18, screen.w - 12, screen.h - cs - 24)

    def phone_home(self, surf, area):
        u = self.u
        small = self.font(.85)
        lh = small.get_height()
        cell = min((area.w - 24) // 3, int(150 * u))
        icon = 32 * max(2, int(3 * u))
        apps = (('delivery', 'Доставка еды', lambda: self.open('delivery')),
                ('dating', 'Бобруйск знакомства', lambda: self.open('dating')),
                ('bomber', 'Бомбастер', self.game.bomber))
        for i, (name, label, action) in enumerate(apps):
            r = pygame.Rect(area.centerx - (cell * 3 + 12) // 2 + (i % 3) * (cell + 6),
                            area.y + int(12 * u) + (i // 3) * (icon + lh * 2 + 30), cell, icon + lh * 2 + 20)
            if r.collidepoint(self.mouse):
                pygame.draw.rect(surf, (90, 74, 132), r, border_radius=12)
            surf.blit(assets.scaled('items/app_' + name, icon, icon), (r.centerx - icon // 2, r.y + 6))
            for j, l in enumerate(wrap(label, small, cell - 6)):
                self.text(surf, l, small, PAPER_L, center=(r.centerx, r.y + icon + 12 + lh * j + lh / 2))
            self.hits.append((r, action, 'app:' + name))

    def work_overlay(self, surf, stage):
        g, u = self.game, self.u
        shift = g.shift
        f = self.font(.9)
        sec = max(0, int(shift.left / 1000 + .99))
        info = f.render(f'{sec // 60}:{sec % 60:02d} · Чеков: {shift.served} · +{shift.earned}', False, PAPER)
        r = info.get_rect(topright=(stage.right - 14, stage.y + 10))
        pygame.draw.rect(surf, INK, r.inflate(16, 8))
        surf.blit(info, r)
        lh = self.font().get_height()
        bh = int(lh + 56 * u)
        eh = int(lh + 12 * u)
        gap = int(8 * u)
        bw = min(int(170 * u), (stage.w - gap * 5) // 4)
        x = stage.centerx - (bw * 4 + gap * 3) // 2
        y = stage.bottom - bh - eh - gap * 2 - 4
        if shift.event:
            if shift.event == 'rat':
                lines = [f'ЛОВИ КРЫСУ! Нажми на неё 3 раза: {shift.rat["hits"]}/3']
            else:
                lines = ['ТЕБЯ СНИМАЮТ! Нажимай на подростков',
                         f'Лайков: {int(shift.likes)} · до публикации: {max(0, int(shift.teen_time / 1000 + .99))}']
            big = self.font()
            rows = [l for text in lines for l in wrap(text, big, stage.w - 60)]
            box = pygame.Rect(0, 0, max(big.size(l)[0] for l in rows) + 28, lh * len(rows) + 14)
            box.midbottom = (stage.centerx, y + bh + gap - 8)
            pygame.draw.rect(surf, (170, 40, 30) if shift.event == 'teens' else INK, box)
            pygame.draw.rect(surf, GOLD, box, 3)
            for i, l in enumerate(rows):
                self.text(surf, l, big, PAPER_L, center=(box.centerx, box.y + 7 + lh * i + lh / 2))
        for i, good in enumerate(shift.choices if not shift.event else []):
            name, icon = work.GOODS[good]
            self.button(surf, (x + i * (bw + gap), y, bw, bh), name, lambda gd=good: shift.pick(gd), 'good:' + good,
                        icon=icon, stacked=True, isz=int(32 * max(1, round(u))))
        lw = min(int(320 * u), stage.w - 40)
        self.button(surf, (stage.centerx - lw // 2, y + bh + gap, lw, eh), 'УЙТИ ДОМОЙ', lambda: g.end_shift(), 'leave', k=.85)

    def main_menu(self, surf, w, h):
        g = self.game
        veil = pygame.Surface((w, h), pygame.SRCALPHA)
        veil.fill((20, 10, 6, 130))
        surf.blit(veil, (0, 0))
        big = assets.font(max(32, int(h / 8 / 8) * 8))
        mid = assets.font(max(24, int(h / 11 / 8) * 8))
        small = self.font()
        bh = int(small.get_height() + 30 * self.u)
        total = big.get_height() + mid.get_height() + small.get_height() + 20 + 3 * (bh + 14)
        y = max(8, (h - total) // 2)
        bob = 3 if (pygame.time.get_ticks() // 700) % 2 else 0
        for label, f in (('ВЛАД', big), ('ДИОР АРМАНИ', mid)):
            for dx, dy in ((-4, 0), (4, 0), (0, -4), (0, 7)):
                self.text(surf, label, f, INK, center=(w / 2 + dx, y + f.get_height() / 2 + dy - bob))
            self.text(surf, label, f, GOLD, center=(w / 2, y + f.get_height() / 2 - bob))
            y += f.get_height()
        self.text(surf, 'тамагочи, который не моется', small, PAPER, center=(w / 2, y + 16), shadow=INK)
        y += small.get_height() + 24
        bw = min(int(340 * self.u), w - 40)
        has = save.load() is not None
        for label, key, enabled, action in (
                ('НОВАЯ ИГРА', 'new', True, lambda: self.open('confirm') if save.load() else g.start(save.fresh())),
                ('ПРОДОЛЖИТЬ', 'continue', has, lambda: g.start(save.load())),
                ('НАСТРОЙКИ', 'msettings', True, lambda: self.open('settings'))):
            self.button(surf, ((w - bw) // 2, y, bw, bh), label, action, key, enabled=enabled, k=1.2)
            y += bh + 14
        side = min(int(320 * self.u), (w - bw) // 2 - 16)
        label = 'ТЕЛЕГРАМ-КАНАЛ' if side >= 230 else 'ТГ-КАНАЛ'
        self.button(surf, (10, h - bh - 14, side, bh), label, telegram.open_channel, 'mtelegram',
                    icon='items/app_telegram', isz=32 if side >= 200 else 16)
        line = small.render(f'by evuzi · версия {VERSION}', False, PAPER)
        corner = line.get_rect(bottomright=(w - 12, h - 8))
        pygame.draw.rect(surf, INK, corner.inflate(14, 6))
        surf.blit(line, corner)

    # ---------- окна ----------
    def modal(self, surf, area):
        u, g = self.u, self.game
        veil = pygame.Surface(area.size, pygame.SRCALPHA)
        veil.fill((14, 7, 3, 140))
        surf.blit(veil, area.topleft)
        self.hits = []                       # пока открыто окно, нижние кнопки не нажимаются
        if not g.in_menu:
            self.hud(surf, area.w)           # кроме верхней панели
        if self.panel in PHONE:
            inner = self.phone_frame(surf, area)
            if self.panel == 'phone':
                self.phone_home(surf, inner)
            else:
                pygame.draw.rect(surf, PAPER_D, inner)
                self.cards(surf, inner.inflate(-12, -12))
            return
        pw = min(int(860 * u), area.w - 16)
        ph = min(int(620 * u), area.h - 16)
        p = pygame.Rect(area.centerx - pw // 2, area.centery - ph // 2, pw, ph)
        self.modal_rect = p
        pygame.draw.rect(surf, WOOD, p)
        pygame.draw.rect(surf, WOOD_L, p.inflate(-6, -6), 3)
        pygame.draw.rect(surf, INK, p, 4)
        head = self.font(1.4)
        title = TITLES[self.panel]
        if self.mini:
            title = next(x[1] for x in minigames.GAMES if x[0] == self.mini[0]).upper()
        self.text(surf, title, head, PAPER, topleft=(p.x + 16, p.y + 12), shadow=INK)
        cs = int(self.font().get_height() + 14 * u)
        self.button(surf, (p.right - cs - 12, p.y + 10, cs, cs), '×', self.close, 'close')
        body = pygame.Rect(p.x + 12, p.y + cs + 20, p.w - 24, p.h - cs - 32)
        pygame.draw.rect(surf, PAPER_D, body)
        pygame.draw.rect(surf, INK, body, 3)
        inner = body.inflate(-14, -14)
        if self.panel == 'settings':
            self.settings(surf, inner)
        elif self.panel == 'confirm':
            self.column(surf, inner, 'Старое сохранение пропадёт вместе с крысами и костюмами. Точно?', [
                ('НАЧАТЬ ЗАНОВО', lambda: g.start(save.fresh()), 'confirm'), ('ОСТАВИТЬ КАК ЕСТЬ', self.close, 'keep')])
        elif self.panel == 'work':
            self.column(surf, inner, 'Покупатель показывает товар, ты жмёшь нужный. Смена 5 минут, уйти можно раньше. Стоит 15 энергии. Берегись крыс и блогеров.', [
                ('НАЧАТЬ СМЕНУ', g.start_shift, 'shift'), ('ОСТАТЬСЯ ДОМА', self.close, 'stay')])
        elif self.panel == 'door':
            def work_():
                if g.can_work():
                    g.audio.play('click')
                    self.open('work')

            def shop():
                g.audio.play('click')
                self.open('shop')
            self.column(surf, inner, 'Куда идём?', [
                ('ПОЙТИ НА РАБОТУ', work_, 'gowork'), ('МАГАЗИН ОДЕЖДЫ', shop, 'goshop'), ('ОСТАТЬСЯ ДОМА', self.close, 'stay')])
        elif self.panel == 'gena':
            s = g.state['gena']
            grown = 'максимум' if s['level'] >= gena.MAX_LEVEL else f'ещё {4 - s["xp"]} корм. до следующего'
            self.column(surf, inner, f'Уровень {s["level"]} ({grown}). Сытость {s["full"]} из 100. Забег отнимает {gena.RACE_COST}.', [
                (f'ПОКОРМИТЬ ЗА {gena.FEED_PRICE}', lambda: gena.feed(g), 'g_feed'),
                ('НА БЕГА', lambda: self.open('race'), 'g_race'), ('ОСТАВИТЬ В ПОКОЕ', self.close, 'stay')])
        elif self.panel == 'race':
            self.race_screen(surf, inner)
        elif self.panel == 'radio':
            self.radio(surf, inner)
        elif self.panel == 'payday':
            served, coins, mistakes = self.result
            self.column(surf, inner, f'Покупателей: {served}. Ошибок: {mistakes}. Зарплата, монет: {coins}', [('ДОМОЙ', self.close, 'home')])
        elif self.mini:
            self.minigame(surf, inner)
        else:
            self.cards(surf, inner)

    def column(self, surf, area, text, buttons):
        f = self.font()
        lines = wrap(text, f, area.w - 16) if text else []
        bh = int(f.get_height() + 20 * self.u)
        lh = f.get_height()
        total = lh * len(lines) + 12 + (bh + 12) * len(buttons)
        if total > area.h:                       # низкое окно: уплотняем
            bh = max(lh + 8, (area.h - lh * len(lines) - 12) // len(buttons) - 6)
            total = lh * len(lines) + 12 + (bh + 6) * len(buttons)
        y = area.y + max(0, (area.h - total) // 2)
        for l in lines:
            self.text(surf, l, f, INK, center=(area.centerx, y + lh / 2))
            y += lh
        y += 12
        bw = min(int(420 * self.u), area.w - 12)
        step = bh + (12 if total + 6 * len(buttons) <= area.h else 6)
        for label, action, key in buttons:
            self.button(surf, (area.centerx - bw // 2, y, bw, bh), label, action, key)
            y += step

    def race_screen(self, surf, area):
        g, f, u = self.game, self.font(.9), self.u
        race, lh = g.race, f.get_height()
        running = race is not None and not race.done
        if race is None:
            note = f'Выбери, на кого ставить. Выигрыш — ставка ×{gena.PAYOUT}.'
        elif running:
            note = f'Ставка {race.bet} на: {gena.RUNNERS[race.pick][0]}. Побежали!'
        else:
            won = race.winner == race.pick
            note = f'Победил {gena.RUNNERS[race.winner][0]}. ' + (f'Ты выиграл {race.bet * gena.PAYOUT}!' if won else 'Ставка сгорела.')
        y = area.y
        for line in wrap(note, f, area.w):
            self.text(surf, line, f, INK, center=(area.centerx, y + lh / 2))
            y += lh
        bh = int(lh + 12 * u)
        controls = bh * 2 + 14
        track = pygame.Rect(area.x, y + 6, area.w, area.bottom - y - controls - 12)
        lane = track.h / 4
        name_w = max(f.size(n)[0] for n, _ in gena.RUNNERS) + 14
        finish = track.right - int(24 * u)
        pygame.draw.rect(surf, (96, 66, 40), track)
        for row in range(int(track.h // 8) + 1):
            for col in range(2):
                pygame.draw.rect(surf, (240, 240, 240) if (row + col) % 2 else (20, 20, 20),
                                 pygame.Rect(finish + col * 8, track.y + row * 8, 8, 8).clip(track))
        size = max(2, min(4, int(lane // 14)))
        for i, (name, color) in enumerate(gena.RUNNERS):
            cy = track.y + lane * i + lane / 2
            if i:
                pygame.draw.line(surf, (70, 46, 28), (track.x, track.y + lane * i), (track.right, track.y + lane * i), 2)
            self.text(surf, name, f, color, topleft=(track.x + 6, cy - lh / 2), shadow=INK)
            start = track.x + name_w
            p = race.progress(i) if race else 0
            step = int(race.t // 70 + i) % 2 if running else 0
            bug = pygame.transform.scale_by(assets.image('room/roach').subsurface((step * 18, 0, 18, 12)), size)
            x = start + (finish - start - bug.get_width()) * p
            surf.blit(bug, bug.get_rect(midleft=(x, cy)))
        y = track.bottom + 8
        if running:
            return
        bw = (area.w - 16) // 3
        for i, bet in enumerate(gena.BETS):
            def choose(bet=bet):
                self.bet = bet
                g.audio.play('click')
            self.button(surf, (area.x + i * (bw + 8), y, bw, bh), f'СТАВКА {bet}', choose, f'bet:{bet}', on=self.bet == bet, k=.85)
        bw = (area.w - 24) // 4
        for i, (name, _) in enumerate(gena.RUNNERS):
            self.button(surf, (area.x + i * (bw + 8), y + bh + 6, bw, bh), name,
                        lambda i=i: gena.start(g, i, self.bet), f'run:{i}', k=.85)

    def radio(self, surf, area):
        g, o = self.game, self.game.options

        def change(**new):
            o.update(new)
            save.store_options(o)
            g.audio.apply()
            g.audio.play('click')
        now = f'Играет: {TRACKS[o["track"]][1]}.' if o['music'] else 'Радио выключено.'
        self.column(surf, area, f'{now} Громкость: {o["radio"]} из 10.', [
            ('ГРОМЧЕ', lambda: change(radio=min(10, o['radio'] + 1)), 'r_up'),
            ('ТИШЕ', lambda: change(radio=max(0, o['radio'] - 1)), 'r_down'),
            ('ВЫКЛЮЧИТЬ' if o['music'] else 'ВКЛЮЧИТЬ', lambda: change(music=not o['music']), 'r_power'),
            ('СЛЕДУЮЩАЯ ПЕСНЯ', lambda: change(track=(o['track'] + 1) % len(TRACKS), music=True), 'r_next')])

    def settings(self, surf, area):
        g, o = self.game, self.game.options

        def toggle(key):
            o[key] = not o[key]
            save.store_options(o)
            if key == 'fullscreen':
                g.apply_screen()
            g.audio.apply()
            g.audio.play('click')

        def volume(step):
            o['volume'] = max(0, min(10, o['volume'] + step))
            save.store_options(o)
            g.audio.apply()
            g.audio.play('click')
        state = lambda k: 'ВКЛ' if o[k] else 'ВЫКЛ'
        buttons = [(f'МУЗЫКА: {state("music")}', lambda: toggle('music'), 'music'),
                   (f'ЗВУКИ: {state("sound")}', lambda: toggle('sound'), 'sound'),
                   (f'ЗВУКИ ТИШЕ ({o["volume"]})', lambda: volume(-1), 'vol-'),
                   (f'ЗВУКИ ГРОМЧЕ ({o["volume"]})', lambda: volume(1), 'vol+'),
                   (f'ПОЛНЫЙ ЭКРАН: {state("fullscreen")}', lambda: toggle('fullscreen'), 'fullscreen')]
        if not g.in_menu:
            buttons.append(('В ГЛАВНОЕ МЕНЮ', g.to_menu, 'menu'))
        buttons.append(('ВЫЙТИ ИЗ ИГРЫ', g.quit, 'quit'))
        self.column(surf, area, '', buttons)

    def cards(self, surf, area):
        g, f, small = self.game, self.font(), self.font(.85)
        top = area.y
        if self.panel == 'inventory':
            bh, bw = int(f.get_height() + 16 * self.u), (area.w - 8) // 2
            for i, (tab, label) in enumerate((('mine', 'МОИ ВЕЩИ'), ('shop', 'ЛАВКА'))):
                def pick(tab=tab):
                    self.tab, self.scroll = tab, 0
                    g.audio.play('click')
                self.button(surf, (area.x + i * (bw + 8), area.y, bw, bh), label, pick, 'tab:' + tab, on=self.tab == tab)
            top += bh + 10
        if self.panel == 'food':
            hint, cards = inventory.food_panel(g)
        elif self.panel == 'delivery':
            hint, cards = inventory.delivery_panel(g)
        elif self.panel == 'dating':
            hint, cards = 'Все анкеты 18+. Зови в гости.', visit.cards(g)
        elif self.panel in ('wardrobe', 'shop'):
            hint, cards = wardrobe.panel(g, self.panel == 'shop')
        elif self.panel == 'inventory':
            hint, cards = inventory.inventory_panel(g, self.tab)
        else:
            hint = 'Игра тратит 8 энергии, зато поднимает настроение.'
            cards = []
            for gid, name, icon, text in minigames.GAMES:
                p = g.state['games'][gid]
                cards.append({'title': name, 'text': text, 'picture': assets.image(icon), 'extra': f'Рекорд: {p["best"]} · Игр: {p["plays"]}',
                              'buttons': [('ИГРАТЬ', lambda i=gid: g.start_game(i), True, 'play:' + gid)]})
        view = pygame.Rect(area.x, top, area.w, area.bottom - top)
        cols = max(1, min(3, view.w // int(240 * self.u)))
        cw = (view.w - 10 * (cols - 1)) // cols
        lh, slh = f.get_height(), small.get_height()
        bh = int(lh + 14 * self.u)
        surf.set_clip(view)
        y = view.y - self.scroll
        for l in wrap(hint, small, view.w) if hint else []:
            self.text(surf, l, small, INK, center=(view.centerx, y + slh / 2))
            y += slh
        y += 8 if hint else 0
        for start in range(0, len(cards), cols):
            row = cards[start:start + cols]
            layout = []
            for c in row:
                pic = c['picture']
                k = 1 if pic.get_height() > 100 else 2
                size = (pic.get_width() * k, pic.get_height() * k)
                parts = (wrap(c['title'], f, cw - 16), wrap(c['text'], small, cw - 16), wrap(c.get('extra', ''), small, cw - 16))
                height = 8 + size[1] + 4 + lh * len(parts[0]) + slh * (len(parts[1]) + len(parts[2])) + 8 + len(c['buttons']) * (bh + 8) + 4
                layout.append((c, size, parts, height))
            rh = max(x[3] for x in layout)
            for i, (c, size, (title, text, extra), _) in enumerate(layout):
                r = pygame.Rect(view.x + i * (cw + 10), y, cw, rh)
                if not r.colliderect(view):
                    continue
                pygame.draw.rect(surf, (255, 240, 184) if c.get('selected') else PAPER, r)
                if c.get('selected'):
                    pygame.draw.rect(surf, GOLD, r.inflate(-6, -6), 3)
                pygame.draw.rect(surf, INK, r, 3)
                cy = r.y + 8
                surf.blit(pygame.transform.scale(c['picture'], size), (r.centerx - size[0] // 2, cy))
                cy += size[1] + 4
                for lines, font, color, height in ((title, f, INK, lh), (text, small, INK, slh), (extra, small, (90, 52, 24), slh)):
                    for l in lines:
                        self.text(surf, l, font, color, center=(r.centerx, cy + height / 2))
                        cy += height
                by = r.bottom - len(c['buttons']) * (bh + 8) - 2
                for label, action, enabled, key in c['buttons']:
                    self.button(surf, (r.x + 8, by, r.w - 16, bh), label, action, key, enabled=enabled, clip=view)
                    by += bh + 8
            y += rh + 10
        surf.set_clip(None)
        self.max_scroll = max(0, y + self.scroll - view.bottom)
        self.scroll = min(self.scroll, self.max_scroll)
        if self.max_scroll:                                        # полоса прокрутки
            full = view.h + self.max_scroll
            pygame.draw.rect(surf, WOOD, (view.right + 1, view.y + view.h * self.scroll / full, 5, view.h * view.h / full))

    def minigame(self, surf, area):
        g, f = self.game, self.font()
        gid, play = self.mini
        if self.result:
            score, coins, record = self.result

            def back():
                self.mini = self.result = None
            self.column(surf, area, f'Результат: {score}. {"Новый рекорд! " if record else ""}Получено монет: {coins}', [
                ('ЕЩЁ РАЗ', lambda: g.start_game(gid), 'again'), ('К ИГРАМ', back, 'back')])
            return
        lh = f.get_height()
        if gid == 'pairs':
            self.text(surf, f'Ходов: {play.moves}', f, INK, topleft=(area.x, area.y))
            right = f.render(f'Пар: {len(play.found) // 2}/6', False, INK)
            surf.blit(right, right.get_rect(topright=(area.right, area.y)))
            size = min((area.w - 24) // 4, (area.h - lh - 24) // 3)
            x0, y0 = area.centerx - (size * 4 + 18) // 2, area.y + lh + 6
            for i, name in enumerate(play.deck):
                r = pygame.Rect(x0 + (i % 4) * (size + 6), y0 + (i // 4) * (size + 6), size, size)
                shown = i in play.open or i in play.found
                pygame.draw.rect(surf, PAPER if shown else WOOD, r)
                pygame.draw.rect(surf, WOOD_L, r.inflate(-6, -6), 3)
                pygame.draw.rect(surf, INK, r, 3)
                if shown:
                    k = max(1, int((size - 8) // 32))
                    icon = assets.scaled('items/food_' + name, 32 * k, 32 * k)
                    surf.blit(icon, icon.get_rect(center=r.center))
                else:
                    self.text(surf, '?', self.font(1.4), PAPER, center=r.center)
                    self.hits.append((r, lambda i=i: play.flip(i), f'card:{i}'))
            return
        self.text(surf, f'Очки: {play.score}', f, INK, topleft=(area.x, area.y))
        right = f.render(f'Время: {max(0, int(play.left / 1000 + .99))}', False, INK)
        surf.blit(right, right.get_rect(topright=(area.right, area.y)))
        field = pygame.Surface((320, 240))
        play.draw(field)
        k = min(area.w / 320, (area.h - lh - 8) / 240)
        rect = pygame.Rect(0, 0, int(320 * k), int(240 * k))
        rect.midtop = (area.centerx, area.y + lh + 6)
        surf.blit(pygame.transform.scale(field, rect.size), rect)
        pygame.draw.rect(surf, INK, rect, 3)
        self.game_rect = rect

    def draw_toast(self, surf, w, h):
        if self.toast_t <= 0:
            return
        f = self.font(.9)
        lines = wrap(self.toast_text, f, w - 60)
        lh = f.get_height()
        r = pygame.Rect(0, 0, max(f.size(l)[0] for l in lines) + 28, lh * len(lines) + 12)
        r.midbottom = (w // 2, h - int(96 * self.u))
        pygame.draw.rect(surf, INK, r)
        pygame.draw.rect(surf, GOLD, r, 2)
        for i, l in enumerate(lines):
            self.text(surf, l, f, GOLD, center=(r.centerx, r.y + 6 + lh * i + lh / 2))
