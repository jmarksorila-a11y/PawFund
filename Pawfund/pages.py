"""PawFund - every screen of the app is a class (Inheritance: AuthPage / BasePage)."""
import csv
import re
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox

from database import DONATION_TYPES, GENERAL_FUND
from models import Animal, Donor
from ui import (BrandPanel, Card, DataTable, FlatButton, LabeledCombo, LabeledEntry,
                SearchBar, Theme, draw_icon, font)

def valid_date(text, fmt="%Y-%m-%d"):
    try:
        datetime.strptime(text, fmt)
        return True
    except ValueError:
        return False


def peso(value, decimals=2):
    return f"\u20b1{value:,.{decimals}f}"



class AuthPage(tk.Frame):
    """Split layout: brand panel on the left, form on the right."""

    def __init__(self, parent, app):
        super().__init__(parent, bg=Theme.BG)
        self.app = app
        self.columnconfigure(0, weight=11, uniform="auth")
        self.columnconfigure(1, weight=9, uniform="auth")
        self.rowconfigure(0, weight=1)
        BrandPanel(self, app.logos).grid(row=0, column=0, sticky="nsew")
        right = tk.Frame(self, bg=Theme.BG)
        right.grid(row=0, column=1, sticky="nsew")
        right.rowconfigure(0, weight=1)
        right.columnconfigure(0, weight=1)
        self.card = tk.Frame(right, bg=Theme.CARD, highlightthickness=1, highlightbackground=Theme.BORDER)
        self.card.grid(row=0, column=0)
        self.form = tk.Frame(self.card, bg=Theme.CARD)
        self.form.pack(padx=48, pady=40)
        self.error = tk.Label(self.form, text="", bg=Theme.CARD, fg=Theme.RED, font=font(10, "bold"),
                              wraplength=380, justify="left", anchor="w")
        self.build_form()

    def build_form(self):
        raise NotImplementedError

    def heading(self, title, subtitle):
        tk.Label(self.form, text=title, bg=Theme.CARD, fg=Theme.NAVY, font=font(26, "bold")).pack(anchor="w")
        tk.Frame(self.form, bg=Theme.GOLD, height=3, width=54).pack(anchor="w", pady=(6, 8))
        tk.Label(self.form, text=subtitle, bg=Theme.CARD, fg=Theme.MUTED, font=font(11)).pack(anchor="w", pady=(0, 18))

    def show_error(self, text):
        self.error.config(text=text)
        if text:
            self.error.pack(fill="x", pady=(4, 0), before=self._after_error)
        else:
            self.error.pack_forget()

    def focus_first(self):
        pass


class LoginPage(AuthPage):
    def build_form(self):
        self.heading("Welcome back", "Please log in to continue")
        self.username = LabeledEntry(self.form, "Username", placeholder="Enter your username", width=34, size=12)
        self.username.pack(fill="x", pady=(0, 14))
        self.password = LabeledEntry(self.form, "Password", password=True, width=34, size=12)
        self.password.pack(fill="x")
        self._after_error = tk.Frame(self.form, bg=Theme.CARD, height=1)
        self._after_error.pack(fill="x", pady=(12, 0))
        row = tk.Frame(self.form, bg=Theme.CARD)
        row.pack(fill="x", pady=(8, 0))
        FlatButton(row, "Login", self.login, size=12, padx=44, pady=12).pack(side="left")
        FlatButton(row, "Exit", self.app.quit_app, variant="secondary", size=12, padx=36, pady=12).pack(side="left", padx=12)
        tk.Frame(self.form, bg=Theme.BORDER, height=1).pack(fill="x", pady=(26, 16))
        foot = tk.Frame(self.form, bg=Theme.CARD)
        foot.pack(anchor="w")
        tk.Label(foot, text="New to PawFund?", bg=Theme.CARD, fg=Theme.MUTED).pack(side="left")
        link = tk.Label(foot, text="  Create an account", bg=Theme.CARD, fg=Theme.ACCENT,
                        font=font(11, "bold"), cursor="hand2")
        link.pack(side="left")
        link.bind("<Button-1>", lambda e: self.app.show_register())
        self.password.bind_key("<Return>", lambda e: self.login())
        self.username.bind_key("<Return>", lambda e: self.password.focus())

    def prefill(self, username, message=None):
        self.username.set(username)
        self.password.focus()
        if message:
            self.app.toast(message, "success")

    def login(self):
        user, pw = self.username.get(), self.password.get()
        if not user or not pw:
            return self.show_error("Please enter both your username and password.")
        admin = self.app.db.get_admin(user)
        if admin is None or not admin.check_password(pw):
            self.password.clear()
            return self.show_error("Incorrect username or password. Please try again.")
        self.app.show_main(admin)


