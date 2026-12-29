"""Влад: стоит на одном месте, меняет позы, реагирует и говорит."""
import math, random
import pygame
from . import assets, data
from .animations import ANIMS, INDEX, FRAME_W, FRAME_H

class Player:
    def __init__(self, game):
        self.game = game
        self.reset()

    def reset(self):
        state = getattr(self.game, 'state', None)
        self.anim = 'sleep' if state and state['sleeping'] else 'idle'
        self.t, self.blink, self.blink_in = 0, 0, 2500
        self.after = self.food = None
        self.speech, self.speech_t, self.idle_talk, self.pokes, self.clock = '', 0, 9000, [], 0

    def play(self, name, after=None):
        if self.game.state['sleeping'] and name != 'sleep':
            return
        self.anim, self.t, self.after = name, 0, after
        if name != 'eat':
            self.food = None

    def say(self, text, ms=0):
        self.speech, self.speech_t = text, ms or max(2200, len(text) * 75)

    def react(self, face, line='', sound=None):
        self.play(face)
        if line:
            self.say(line)
        if sound:
            self.game.audio.play(sound)

    @property
    def busy(self):
        return self.anim == 'eat'

    def update(self, dt):
        self.t += dt
        self.clock += dt
        length = ANIMS[self.anim][2]
        if length and self.t >= length:
            after, self.after = self.after, None
            self.anim, self.food, self.t = 'idle', None, 0
            if after:
                after()
        self.blink_in -= dt
        if self.blink_in < 0:
            self.blink, self.blink_in = 140, random.uniform(2000, 5500)
        self.blink = max(0, self.blink - dt)
        if self.speech_t > 0:
            self.speech_t -= dt
            if self.speech_t <= 0:
                self.speech = ''
        if self.anim == 'idle' and not self.speech and not self.game.shift and not self.game.visit:
            self.idle_talk -= dt
            if self.idle_talk < 0:
                self.idle_talk = random.uniform(11000, 20000)
                s = self.game.state
                kind = 'hungry' if s['hunger'] > 70 else 'tired' if s['energy'] < 25 else 'sad' if s['mood'] < 30 else 'fine'
                self.say(random.choice(data.IDLE_LINES[kind]))
                if kind in ('hungry', 'sad'):
                    self.play('sad')

    def frame(self):
        frames, ms, _ = ANIMS[self.anim]
        if self.anim == 'idle':
            if self.blink > 0:
                return 'blink'
            if self.game.state['mood'] < 25:
                return 'sad'
        return frames[int(self.t // ms) % len(frames)]

    def poke(self):
        if self.game.state['sleeping']:
            self.game.wake()
            return
        if self.busy:
            return
        self.pokes = [t for t in self.pokes if self.clock - t < 4000] + [self.clock]
        if len(self.pokes) >= 6:
            self.react('angry', random.choice(data.ANNOY_LINES), 'angry')
            self.game.change(mood=-4)
        elif len(self.pokes) >= 3:
            self.react('disgust', random.choice(data.ANNOY_LINES), 'no')
            self.game.change(mood=-2)
        else:
            self.react('surprise', random.choice(data.POKE_LINES), 'poke')

    def draw(self, world):
        sheet = assets.image('clothes/' + ('store' if self.game.shift else self.game.state['outfit']))
        area = pygame.Rect(INDEX[self.frame()] * FRAME_W, 0, FRAME_W, FRAME_H)
        if self.game.state['sleeping']:
            world.blit(pygame.transform.rotate(sheet.subsurface(area), 90), (128, 234))
            world.blit(assets.image('room/blanket'), (0, 0))
            return
        shadow = pygame.Surface((72, 11), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 90), shadow.get_rect())
        world.blit(shadow, (284, 373))
        world.blit(sheet, (272, 214), area)
        if self.anim == 'eat' and self.food:
            left = max(.25, 1 - int(self.t // 520) * .25)
            world.blit(assets.image('items/food_' + self.food),
                       (314, 290 + (int(self.t // 260) % 2) * 4), (0, 0, math.ceil(32 * left), 32))
