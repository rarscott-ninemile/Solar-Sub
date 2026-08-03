import sys
import customtkinter as ctk
from gui import SubstationApp

def main():
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")

    app = SubstationApp()
    app.mainloop()

if __name__ == "__main__":
    main()
