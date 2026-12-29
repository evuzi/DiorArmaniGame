"""Кнопка телеграм-канала в главном меню."""
import webbrowser

URL = 'https://t.me/evuzi13'

def open_channel():
    try:
        webbrowser.open(URL)
    except (OSError, webbrowser.Error):
        pass
