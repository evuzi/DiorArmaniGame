"""Шкаф: покупка и переодевание. У каждого наряда собственный лист кадров."""
import pygame
from . import assets, data

def get(oid):
    return next(o for o in data.OUTFITS if o['id'] == oid)

def wear(game, oid):
    s, o = game.state, get(oid)
    if oid not in s['owned'] or s['outfit'] == oid:
        return False
    if s['sleeping']:
        game.ui.toast('Сначала разбуди Влада')
        return False
    s['outfit'] = oid
    face = 'disgust' if o['mood'] < 0 else 'joy' if o['mood'] >= 10 else 'surprise'
    game.player.react(face, o['line'], 'no' if o['mood'] < 0 else 'happy')
    game.change(mood=o['mood'] / 4)
    return True

def buy(game, oid):
    s, o = game.state, get(oid)
    if oid in s['owned']:
        return False
    if s['coins'] < o['price']:
        game.ui.toast('Не хватает монет. Сыграй в мини-игры!')
        game.audio.play('no')
        return False
    s['coins'] -= o['price']
    s['owned'].append(oid)
    game.audio.play('coin')
    game.commit()
    return True

def panel(game, shop=False):
    """Карточки: в шкафу то, что куплено; в магазине за дверью — остальное."""
    s, ui = game.state, game.ui
    cards = []
    for o in data.OUTFITS:
        oid, on = o['id'], s['outfit'] == o['id']
        owned = oid in s['owned']
        if owned == shop:
            continue
        def press(oid=oid, owned=owned):
            if (owned or buy(game, oid)) and wear(game, oid):
                ui.close()
        if on:
            button = ('НАДЕТО', None, False, 'wear:' + oid)
        elif owned:
            button = ('НАДЕТЬ', press, True, 'wear:' + oid)
        else:
            button = (f'КУПИТЬ ЗА {o["price"]}', press, s['coins'] >= o['price'], 'wear:' + oid)
        sheet = assets.image('clothes/' + oid)
        picture = sheet.subsurface((0, 0, 96, 168))
        cards.append({'title': o['name'], 'text': o['desc'], 'picture': picture, 'buttons': [button], 'selected': on})
    if shop:
        return 'Обновки сразу на Владе и остаются в шкафу.' if cards else 'Всё скуплено. Продавец плачет от счастья.', cards
    return 'Новая одежда продаётся в магазине: выйди через дверь.', cards
