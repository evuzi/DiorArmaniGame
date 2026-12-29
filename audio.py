"""Музыка на радио (две песни из assets/music); короткие звуки синтезируются на лету."""
import os
from array import array
import pygame
from . import assets

RATE = 44100
TRACKS = [('theme.mp3', 'Мояшкин'), ('pixi.mp3', 'I love Пикси')]
VOICES = ('invite', 'bomber')        # присланные звуки: громче и приглушают музыку
# имя: [(частота, начало, длительность, волна, конечная частота)]
SFX = {
    'click': [(660,0,.06,'sq',0)], 'coin': [(988,0,.07,'sq',0),(1319,.07,.16,'sq',0)],
    'eat': [(180,0,.09,'sq',90),(200,.22,.09,'sq',90),(170,.44,.09,'sq',80),(210,.66,.09,'sq',100)],
    'angry': [(200,0,.18,'saw',90),(160,.18,.3,'saw',70)], 'happy': [(523,0,.09,'sq',0),(659,.09,.09,'sq',0),(784,.18,.2,'sq',0)],
    'sad': [(392,0,.2,'tri',0),(311,.2,.35,'tri',260)], 'no': [(220,0,.12,'sq',0),(165,.14,.22,'sq',0)],
    'poke': [(420,0,.08,'tri',720)], 'sleep': [(523,0,.25,'tri',0),(392,.25,.25,'tri',0),(262,.5,.5,'tri',0)],
    'squeak': [(1500,0,.07,'sq',2300),(1700,.09,.06,'sq',2400)], 'hit': [(300,0,.08,'sq',80)],
}

def _tone(buf, freq, start, dur, wave, vol, slide=0):
    a, n = int(start * RATE), int(dur * RATE)
    phase = 0.0
    attack = max(1, int(.01 * RATE))
    for i in range(n):
        if a + i >= len(buf):
            break
        f = freq * (max(30, slide) / freq) ** (i / n) if slide else freq
        phase = (phase + f / RATE) % 1.0
        if wave == 'sq':
            v = 1.0 if phase < .5 else -1.0
        elif wave == 'saw':
            v = phase * 2 - 1
        else:
            v = 4 * abs(phase - .5) - 1
        env = i / attack if i < attack else (1 - (i - attack) / max(1, n - attack)) ** 2
        buf[a + i] += v * env * vol

def _sound(buf):
    ch = pygame.mixer.get_init()[2]
    out = array('h')
    for v in buf:
        s = int(max(-1, min(1, v)) * 30000)
        out.extend([s] * ch)
    return pygame.mixer.Sound(buffer=out.tobytes())

class Audio:
    def __init__(self, options):
        self.opt, self.ok, self.sfx = options, False, {}
        self.music, self.playing = False, False
        self.ducked, self.track = 0, -1
        try:
            pygame.mixer.init(RATE, -16, 2, 1024, allowedchanges=0)
            for name, notes in SFX.items():
                length = max(s + d for _, s, d, _, _ in notes) + .03
                buf = [0.0] * int(length * RATE)
                for f, s, d, w, sl in notes:
                    _tone(buf, f, s, d, w, .35, sl)
                self.sfx[name] = _sound(buf)
            self.ok = True
            for name in VOICES:
                try:
                    self.sfx[name] = pygame.mixer.Sound(os.path.join(assets.ROOT, 'music', name + '.ogg'))
                except pygame.error:
                    pass
        except pygame.error:
            return                    # нет звукового устройства: играем молча
        self.apply()

    def _load(self, track):
        self.track, self.playing = track, False
        try:
            pygame.mixer.music.load(os.path.join(assets.ROOT, 'music', TRACKS[track][0]))
            self.music = True
        except pygame.error:
            self.music = False        # файл песни не читается: остаются только звуки

    def apply(self):
        if not self.ok:
            return
        v = self.opt['volume'] / 10
        for name, s in self.sfx.items():
            s.set_volume(v if name in VOICES else v * .5)
        if self.track != self.opt['track']:
            self._load(self.opt['track'])
        if not self.music:
            return
        pygame.mixer.music.set_volume(self.opt['radio'] / 10 * (.1 if self.ducked > 0 else .5))
        if self.opt['music']:
            if not self.playing:
                pygame.mixer.music.play(loops=-1)
                self.playing = True
            else:
                pygame.mixer.music.unpause()
        elif self.playing:
            pygame.mixer.music.pause()

    def play(self, name):
        if self.ok and self.opt['sound'] and name in self.sfx:
            if name in VOICES:
                for other in VOICES:
                    if other in self.sfx:
                        self.sfx[other].stop()
            self.sfx[name].play()
            if name in VOICES:                    # приглушаем музыку, чтобы было слышно
                self.ducked = self.sfx[name].get_length() * 1000 + 200
                self.apply()

    def update(self, dt):
        if self.ducked > 0:
            self.ducked -= dt
            if self.ducked <= 0:
                self.apply()
