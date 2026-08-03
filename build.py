import PyInstaller.__main__
import customtkinter
import os

customtkinter_path = os.path.dirname(customtkinter.__file__)

PyInstaller.__main__.run([
    'app.py',
    '--name=SubstationAnalyzer',
    '--onedir',
    '--windowed',
    f'--add-data={customtkinter_path}{os.pathsep}customtkinter/'
])