class RegisterPage(AuthPage):
    def build_form(self):
        self.heading("Create account", "Register a new shelter administrator")
        self.name = LabeledEntry(self.form, "Full Name", placeholder="e.g. Maria Santos", width=34)
        self.name.pack(fill="x", pady=(0, 10))
        self.username = LabeledEntry(self.form, "Username", placeholder="At least 4 letters or numbers", width=34)
        self.username.pack(fill="x", pady=(0, 10))
        pw_row = tk.Frame(self.form, bg=Theme.CARD)
        pw_row.pack(fill="x", pady=(0, 4))
        pw_row.columnconfigure((0, 1), weight=1, uniform="pw")
        self.password = LabeledEntry(pw_row, "Password", password=True, width=14)
        self.password.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.confirm = LabeledEntry(pw_row, "Confirm Password", password=True, width=14)
        self.confirm.grid(row=0, column=1, sticky="ew", padx=(6, 0))
        self.strength = tk.Canvas(self.form, height=6, bg="#E6ECF5", highlightthickness=0)
        self.strength.pack(fill="x", pady=(6, 0))
        self.strength_lbl = tk.Label(self.form, text="Use at least 6 characters", bg=Theme.CARD,
                                     fg=Theme.MUTED, font=font(9), anchor="w")
        self.strength_lbl.pack(fill="x", pady=(2, 10))
        self.password.bind_key("<KeyRelease>", lambda e: self._update_strength())
        self._after_error = tk.Frame(self.form, bg=Theme.CARD, height=1)
        self._after_error.pack(fill="x", pady=(8, 0))
        row = tk.Frame(self.form, bg=Theme.CARD)
        row.pack(fill="x", pady=(8, 0))
        FlatButton(row, "Register", self.register, size=12, padx=40, pady=12).pack(side="left")
        FlatButton(row, "Back to Login", self.app.show_login, variant="secondary", size=12,
                   padx=26, pady=12).pack(side="left", padx=12)
        self.confirm.bind_key("<Return>", lambda e: self.register())

    def _score(self, pw):
        score = (len(pw) >= 6) + (len(pw) >= 10) + bool(re.search(r"[A-Z]", pw) and re.search(r"[a-z]", pw)) \
            + bool(re.search(r"\d", pw)) + bool(re.search(r"[^A-Za-z0-9]", pw))
        return min(score, 4) if pw else 0

    def _update_strength(self):
        score = self._score(self.password.get())
        label = ("Use at least 6 characters", "Weak", "Fair", "Good", "Strong")[score]
        color = ("#E6ECF5", Theme.RED, Theme.GOLD, "#5FAE3C", Theme.GREEN)[score]
        self.strength.delete("all")
        w = self.strength.winfo_width()
        self.strength.create_rectangle(0, 0, w * score / 4, 6, fill=color, outline=color)
        self.strength_lbl.config(text=label)

    def register(self):
        name, user = self.name.get(), self.username.get()
        pw, confirm = self.password.get(), self.confirm.get()
        if not (name and user and pw and confirm):
            return self.show_error("Please fill in every field.")
        if len(name) < 3:
            return self.show_error("Please enter your full name.")
        if not re.fullmatch(r"[A-Za-z0-9_]{4,20}", user):
            return self.show_error("Username must be 4-20 letters, numbers or underscores.")
        if self.app.db.username_exists(user):
            return self.show_error("That username is already taken. Please choose another.")
        if len(pw) < 6:
            return self.show_error("Password must be at least 6 characters long.")
        if pw != confirm:
            return self.show_error("The two passwords do not match.")
        self.app.db.add_admin(name, user, pw)
        self.app.show_login(prefill=user, message="Account created! You can now log in.")



