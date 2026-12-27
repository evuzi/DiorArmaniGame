"""Влад Диор Армани. Запуск из исходников:  pip install pygame-ce  &&  python main.py"""
import os, sys, traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    try:
        from game.app import Game
        Game().run()
    except Exception:
        # без консоли ошибку иначе не увидеть: пишем рядом с сохранениями и показываем окно
        from game import save
        path = os.path.join(save.folder(), 'error.log')
        with open(path, 'w', encoding='utf-8') as f:
            traceback.print_exc(file=f)
        if os.name == 'nt':
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, 'Игра не смогла запуститься. Подробности:\n' + path, 'Влад Диор Армани', 0x10)
        raise

if __name__ == '__main__':
    main()
