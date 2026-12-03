import sys
import os
from pathlib import Path
if sys.version_info < (3, 11):
    raise SystemExit('Packsmith benötigt Python 3.11 oder neuer (inklusive Tkinter).')


def main():
    from packsmith import updater, desktop
    if '--self-test' in sys.argv:
        from packsmith.ui import App
        return
    if os.name=='nt' and Path(sys.executable).name.lower()!='pythonw.exe':
        import subprocess
        # Also handles restart from the old 1.2 updater (which used python.exe).
        subprocess.Popen([str(desktop.pythonw()),str(Path(__file__).resolve()),*sys.argv[1:]],cwd=Path(__file__).resolve().parent,creationflags=subprocess.CREATE_NO_WINDOW)
        return
    try:
        desktop.app_id()
        with updater.app_lock():
            from packsmith.ui import App
            App().mainloop()
    except Exception as e:
        import tkinter as tk
        from tkinter import messagebox
        r=tk.Tk();r.withdraw();messagebox.showerror('Packsmith',str(e));r.destroy()

if __name__ == '__main__':main()