class BasePage(tk.Frame):
    title, subtitle = "", ""

    def __init__(self, parent, app):
        super().__init__(parent, bg=Theme.BG)
        self.app, self.db = app, app.db
        head = tk.Frame(self, bg=Theme.BG)
        head.pack(fill="x", padx=30, pady=(24, 16))
        tk.Label(head, text=self.title, bg=Theme.BG, fg=Theme.NAVY, font=font(24, "bold")).pack(anchor="w")
        tk.Label(head, text=self.subtitle, bg=Theme.BG, fg=Theme.MUTED, font=font(11)).pack(anchor="w")
        self.body = tk.Frame(self, bg=Theme.BG)
        self.body.pack(fill="both", expand=True, padx=30, pady=(0, 26))
        self.build()

    def build(self):
        raise NotImplementedError

    def on_show(self):
        pass


class DashboardPage(BasePage):
    title = "Dashboard"
    subtitle = "Overview of the shelter's donations, animals and donors"

    def build(self):
        self.body.columnconfigure((0, 1, 2), weight=1, uniform="stat")
        self.body.rowconfigure(1, weight=1)
        self.values = {}
        specs = (("raised", "Total Donations Raised", "heart", Theme.NAVY),
                 ("animals", "Rescued Cats & Dogs", "paw", Theme.GREEN),
                 ("donors", "Active Donors", "users", Theme.RED))
        for i, (key, label, icon, color) in enumerate(specs):
            card = tk.Frame(self.body, bg=Theme.CARD, highlightthickness=1, highlightbackground=Theme.BORDER)
            card.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 10, 0 if i == 2 else 10))
            tk.Frame(card, bg=color, height=4).pack(fill="x")
            inner = tk.Frame(card, bg=Theme.CARD)
            inner.pack(fill="x", padx=22, pady=20)
            cv = tk.Canvas(inner, width=64, height=64, bg=Theme.CARD, highlightthickness=0)
            cv.pack(side="left")
            cv.create_oval(2, 2, 62, 62, fill=color, outline=color)
            draw_icon(cv, icon, 32, 32 if icon != "users" else 34, 15, "white")
            txt = tk.Frame(inner, bg=Theme.CARD)
            txt.pack(side="left", padx=16)
            tk.Label(txt, text=label, bg=Theme.CARD, fg=Theme.MUTED, font=font(11)).pack(anchor="w")
            self.values[key] = tk.Label(txt, text="0", bg=Theme.CARD, fg=color, font=font(30, "bold"))
            self.values[key].pack(anchor="w")
        lower = tk.Frame(self.body, bg=Theme.BG)
        lower.grid(row=1, column=0, columnspan=3, sticky="nsew", pady=(22, 0))
        lower.columnconfigure(0, weight=3, uniform="low")
        lower.columnconfigure(1, weight=2, uniform="low")
        lower.rowconfigure(0, weight=1)
        left = tk.Frame(lower, bg=Theme.BG)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        tk.Label(left, text="Recent Donations", bg=Theme.BG, fg=Theme.NAVY, font=font(15, "bold")).pack(anchor="w", pady=(0, 8))
        self.table = DataTable(left, [("donor", "Donor Name", 170, "w"), ("type", "Donation Type", 130, "w"),
                                      ("amount", "Amount", 110, "w"), ("date", "Date Received", 130, "w")])
        self.table.pack(fill="both", expand=True)
        right = tk.Frame(lower, bg=Theme.BG)
        right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        tk.Label(right, text="Donations by Type", bg=Theme.BG, fg=Theme.NAVY, font=font(15, "bold")).pack(anchor="w", pady=(0, 8))
        self.chart = tk.Canvas(right, bg=Theme.CARD, highlightthickness=1, highlightbackground=Theme.BORDER)
        self.chart.pack(fill="both", expand=True)
        self.chart.bind("<Configure>", lambda e: self._draw_chart())
        self._chart_data = []

    def on_show(self):
        self.values["raised"].config(text=peso(self.db.total_raised(), 0))
        self.values["animals"].config(text=str(self.db.count_animals()))
        self.values["donors"].config(text=str(self.db.count_donors()))
        self.table.load([(d.donation_id, (d.donor_name, d.type, peso(d.amount, 0), d.date_received[:10]))
                         for d in self.db.get_donations(limit=8)])
        self._chart_data = self.db.totals_by_type()
        self._draw_chart()

    def _draw_chart(self):
        c = self.chart
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        if not self._chart_data:
            c.create_text(w / 2, h / 2, text="No donations yet", fill=Theme.MUTED, font=font(12))
            return
        top = max(v for _, v in self._chart_data)
        n = len(self._chart_data)
        row_h = min(52, (h - 30) / n)
        y = 24
        colors = (Theme.NAVY, Theme.BLUE, Theme.ACCENT, Theme.GREEN, Theme.GOLD, Theme.RED)
        for i, (label, value) in enumerate(self._chart_data):
            c.create_text(20, y, text=label, anchor="w", fill=Theme.TEXT, font=font(10, "bold"))
            bar_w = max(4, (w - 60) * value / top * 0.78)
            c.create_rectangle(20, y + 12, 20 + bar_w, y + 28, fill=colors[i % len(colors)], outline="")
            c.create_text(26 + bar_w, y + 20, text=peso(value, 0), anchor="w", fill=Theme.MUTED, font=font(9, "bold"))
            y += row_h


