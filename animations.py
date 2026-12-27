"""Порядок кадров в листах нарядов (как в tools/vlad.py) и описания анимаций."""
FRAME_W, FRAME_H = 96, 168
_NAMES = ['idle0','idle1','blink','joy0','joy1','sad','angry0','angry1','surprise','eat0','eat1','disgust0','disgust1','sleep0','sleep1']
INDEX = {n: i for i, n in enumerate(_NAMES)}
# имя: (кадры, мс на кадр, длительность или 0 — бесконечно)
ANIMS = {
    'idle': (['idle0','idle1'], 900, 0), 'joy': (['joy0','joy1'], 220, 1800), 'sad': (['sad'], 500, 2200),
    'angry': (['angry0','angry1'], 110, 2000), 'surprise': (['surprise'], 500, 1300), 'eat': (['eat0','eat1'], 260, 2100),
    'disgust': (['disgust0','disgust1'], 170, 1900), 'sleep': (['sleep0','sleep1'], 1400, 0),
}
