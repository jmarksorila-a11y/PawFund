"""PawFund: A Donation Management System for Stray Cats and Dogs
Leyte Normal University - BSIT - Object-Oriented Programming final project

Run:  python main.py        (default login: admin / admin123)
"""
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import messagebox

from database import Database
from logo_data import LOGOS
from pages import (AnimalsPage, DashboardPage, DonationsPage, DonorsPage, HistoryPage,
                   LoginPage, RegisterPage)
from ui import Theme, draw_icon, font

BASE_DIR = Path(__file__).resolve().parent
ASSETS = BASE_DIR / "assets"
APP_TITLE = "PawFund: A Web-Based Donation Management System for Stray Cats and Dogs"


class NavButton(tk.Frame):
    """Sidebar entry: drawn icon + label + gold marker when active."""

    def __init__(self, parent, text, icon, command):
        super().__init__(parent, bg=Theme.BLUE, cursor="hand2")
        self.icon, self.text, self.command, self.active = icon, text, command, False
        self.marker = tk.Frame(self, bg=Theme.BLUE, width=5)
        self.marker.pack(side="left", fill="y")
        self.canvas = tk.Canvas(self, width=34, height=34, bg=Theme.BLUE, highlightthickness=0)
        self.canvas.pack(side="left", padx=(18, 4), pady=12)
        self.label = tk.Label(self, text=text, bg=Theme.BLUE, fg="white", font=font(12, "bold"),
                              anchor="w", cursor="hand2")
        self.label.pack(side="left", fill="x", expand=True, padx=(8, 0))
        for w in (self, self.canvas, self.label):
            w.bind("<Button-1>", lambda e: self.command())
            w.bind("<Enter>", lambda e: self._paint(hover=True))
            w.bind("<Leave>", lambda e: self._paint())
        self._paint()

    def set_active(self, active):
        self.active = active
        self._paint()

    def _paint(self, hover=False):
        bg = Theme.NAVY_DARK if self.active else ("#3568B8" if hover else Theme.BLUE)
        for w in (self, self.canvas, self.label):
            w.config(bg=bg)
        self.marker.config(bg=Theme.GOLD if self.active else bg)
        self.canvas.delete("icon")
        draw_icon(self.canvas, self.icon, 17, 17, 9, Theme.GOLD if self.active else "white")


class MainShell(tk.Frame):
    """Header bar + sidebar + stacked pages shown after login."""

    NAV = (("dashboard", "Home", "home"), ("donations", "Donations", "heart"),
           ("animals", "Animals", "paw"), ("donors", "Donors", "users"),
           ("history", "History", "history"))

    def __init__(self, parent, app, admin):
        super().__init__(parent, bg=Theme.BG)
        self.app = app
        header = tk.Frame(self, bg=Theme.NAVY, height=72)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, image=app.logos["56"], bg=Theme.NAVY).pack(side="left", padx=(22, 14))
        titles = tk.Frame(header, bg=Theme.NAVY)
        titles.pack(side="left")
        tk.Label(titles, text="PawFund", bg=Theme.NAVY, fg="white", font=font(19, "bold")).pack(anchor="w")
        tk.Label(titles, text="Donation Management System for Stray Cats and Dogs", bg=Theme.NAVY,
                 fg="#B9CBEB", font=font(10)).pack(anchor="w")
        right = tk.Frame(header, bg=Theme.NAVY)
        right.pack(side="right", padx=26)
        tk.Label(right, text=f"Welcome, {admin.name}", bg=Theme.NAVY, fg="white", font=font(12, "bold")).pack(anchor="e")
        self.clock = tk.Label(right, text="", bg=Theme.NAVY, fg="#B9CBEB", font=font(10))
        self.clock.pack(anchor="e")
        tk.Frame(self, bg=Theme.GOLD, height=3).pack(fill="x")

        main = tk.Frame(self, bg=Theme.BG)
        main.pack(fill="both", expand=True)
        side = tk.Frame(main, bg=Theme.BLUE, width=232)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        tk.Frame(side, bg=Theme.BLUE, height=14).pack()
        self.buttons = {}
        for key, text, icon in self.NAV:
            btn = NavButton(side, text, icon, lambda k=key: self.navigate(k))
            btn.pack(fill="x")
            self.buttons[key] = btn
        tk.Frame(side, bg="#4C79C2", height=1).pack(fill="x", padx=20, pady=14)
        NavButton(side, "Logout", "logout", app.logout).pack(fill="x")
        tk.Label(side, text="Leyte Normal University\nTacloban City  \u2022  Est. 1921", bg=Theme.BLUE,
                 fg="#9DB6E3", font=font(9), justify="center").pack(side="bottom", pady=18)

        self.stage = tk.Frame(main, bg=Theme.BG)
        self.stage.pack(side="left", fill="both", expand=True)
        self.pages = {key: cls(self.stage, app) for key, cls in (
            ("dashboard", DashboardPage), ("donations", DonationsPage), ("animals", AnimalsPage),
            ("donors", DonorsPage), ("history", HistoryPage))}
        self.current = None
        self._tick()
        self.navigate("dashboard")

    def navigate(self, key):
        if self.current:
            self.pages[self.current].pack_forget()
            self.buttons[self.current].set_active(False)
        self.current = key
        page = self.pages[key]
        page.pack(fill="both", expand=True)
        self.buttons[key].set_active(True)
        page.on_show()

    def _tick(self):
        self.clock.config(text=datetime.now().strftime("%A, %B %d, %Y   %I:%M %p"))
        self._job = self.after(30_000, self._tick)

    def destroy(self):
        self.after_cancel(self._job)
        super().destroy()


