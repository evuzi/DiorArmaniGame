# Влад Диор Армани (Python + Pygame)

## Игроку
Запустите `VladDiorArmani-Setup.exe` (Windows 10/11, 64 бита). Python ставить не нужно, интернет не нужен,
права администратора не нужны. Ярлык появится на рабочем столе и в меню «Пуск».
Без установки: распакуйте `VladDiorArmani-portable.zip` и запустите `VladDiorArmani.exe`.
F11 — полный экран, Esc — закрыть окно, колесо мыши — прокрутка.

Сохранения: `%APPDATA%\VladDiorArmani` (при удалении игры остаются).
Прогресс из браузерной версии не переносится.

## Из исходников
    pip install pygame-ce
    python main.py

## Пересобрать установщик
    pip install pillow zstandard
    python3 installer/build.py        (нужен NSIS: makensis)

`game/data.py` — тексты, цены, баланс. `tools/build.py` — пересборка графики.
