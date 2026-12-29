"""Геннадий: главный таракан в банке. Его кормят, растят и выставляют на бега (только на игровые монеты)."""
import math, random
import pygame
from . import assets

FEED_PRICE, FEED_GAIN, RACE_COST, MAX_LEVEL = 5, 35, 20, 5
BETS = (10, 25, 50)
PAYOUT = 3                       # выигрыш: ставка умножается на 3
RUNNERS = [('Геннадий', (255, 208, 80)), ('Борис', (120, 200, 255)), ('Тётя Зина', (255, 140, 190)), ('Шустрый', (140, 230, 140))]

def weight(state):
    return 1 + (state['gena']['level'] - 1) * .15

def feed(game):
    s, g = game.state, game.state['gena']
    if s['coins'] < FEED_PRICE:
        game.ui.toast('На крошки не хватает монет')
        return
    if g['full'] >= 100:
        game.ui.toast('Геннадий объелся и отвернулся')
        return
    s['coins'] -= FEED_PRICE
    g['full'] = min(100, g['full'] + FEED_GAIN)
    if g['level'] < MAX_LEVEL:
        g['xp'] += 1
        if g['xp'] >= 4:
            g['level'], g['xp'] = g['level'] + 1, 0
            game.ui.toast(f'Геннадий подрос! Уровень {g["level"]}')
    game.audio.play('eat')
    game.commit()

class Race:
    def __init__(self, game, pick, bet, rng=random):
        self.game, self.pick, self.bet = game, pick, bet
        weights = [weight(game.state), 1, 1, 1]
        self.winner = rng.choices(range(4), weights)[0]
        best = rng.uniform(5200, 6200)
        self.times = [best if i == self.winner else best + rng.uniform(150, 1300) for i in range(4)]
        self.phase = [rng.uniform(0, 6.28) for _ in range(4)]
        self.t, self.done = 0, False
        self.length = best

    def progress(self, i):
        k = min(1.0, self.t / self.times[i])
        return min(1.0, max(0.0, k + math.sin(k * 9 + self.phase[i]) * .06 * (1 - k)))

    def update(self, dt):
        if not self.done:
            self.t += dt
            if self.t >= self.length:
                self.finish()

    def finish(self):
        if self.done:
            return
        self.done, self.t = True, max(self.t, self.length)
        game = self.game
        if self.winner == self.pick:
            game.state['coins'] += self.bet * PAYOUT
            game.audio.play('happy')
            game.change(mood=10)
            note = f'{RUNNERS[self.winner][0]} первый! +{self.bet * PAYOUT} монет'
        else:
            game.audio.play('sad')
            game.change(mood=-4)
            note = f'Победил {RUNNERS[self.winner][0]}. Ставка сгорела'
        if game.ui.panel != 'race':          # на экране бегов итог и так написан
            game.ui.toast(note)
        game.commit()

def start(game, pick, bet):
    s = game.state
    if game.race and not game.race.done:
        return False
    if s['gena']['full'] < RACE_COST:
        game.ui.toast('Геннадий голодный и лежит. Покорми его')
        return False
    if s['coins'] < bet:
        game.ui.toast('Не хватает монет на ставку')
        return False
    s['coins'] -= bet
    s['gena']['full'] -= RACE_COST
    game.race = Race(game, pick, bet)
    game.audio.play('squeak')
    game.commit()
    return True

def draw_jar(world, state, t):
    """Банка с Геннадием на полу у шкафа."""
    glass = pygame.Surface((36, 42), pygame.SRCALPHA)
    pygame.draw.rect(glass, (190, 230, 240, 70), (2, 7, 32, 33), border_radius=7)
    pygame.draw.rect(glass, (20, 34, 40, 255), (2, 7, 32, 33), 2, border_radius=7)
    pygame.draw.rect(glass, (170, 60, 50, 255), (5, 1, 26, 8), border_radius=2)
    pygame.draw.line(glass, (255, 255, 255, 170), (7, 13), (7, 31), 2)
    size = 1 + (state['gena']['level'] - 1) * .17
    frame = assets.image('room/roach').subsurface(((int(t // 260) % 2) * 18, 0, 18, 12))
    bug = pygame.transform.scale_by(frame, size)
    if math.sin(t / 1900) < 0:
        bug = pygame.transform.flip(bug, True, False)
    y = 33 if state['gena']['full'] < RACE_COST else 29
    glass.blit(bug, bug.get_rect(center=(18 + int(math.sin(t / 1900) * 3), y)))
    world.blit(glass, (418, 355))
