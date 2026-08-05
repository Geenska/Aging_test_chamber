import sys
import os

# Asegurar que el directorio python_app esté en el path de Python
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gui.app import AgingChamberApp

if __name__ == "__main__":
    app = AgingChamberApp()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()