class CrudPage(BasePage):
    """Shared layout for Animals / Donors: form card on the left, searchable table on the right."""
    search_hint = ""
    form_title = ""

    def build(self):
        self.body.columnconfigure(1, weight=1)
        self.body.rowconfigure(0, weight=1)
        self.form_card = Card(self.body, self.form_title)
        self.form_card.grid(row=0, column=0, sticky="ns", padx=(0, 22))
        self.form_card.config(width=312)
        self.form_card.pack_propagate(False)
        self.selected = None
        fields = tk.Frame(self.form_card.body, bg=Theme.CARD)
        fields.pack(fill="x")
        self.build_form(fields)
        btns = tk.Frame(self.form_card.body, bg=Theme.CARD)
        btns.pack(fill="x", pady=(18, 0))
        btns.columnconfigure((0, 1), weight=1, uniform="b")
        FlatButton(btns, "Add", self.add).grid(row=0, column=0, sticky="ew", padx=(0, 5), pady=(0, 10))
        FlatButton(btns, "Update", self.update_record, variant="secondary").grid(row=0, column=1, sticky="ew", padx=(5, 0), pady=(0, 10))
        FlatButton(btns, "Delete", self.delete_selected, variant="danger").grid(row=1, column=0, sticky="ew", padx=(0, 5))
        FlatButton(btns, "Clear", self.clear, variant="secondary").grid(row=1, column=1, sticky="ew", padx=(5, 0))
        self.info = tk.Label(self.form_card.body, text="Select a row to see details.", bg="#F1F5FB", fg=Theme.TEXT,
                             font=font(10), wraplength=300, justify="left", anchor="nw", padx=12, pady=10)
        self.info.pack(fill="x", pady=(18, 0))
        right = tk.Frame(self.body, bg=Theme.BG)
        right.grid(row=0, column=1, sticky="nsew")
        self.search = SearchBar(right, self.search_hint, self.refresh)
        self.search.pack(fill="x", pady=(0, 14))
        self.table = DataTable(right, self.columns, on_select=self.on_select, on_delete=self.delete_row)
        self.table.pack(fill="both", expand=True)

    def on_show(self):
        self.refresh()

    def clear(self):
        self.selected = None
        self.table.clear_selection()
        self.clear_form()
        self.info.config(text="Select a row to see details.")

    def delete_row(self, iid):
        self.selected = int(iid)
        self.delete_selected()

    def delete_selected(self):
        if self.selected is None:
            return self.app.toast("Select a record first.", "error")
        if messagebox.askyesno("Confirm delete", self.confirm_text(), parent=self.app):
            self.remove(self.selected)
            self.clear()
            self.refresh()
            self.app.toast("Record deleted.", "success")


