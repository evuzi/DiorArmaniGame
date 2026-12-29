"""Сохранение в %APPDATA%\\VladDiorArmani. Запись атомарная, битый файл не роняет игру."""
import json, os
from . import data

def folder():
    base = os.environ.get('VLAD_SAVE_DIR') or os.path.join(
        os.environ.get('APPDATA') or os.path.expanduser('~/.local/share'), 'VladDiorArmani')
    os.makedirs(base, exist_ok=True)
    return base

def _read(name):
    try:
        with open(os.path.join(folder(), name), encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return None

def _write(name, value):
    try:
        path = os.path.join(folder(), name)
        with open(path + '.tmp', 'w', encoding='utf-8') as f:
            json.dump(value, f, ensure_ascii=False)
        os.replace(path + '.tmp', path)
        return True
    except OSError:
        return False

def fresh():
    return {'hunger': 35, 'mood': 70, 'energy': 80, 'coins': 60, 'day': 1, 'day_time': 0, 'outfit': 'bomber',
            'owned': ['bomber', 'rags', 'pajama', 'store'], 'food': {'bread': 3}, 'items': {'soap': 1},
            'games': {g: {'best': 0, 'plays': 0} for g in ('roach', 'catch', 'pairs', 'work')}, 'sleeping': False, 'raw_rats': 0,
            'gena': {'full': 60, 'level': 1, 'xp': 0}}

def _num(v, default, lo=0, hi=1e9):
    if isinstance(v, (int, float)) and not isinstance(v, bool) and v == v:
        return min(hi, max(lo, v))
    return default

def clean(s):
    if not isinstance(s, dict):
        return None
    d = fresh()
    try:
        for k in ('hunger', 'mood', 'energy'):
            d[k] = _num(s.get(k), d[k], 0, 100)
        d['coins'] = int(_num(s.get('coins'), d['coins']))
        d['day'] = int(_num(s.get('day'), 1, 1))
        d['day_time'] = _num(s.get('day_time'), 0)
        if isinstance(s.get('food'), dict):
            d['food'] = {}
        ids = [o['id'] for o in data.OUTFITS]
        d['owned'] += [i for i in s.get('owned', []) if i in ids and i not in d['owned']]
        if s.get('outfit') in d['owned']:
            d['outfit'] = s['outfit']
        for group, known in (('food', data.FOODS), ('items', data.ITEMS)):
            names = {x['id'] for x in known}
            for k, n in (s.get(group) or {}).items():
                if k in names and _num(n, 0) >= 1:
                    d[group][k] = int(n)
        d['items']['soap'] = 1
        for g, v in d['games'].items():
            old = (s.get('games') or {}).get(g) or {}
            for k in v:
                v[k] = int(_num(old.get(k), 0))
        d['sleeping'] = bool(s.get('sleeping'))
        d['raw_rats'] = int(_num(s.get('raw_rats'), 0, 0, 999))
        gena = s.get('gena') or {}
        d['gena'] = {'full': int(_num(gena.get('full'), 60, 0, 100)), 'level': int(_num(gena.get('level'), 1, 1, 5)),
                     'xp': int(_num(gena.get('xp'), 0, 0, 3))}
    except (TypeError, AttributeError, ValueError, OverflowError):
        return None
    return d

def load():
    return clean(_read('save.json'))

def store(state):
    return _write('save.json', state)

def options():
    o = {'music': True, 'sound': True, 'volume': 6, 'fullscreen': False, 'radio': 6, 'track': 0}
    saved = _read('options.json')
    if isinstance(saved, dict):
        for k in ('music', 'sound', 'fullscreen'):
            o[k] = bool(saved.get(k, o[k]))
        o['volume'] = int(_num(saved.get('volume'), 6, 0, 10))
        o['radio'] = int(_num(saved.get('radio'), o['volume'], 0, 10))
        o['track'] = int(_num(saved.get('track'), 0, 0, 1))
    return o

def store_options(o):
    _write('options.json', o)
