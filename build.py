#!/usr/bin/env python3
"""Собирает VladDiorArmani-Setup.exe (Python и pygame внутри, интернет игроку не нужен).

Нужно: pip install zstandard pillow ; NSIS (makensis) ; доступ к conda-forge и PyPI.
Запуск: python3 installer/build.py
"""
import glob, os, shutil, subprocess, sys, zipfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ENV, STAGE = os.path.join(HERE, 'env'), os.path.join(HERE, 'stage')
APP = os.path.join(STAGE, 'files')

def run(*cmd):
    subprocess.run(cmd, check=True)

if not os.path.isdir(ENV):
    run(sys.executable, os.path.join(HERE, 'get_runtime.py'))
if not glob.glob(os.path.join(HERE, 'pygame_ce-*win_amd64.whl')):
    run(sys.executable, '-m', 'pip', 'download', 'pygame-ce==2.5.9', '--platform', 'win_amd64',
        '--python-version', '3.12', '--only-binary=:all:', '--no-deps', '-d', HERE)

shutil.rmtree(STAGE, ignore_errors=True)
os.makedirs(APP)
skip = shutil.ignore_patterns('__pycache__', '*.pdb', 'test', 'tests', 'idlelib', 'tkinter', 'turtledemo', 'ensurepip',
                              'venv', 'lib2to3', 'distutils', 'pydoc_data', 'site-packages', '_test*', '_tkinter*',
                              '_ssl*', '_hashlib*', '_ctypes_test*')
# интерпретатор
for pattern in ('python.exe', 'pythonw.exe', '*.dll', 'LICENSE_PYTHON.txt'):
    for f in glob.glob(os.path.join(ENV, pattern)):
        shutil.copy(f, APP)
for name in ('Lib', 'DLLs'):
    shutil.copytree(os.path.join(ENV, name), os.path.join(APP, name), ignore=skip)
for f in glob.glob(os.path.join(ENV, 'Library', 'bin', '*.dll')):
    if not os.path.basename(f).startswith(('libssl', 'libcrypto')):
        shutil.copy(f, os.path.join(APP, 'DLLs'))
for f in glob.glob(os.path.join(APP, '**', 'vcamp140.dll'), recursive=True):
    os.remove(f)             # C++ AMP, игре не нужен
# pygame
site = os.path.join(APP, 'Lib', 'site-packages')
with zipfile.ZipFile(glob.glob(os.path.join(HERE, 'pygame_ce-*win_amd64.whl'))[0]) as z:
    z.extractall(site, [n for n in z.namelist() if not n.startswith(('pygame/tests/', 'pygame/docs/', 'pygame/examples/'))])
# игра
game = os.path.join(APP, 'app')
os.makedirs(game)
shutil.copy(os.path.join(ROOT, 'main.py'), game)
for name in ('game', 'assets'):
    shutil.copytree(os.path.join(ROOT, name), os.path.join(game, name), ignore=skip)
# значок: голова Влада
face = Image.open(os.path.join(ROOT, 'assets', 'characters', 'vlad_faces.png')).convert('RGBA').crop((0, 0, 64, 64))
face.resize((256, 256), Image.NEAREST).save(os.path.join(APP, 'vlad.ico'), sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

run('makensis', '-V2', os.path.join(HERE, 'launcher.nsi'))
run('makensis', '-V2', os.path.join(HERE, 'setup.nsi'))
# версия без установки: распаковать и запустить
portable = os.path.join(ROOT, 'VladDiorArmani-portable.zip')
with zipfile.ZipFile(portable, 'w', zipfile.ZIP_DEFLATED) as z:
    for folder, _, names in os.walk(STAGE):
        for n in names:
            path = os.path.join(folder, n)
            z.write(path, os.path.join('VladDiorArmani', os.path.relpath(path, STAGE)))
