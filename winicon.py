"""Windows: своя иконка на панели задач вместо значка Python. На других системах ничего не делает."""
import os

APP_ID = 'evuzi.VladDiorArmani'
# в установленной игре значок лежит рядом с папкой app
ICON = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'vlad.ico')

def set_app_id():
    if os.name != 'nt':
        return
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
    except (OSError, AttributeError):
        pass

def set_window_icon():
    if os.name != 'nt' or not os.path.isfile(ICON):
        return
    try:
        import ctypes
        from ctypes import wintypes
        import pygame
        hwnd = pygame.display.get_wm_info().get('window')
        user32 = ctypes.WinDLL('user32')
        user32.LoadImageW.restype = wintypes.HANDLE
        user32.LoadImageW.argtypes = [wintypes.HINSTANCE, wintypes.LPCWSTR, wintypes.UINT, ctypes.c_int, ctypes.c_int, wintypes.UINT]
        user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.HANDLE]
        for kind, size in ((0, 16), (1, 48)):      # маленький значок окна и большой для панели задач
            handle = user32.LoadImageW(None, ICON, 1, size, size, 0x10)
            if hwnd and handle:
                user32.SendMessageW(hwnd, 0x80, kind, handle)
    except (OSError, AttributeError, KeyError):
        pass
