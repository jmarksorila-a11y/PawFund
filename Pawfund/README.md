# PawFund - Donation Management System for Stray Cats and Dogs
Leyte Normal University | BSIT | Object-Oriented Programming Final Project

## Run
    python main.py
Requires Python 3.8+ (Tkinter and SQLite are built in). No pip packages needed.
On Linux, if Tkinter is missing: `sudo apt install python3-tk`.

First launch creates `pawfund.db` with sample data and a default account:
**username `admin` / password `admin123`**

## Registration
Click "Create an account" on the login screen. New administrators must enter the
shelter access code (default `PAWFUND2026`, change `REGISTRATION_CODE` in `pages.py`).

## Files
| File | Purpose |
|---|---|
| `models.py` | Person/Donor/Admin, Animal/Cat/Dog, Donation (the 4 OOP pillars) |
| `database.py` | `Database` class - all SQLite queries |
| `ui.py` | Theme + reusable widgets (buttons, fields, tables, brand panel) |
| `pages.py` | Login, Register, Dashboard, Animals, Donors, Donations, History |
| `main.py` | `PawFundApp` window, sidebar shell, navigation |
| `assets/` | LNU logo (transparent PNG, several sizes) |