class PawFundApp(tk.Tk):
    def __init__(self):
        super().__init__()
        Theme.init(self)
        self.title(APP_TITLE)
        self.configure(bg=Theme.BG)
        w = min(1360, self.winfo_screenwidth() - 60)
        h = min(820, self.winfo_screenheight() - 90)
        self.geometry(f"{w}x{h}+{(self.winfo_screenwidth() - w) // 2}+{max(10, (self.winfo_screenheight() - h) // 2 - 20)}")
        self.minsize(1200, 680)
        self.logos = {n: tk.PhotoImage(data=data) for n, data in LOGOS.items()}
        self.iconphoto(True, self.logos["56"])
        self.db = Database(BASE_DIR / "pawfund.db")
        self.admin = None
        self.shell = None
        self._toast = None
        self.container = tk.Frame(self, bg=Theme.BG)
        self.container.pack(fill="both", expand=True)
        self.protocol("WM_DELETE_WINDOW", self.quit_app)
        self.show_login()

    
    def _clear_toast(self):
        if self._toast is not None and self._toast.winfo_exists():
            self._toast.destroy()
        self._toast = None

    def _swap(self, widget_cls, *args):
        self._clear_toast()
        for child in self.container.winfo_children():
            child.destroy()
        self.shell = None
        page = widget_cls(self.container, self, *args)
        page.pack(fill="both", expand=True)
        return page

    def show_login(self, prefill=None, message=None):
        page = self._swap(LoginPage)
        if prefill:
            page.prefill(prefill, message)
        else:
            page.username.focus()

    def show_register(self):
        self._swap(RegisterPage).name.focus()

    def show_main(self, admin):
        self.admin = admin
        self._clear_toast()
        self.container.pack_forget()
        for child in self.container.winfo_children():
            child.destroy()
        self.shell = MainShell(self.container, self, admin)
        self.shell.pack(fill="both", expand=True)
        self.container.pack(fill="both", expand=True)

    def logout(self):
        if messagebox.askyesno("Logout", "Do you want to log out of PawFund?", parent=self):
            self.admin = None
            self.show_login()

    def quit_app(self):
        self.db.close()
        self.destroy()

    
    def toast(self, text, kind="success"):
        if self._toast is not None:
            self._toast.destroy()
        color = Theme.GREEN if kind == "success" else Theme.RED
        mark = "\u2713" if kind == "success" else "!"
        self._toast = tk.Label(self, text=f"  {mark}  {text}  ", bg=color, fg="white",
                               font=font(11, "bold"), padx=14, pady=12)
        self._toast.place(relx=1.0, rely=1.0, x=-28, y=-28, anchor="se")
        toast = self._toast
        self.after(3200, lambda: toast.destroy() if toast.winfo_exists() else None)


if __name__ == "__main__":
    PawFundApp().mainloop()
