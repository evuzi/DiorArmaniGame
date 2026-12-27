"""Еда, запасы и предметы."""
import random
from . import assets, data

def food(fid):
    return next(f for f in data.FOODS if f['id'] == fid)

def item(iid):
    return next(i for i in data.ITEMS if i['id'] == iid)

def _free(game):
    if game.state['sleeping']:
        game.ui.toast('Влад спит. Сначала разбуди его')
        return False
    if game.player.busy:
        game.ui.toast('Он ещё жуёт!')
        return False
    return True

def _pay(game, price):
    if game.state['coins'] < price:
        game.ui.toast('Не хватает монет')
        game.audio.play('no')
        return False
    game.state['coins'] -= price
    return True

def eat(game, fid, from_stock=False):
    f, s = food(fid), game.state
    if not _free(game):
        return False
    if s['hunger'] < 6:
        game.player.react('disgust', 'Не лезет! Я лопну.', 'no')
        game.ui.close()
        return False
    if from_stock:
        if s['food'].get(fid, 0) < 1:
            return False
        s['food'][fid] -= 1
        if not s['food'][fid]:
            del s['food'][fid]
    elif not _pay(game, f['price']):
        return False
    game.ui.close()
    game.change(hunger=-f['hunger'], energy=f['energy'])

    def taste():
        game.change(mood=f['mood'])
        game.player.react(f['face'], f['line'], 'no' if f['face'] == 'disgust' else 'happy')
    game.player.play('eat', taste)
    game.player.food = fid
    game.player.say('Ням-ням…', 1900)
    game.audio.play('eat')
    return True

def stock(game, fid):
    f = food(fid)
    if not _pay(game, f['price']):
        return False
    game.state['food'][fid] = game.state['food'].get(fid, 0) + 1
    game.audio.play('coin')
    game.commit()
    game.ui.toast(f['name'] + ' — в запасе')
    return True

def buy(game, iid):
    it, bag = item(iid), game.state['items']
    if it['once'] and bag.get(iid):
        return False
    if not _pay(game, it['price']):
        return False
    bag[iid] = bag.get(iid, 0) + 1
    game.audio.play('coin')
    game.commit()
    if iid == 'fungus':
        game.ui.toast('Грибок заселился в горшок')
        game.player.react('joy', 'О, сосед! Назову Аркадием.', 'happy')
    return True

def use(game, iid):
    it, bag = item(iid), game.state['items']
    if not bag.get(iid) or not _free(game):
        return False
    game.ui.close()
    if iid == 'soap':
        game.change(mood=-12)
        game.player.react('angry', random.choice(data.SOAP_LINES), 'angry')
        return True
    if not it['once']:
        bag[iid] -= 1
        if not bag[iid]:
            del bag[iid]
    game.change(mood=it.get('mood', 0), energy=it.get('energy', 0), hunger=it.get('hunger', 0))
    game.player.react(it['face'], it['line'], 'happy')
    return True

def _effects(f):
    parts = [f'голод −{f["hunger"]}']
    for key, name in (('mood', 'настр.'), ('energy', 'энерг.')):
        if f[key]:
            parts.append(f'{name} {"+" if f[key] > 0 else "−"}{abs(f[key])}')
    return ' · '.join(parts)

def _card(icon, title, text, buttons, extra=''):
    return {'title': title, 'text': text, 'picture': assets.image('items/' + icon), 'buttons': buttons, 'extra': extra}

def food_panel(game):
    cards = []
    for f in data.FOODS:
        fid, rich = f['id'], game.state['coins'] >= f['price']
        buttons = [(f'СЪЕСТЬ ЗА {f["price"]}' if f['price'] else 'СЪЕСТЬ', lambda i=fid: eat(game, i), rich, 'eat:' + fid)]
        if f['price']:
            buttons.append(('В ЗАПАС', lambda i=fid: stock(game, i), rich, 'stock:' + fid))
        cards.append(_card('food_' + fid, f['name'], '' if f['price'] else 'Бесплатно и навсегда.', buttons, _effects(f)))
    return 'Меню дня. Санэпидемстанция сюда не ходит.', cards

def inventory_panel(game, tab):
    s, cards = game.state, []
    if tab == 'mine':
        for it in data.ITEMS:
            n = s['items'].get(it['id'])
            if n:
                label = 'ПРЕДЛОЖИТЬ МЫЛО' if it['id'] == 'soap' else 'ВЗЯТЬ'
                cards.append(_card('item_' + it['id'], it['name'] + (f' ×{n}' if n > 1 else ''), it['desc'],
                                   [(label, lambda i=it['id']: use(game, i), True, 'use:' + it['id'])]))
        for f in data.FOODS:
            n = s['food'].get(f['id'])
            if n:
                cards.append(_card('food_' + f['id'], f'{f["name"]} ×{n}', 'Из запаса — уже оплачено.',
                                   [('СЪЕСТЬ', lambda i=f['id']: eat(game, i, True), True, 'take:' + f['id'])], _effects(f)))
    else:
        for it in data.ITEMS:
            if not it['price']:
                continue
            have = bool(it['once'] and s['items'].get(it['id']))
            cards.append(_card('item_' + it['id'], it['name'], it['desc'],
                               [('КУПЛЕНО' if have else f'КУПИТЬ ЗА {it["price"]}', lambda i=it['id']: buy(game, i),
                                 not have and s['coins'] >= it['price'], 'buy:' + it['id'])]))
    return '', cards