class AnimalsPage(CrudPage):
    title = "Manage Animals"
    subtitle = "Add, update and track rescued stray cats and dogs"
    form_title = "Animal Details"
    search_hint = "Search by name, species or health status..."
    columns = [("id", "ID", 50, "center"), ("name", "Name", 120, "w"), ("species", "Species", 80, "w"),
               ("health", "Health Status", 120, "w"), ("date", "Date Rescued", 125, "w")]

    def build_form(self, parent):
        self.name = LabeledEntry(parent, "Name", placeholder="e.g. Bella")
        self.name.pack(fill="x", pady=(0, 12))
        self.species = LabeledCombo(parent, "Species", Animal.SPECIES)
        self.species.pack(fill="x", pady=(0, 12))
        self.health = LabeledCombo(parent, "Health Status", Animal.HEALTH)
        self.health.pack(fill="x", pady=(0, 12))
        self.date = LabeledEntry(parent, "Date Rescued (YYYY-MM-DD)")
        self.date.pack(fill="x")
        self.date.set(datetime.now().strftime("%Y-%m-%d"))

    def refresh(self):
        rows = self.db.get_animals(self.search.get())
        self.table.load([(r["animal_id"], (r["animal_id"], r["name"], r["species"], r["health_status"],
                                           r["rescue_date"])) for r in rows])

    def clear_form(self):
        self.name.clear()
        self.species.set(Animal.SPECIES[0])
        self.health.set(Animal.HEALTH[0])
        self.date.set(datetime.now().strftime("%Y-%m-%d"))

    def on_select(self, iid):
        animal = self.db.get_animal(int(iid))
        if not animal:
            return
        self.selected = animal.animal_id
        self.name.set(animal.name)
        self.species.set(animal.species)
        self.health.set(animal.health_status)
        self.date.set(animal.rescue_date)
        self.info.config(text=animal.display_profile())         

    def _read(self):
        name, date = self.name.get(), self.date.get()
        if not name:
            self.app.toast("Please enter the animal's name.", "error")
        elif not valid_date(date):
            self.app.toast("Date must be in YYYY-MM-DD format.", "error")
        else:
            return name, self.species.get(), self.health.get(), date

    def add(self):
        data = self._read()
        if data:
            self.db.add_animal(*data)
            self.clear()
            self.refresh()
            self.app.toast(f"{data[0]} was added to the rescue list.", "success")

    def update_record(self):
        if self.selected is None:
            return self.app.toast("Select an animal from the table first.", "error")
        data = self._read()
        if data:
            self.db.update_animal(self.selected, *data)
            self.refresh()
            self.app.toast("Animal profile updated.", "success")

    def confirm_text(self):
        return "Delete this animal profile? Donations given to this animal will move to the General Fund."

    def remove(self, record_id):
        self.db.delete_animal(record_id)


