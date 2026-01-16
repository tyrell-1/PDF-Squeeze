import PyInstaller.__main__
import os
import tkinterdnd2

dnd_path = os.path.dirname(tkinterdnd2.__file__)

args = [
    'main.py',
    '--name=PDF Squeeze',
    '--onefile',
    '--windowed',
    '--clean',
    '--icon=assets/icons/icon.ico',
    '--add-data=assets;assets',
    '--add-binary=gsdll64.dll;.',
    f'--add-data={dnd_path};tkinterdnd2',
    '--hidden-import=pkg_resources',
    '--hidden-import=PIL._tkinter_finder',
]

PyInstaller.__main__.run(args)
print("✅ Build Complete!")