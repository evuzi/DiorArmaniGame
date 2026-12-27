"""Музыка и звуки синтезируются на лету, без аудиофайлов."""
from array import array
import pygame

RATE = 22050
BASS = [45,45,50,50,52,52,45,45, 41,41,48,48,52,52,45,45]
MEL = [69,0,72,71,69,0, 76,0,0,72,0,0, 74,0,77,76,74,0, 69,0,0,0,0,0,
       68,0,71,74,76,0, 77,76,74,71,0,0, 72,0,76,72,69,0, 69,0,0,0,0,0,
       65,0,69,72,77,0, 76,0,0,69,0,0, 67,0,72,76,79,0, 76,0,72,0,0,0,
       71,0,74,71,68,0, 76,0,74,71,0,0, 69,71,72,74,76,0, 69,0,0,0,0,0]
# имя: [(частота, начало, длительность, волна, конечная частота)]
SFX = {
    'click': [(660,0,.06,'sq',0)], 'coin': [(988,0,.07,'sq',0),(1319,.07,.16,'sq',0)],
    'eat': [(180,0,.09,'sq',90),(200,.22,.09,'sq',90),(170,.44,.09,'sq',80),(210,.66,.09,'sq',100)],
    'angry': [(200,0,.18,'saw',90),(160,.18,.3,'saw',70)], 'happy': [(523,0,.09,'sq',0),(659,.09,.09,'sq',0),(784,.18,.2,'sq',0)],
    'sad': [(392,0,.2,'tri',0),(311,.2,.35,'tri',260)], 'no': [(220,0,.12,'sq',0),(165,.14,.22,'sq',0)],
    'poke': [(420,0,.08,'tri',720)], 'sleep': [(523,0,.25,'tri',0),(392,.25,.25,'tri',0),(262,.5,.5,'tri',0)],
    'squeak': [(1500,0,.07,'sq',2300),(1700,.09,.06,'sq',2400)], 'hit': [(300,0,.08,'sq',80)],
}

def hz(n):
    return 440 * 2 ** ((n - 69) / 12)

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
        self.opt, self.ok, self.sfx, self.music = options, False, {}, None
        try:
            pygame.mixer.init(RATE, -16, 1, 512, allowedchanges=0)
            for name, notes in SFX.items():
                length = max(s + d for _, s, d, _, _ in notes) + .03
                buf = [0.0] * int(length * RATE)
                for f, s, d, w, sl in notes:
                    _tone(buf, f, s, d, w, .35, sl)
                self.sfx[name] = _sound(buf)
            self.music = _sound(self._melody())
            self.channel = pygame.mixer.Channel(0)
            pygame.mixer.set_reserved(1)
            self.ok = True
            self.apply()
        except pygame.error:
            pass                      # нет звукового устройства: играем молча

    def _melody(self):
        step = .21
        buf = [0.0] * int(len(MEL) * step * RATE)
        for i in range(len(MEL)):
            bar, k, t = (i // 6) % 16, i % 6, i * step
            if k == 0:
                _tone(buf, hz(BASS[bar]), t, .34, 'tri', .5)
            if k in (2, 4):
                _tone(buf, hz(BASS[bar] + 15), t, .14, 'sq', .06)
                _tone(buf, hz(BASS[bar] + 19), t, .14, 'sq', .06)
            if MEL[i]:
                _tone(buf, hz(MEL[i]), t, .3, 'sq', .11)
        return buf

    def apply(self):
        if not self.ok:
            return
        v = self.opt['volume'] / 10
        for s in self.sfx.values():
            s.set_volume(v * .5)
        self.music.set_volume(v * .35)
        if self.opt['music']:
            if not self.channel.get_busy():
                self.channel.play(self.music, loops=-1)
        else:
            self.channel.stop()

    def play(self, name):
        if self.ok and self.opt['sound']:
            self.sfx[name].play()