class DonorsPage(CrudPage):
    title = "Manage Donors"
    subtitle = "Keep track of one-time and recurring donors"
    form_title = "Donor Details"
    search_hint = "Search by name, email, phone or level..."
    columns = [("id", "ID", 62, "w"), ("name", "Name", 128, "w"), ("email", "Email", 150, "w"),
               ("phone", "Phone", 128, "w"), ("level", "Level", 86, "w"), ("date", "Date Added", 104, "w")]

    def build_form(self, parent):
        parent.columnconfigure((0, 1), weight=1, uniform="df")
        self.name = LabeledEntry(parent, "Name", placeholder="e.g. Juan Dela Cruz")
        self.name.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        self.email = LabeledEntry(parent, "Email", placeholder="e.g. juan@email.com")
        self.email.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        self.phone = LabeledEntry(parent, "Phone", placeholder="09171234567", width=9)
        self.phone.grid(row=2, column=0, sticky="ew", padx=(0, 6), pady=(0, 10))
        self.level = LabeledCombo(parent, "Level", Donor.LEVELS, width=9)
        self.level.grid(row=2, column=1, sticky="ew", padx=(6, 0), pady=(0, 10))
        self.code = LabeledEntry(parent, "Donor ID", width=9)
        self.code.grid(row=3, column=0, sticky="ew", padx=(0, 6))
        self.date = LabeledEntry(parent, "Date Added", width=9)
        self.date.grid(row=3, column=1, sticky="ew", padx=(6, 0))
        self.clear_form()

    def refresh(self):
        rows = self.db.get_donors(self.search.get())
        self.table.load([(r["donor_id"], (f"D{r['donor_id']:04d}", r["name"], r["email"], r["phone"],
                                          r["donor_type"], r["date_added"])) for r in rows])

    def clear_form(self):
        self.code.set_readonly(False)
        self.code.set("Auto-generated")
        self.code.set_readonly(True)
        for f in (self.name, self.email, self.phone):
            f.clear()
        self.level.set(Donor.LEVELS[0])
        self.date.set(datetime.now().strftime("%Y-%m-%d"))

    def on_select(self, iid):
        donor = self.db.get_donor(int(iid))
        if not donor:
            return
        self.selected = donor.id
        self.code.set_readonly(False)
        self.code.set(donor.code)
        self.code.set_readonly(True)
        self.name.set(donor.name)
        self.email.set(donor.email)
        self.phone.set(donor.phone)
        self.level.set(donor.donor_type)
        self.date.set(donor.date_added)
        self.info.config(text=donor.show_info())

    def _read(self):
        name, email, phone, date = self.name.get(), self.email.get(), self.phone.get(), self.date.get()
        if not name:
            self.app.toast("Please enter the donor's name.", "error")
        elif email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            self.app.toast("Please enter a valid email address.", "error")
        elif phone and not re.fullmatch(r"[0-9+\-\s]{7,15}", phone):
            self.app.toast("Phone number should contain 7-15 digits.", "error")
        elif not valid_date(date):
            self.app.toast("Date must be in YYYY-MM-DD format.", "error")
        else:
            return name, email, phone, self.level.get(), date

    def add(self):
        data = self._read()
        if data:
            self.db.add_donor(*data)
            self.clear()
            self.refresh()
            self.app.toast(f"{data[0]} was added as a donor.", "success")

    def update_record(self):
        if self.selected is None:
            return self.app.toast("Select a donor from the table first.", "error")
        data = self._read()
        if data:
            self.db.update_donor(self.selected, *data)
            self.refresh()
            self.app.toast("Donor record updated.", "success")

    def confirm_text(self):
        return "Delete this donor? Their donation records will also be removed."

    def remove(self, record_id):
        self.db.delete_donor(record_id)


