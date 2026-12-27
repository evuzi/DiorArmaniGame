#!/usr/bin/env python3
"""Пересобирает всю графику:  python3 tools/build.py  (нужен Pillow)."""
import vlad, room
vlad.build(); room.build()
print('Графика пересобрана.')
