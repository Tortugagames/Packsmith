import sys
if sys.version_info < (3, 11):
    raise SystemExit('Packsmith benötigt Python 3.11 oder neuer (inklusive Tkinter).')

def main():
    from packsmith import updater
    if '--self-test' in sys.argv:
        from packsmith.ui import App
        return
    try:
        with updater.app_lock():
            from packsmith.ui import App
            App().mainloop()
    except RuntimeError as e:
        import tkinter as tk
        from tkinter import messagebox
        r=tk.Tk();r.withdraw();messagebox.showerror('Packsmith',str(e));r.destroy()

if __name__ == '__main__':main()