class DonationsPage(BasePage):
    title = "Log and Manage Donations"
    subtitle = "Record monetary and in-kind donations for the shelter or a specific animal"

    def build(self):
        self.body.columnconfigure(0, weight=1)
        self.body.rowconfigure(1, weight=1)
        form = Card(self.body, "Log a New Donation")
        form.grid(row=0, column=0, sticky="ew")
        f = form.body
        f.columnconfigure((0, 1), weight=1, uniform="d")
        self.donor = LabeledCombo(f, "Donor")
        self.donor.grid(row=0, column=0, sticky="ew", padx=(0, 10), pady=(0, 12))
        self.target = LabeledCombo(f, "Animal / Fund")
        self.target.grid(row=0, column=1, sticky="ew", padx=(10, 0), pady=(0, 12))
        row2 = tk.Frame(f, bg=Theme.CARD)
        row2.grid(row=1, column=0, columnspan=2, sticky="ew")
        row2.columnconfigure((0, 1, 2), weight=1, uniform="r")
        self.type = LabeledCombo(row2, "Donation Type", DONATION_TYPES)
        self.type.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.amount = LabeledEntry(row2, "Amount / Estimated Value (\u20b1)", placeholder="e.g. 500.00")
        self.amount.grid(row=0, column=1, sticky="ew", padx=10)
        self.when = LabeledEntry(row2, "Donation Date & Time")
        self.when.grid(row=0, column=2, sticky="ew", padx=(10, 0))
        FlatButton(f, "Log Donation", self.log, size=12, padx=36, pady=11).grid(
            row=2, column=1, sticky="e", pady=(16, 0))
        tk.Label(f, text="Tip: for in-kind gifts (food, supplies) enter their estimated peso value.",
                 bg=Theme.CARD, fg=Theme.MUTED, font=font(9)).grid(row=2, column=0, sticky="w", pady=(16, 0))
        mid = tk.Frame(self.body, bg=Theme.BG)
        mid.grid(row=1, column=0, sticky="nsew", pady=(20, 0))
        mid.columnconfigure(0, weight=1)
        mid.rowconfigure(1, weight=1)
        top = tk.Frame(mid, bg=Theme.BG)
        top.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        tk.Label(top, text="Recent Donations (Historical log)", bg=Theme.BG, fg=Theme.NAVY,
                 font=font(15, "bold")).pack(side="left")
        FlatButton(top, "View Full Records", lambda: self.app.shell.navigate("history"),
                   pady=8).pack(side="right")
        self.table = DataTable(mid, [("no", "No.", 50, "center"), ("donor", "Donor", 170, "w"),
                                     ("target", "Animal / Fund", 170, "w"), ("amount", "Amount", 110, "w"),
                                     ("type", "Type", 130, "w"), ("time", "Logged Time", 160, "w")],
                               on_delete=self.delete_row)
        self.table.grid(row=1, column=0, sticky="nsew")
        self._donor_ids, self._animal_ids = [], [None]

    def on_show(self):
        donors = self.db.get_donors()
        self._donor_ids = [r["donor_id"] for r in donors]
        self.donor.set_values([f"D{r['donor_id']:04d} - {r['name']}" for r in donors])
        animals = self.db.get_animals()
        self._animal_ids = [None] + [r["animal_id"] for r in animals]
        self.target.set_values([GENERAL_FUND] + [f"{r['name']} ({r['species']}, ID {r['animal_id']:03d})"
                                                 for r in animals])
        self.when.set(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self.refresh()

    def refresh(self):
        self.table.load([(d.donation_id, (i, d.donor_name, d.target, peso(d.amount), d.type, d.date_received))
                         for i, d in enumerate(self.db.get_donations(limit=10), 1)])

    def log(self):
        if not self._donor_ids:
            return self.app.toast("Add a donor first before logging a donation.", "error")
        raw = self.amount.get().replace(",", "").replace("\u20b1", "")
        try:
            amount = float(raw)
            if amount <= 0:
                raise ValueError
        except ValueError:
            return self.app.toast("Enter a valid amount greater than zero.", "error")
        when = self.when.get()
        if not valid_date(when, "%Y-%m-%d %H:%M:%S"):
            return self.app.toast("Date & time must look like 2026-10-02 14:30:15.", "error")
        self.db.add_donation(self._donor_ids[self.donor.index()], self._animal_ids[self.target.index()],
                             amount, self.type.get(), when)
        self.amount.clear()
        self.when.set(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self.refresh()
        self.app.toast(f"Donation of {peso(amount)} logged. Thank you!", "success")

    def delete_row(self, iid):
        if messagebox.askyesno("Confirm delete", "Delete this donation record?", parent=self.app):
            self.db.delete_donation(int(iid))
            self.refresh()
            self.app.toast("Donation deleted.", "success")


class HistoryPage(BasePage):
    title = "Donation History"
    subtitle = "Complete ledger of every processed donation"
    ALL = "All Types"

    def build(self):
        self.body.columnconfigure(0, weight=1)
        self.body.rowconfigure(1, weight=1)
        bar = tk.Frame(self.body, bg=Theme.BG)
        bar.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        self.search = SearchBar(bar, "Search by donor, animal / fund or type...", self.refresh)
        self.search.pack(side="left", fill="x", expand=True)
        self.filter = LabeledCombo(bar, "", (self.ALL,) + DONATION_TYPES, bg=Theme.BG, width=16)
        self.filter.pack(side="left", padx=(14, 0), pady=(0, 0))
        self.filter.combo.bind("<<ComboboxSelected>>", lambda e: self.refresh())
        FlatButton(bar, "Export CSV", self.export, variant="gold", pady=9).pack(side="left", padx=(14, 0))
        self.table = DataTable(self.body, [("id", "Ref #", 70, "center"), ("donor", "Donor", 170, "w"),
                                           ("target", "Animal / Fund", 180, "w"), ("amount", "Amount", 120, "w"),
                                           ("type", "Type", 140, "w"), ("time", "Date Received", 170, "w")],
                               on_delete=self.delete_row)
        self.table.grid(row=1, column=0, sticky="nsew")
        self.summary = tk.Label(self.body, text="", bg=Theme.BG, fg=Theme.NAVY, font=font(12, "bold"), anchor="e")
        self.summary.grid(row=2, column=0, sticky="e", pady=(10, 0))
        self._rows = []

    def on_show(self):
        self.refresh()

    def refresh(self):
        kind = self.filter.get()
        self._rows = self.db.get_donations(self.search.get(), "" if kind in ("", self.ALL) else kind)
        self.table.load([(d.donation_id, (f"#{d.donation_id:04d}", d.donor_name, d.target, peso(d.amount),
                                          d.type, d.date_received)) for d in self._rows])
        total = sum(d.amount for d in self._rows)
        self.summary.config(text=f"{len(self._rows)} record(s)   \u2022   Total: {peso(total)}")

    def delete_row(self, iid):
        if messagebox.askyesno("Confirm delete", "Delete this donation record?", parent=self.app):
            self.db.delete_donation(int(iid))
            self.refresh()
            self.app.toast("Donation deleted.", "success")

    def export(self):
        if not self._rows:
            return self.app.toast("There are no records to export.", "error")
        path = filedialog.asksaveasfilename(parent=self.app, defaultextension=".csv", initialfile="pawfund_donations.csv",
                                            filetypes=[("CSV file", "*.csv")])
        if path:
            with open(path, "w", newline="", encoding="utf-8-sig") as fh:
                w = csv.writer(fh)
                w.writerow(["Ref #", "Donor", "Animal / Fund", "Amount", "Type", "Date Received"])
                for d in self._rows:
                    w.writerow([d.donation_id, d.donor_name, d.target, f"{d.amount:.2f}", d.type, d.date_received])
            self.app.toast("Donations exported successfully.", "success")
