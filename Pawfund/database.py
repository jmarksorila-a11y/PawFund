"""PawFund - SQLite access layer (Abstraction: the GUI never writes SQL)."""
import sqlite3
from datetime import datetime
from pathlib import Path

from models import Admin, Animal, Donor, Donation

DONATION_TYPES = ("Cash", "Online (GCash)", "Bank Transfer",
                  "Food Supplies", "Medical Fund", "Pet Supplies")
GENERAL_FUND = "General Shelter Fund"

SCHEMA = """
CREATE TABLE IF NOT EXISTS admin (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS animals (
    animal_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    species TEXT NOT NULL CHECK (species IN ('Cat','Dog')),
    health_status TEXT NOT NULL,
    rescue_date TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS donors (
    donor_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT DEFAULT '',
    phone TEXT DEFAULT '',
    donor_type TEXT NOT NULL DEFAULT 'Donor',
    date_added TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS donations (
    donation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    donor_id INTEGER NOT NULL REFERENCES donors(donor_id) ON DELETE CASCADE,
    animal_id INTEGER REFERENCES animals(animal_id) ON DELETE SET NULL,
    amount REAL NOT NULL CHECK (amount > 0),
    type TEXT NOT NULL,
    date_received TEXT NOT NULL
);
"""

_DONATION_SELECT = """
SELECT * FROM (
    SELECT d.donation_id, d.donor_id, dn.name AS donor_name, d.animal_id,
           COALESCE(a.name || ' (' || a.species || ')', '{fund}') AS target,
           d.amount, d.type, d.date_received
    FROM donations d
    JOIN donors dn ON dn.donor_id = d.donor_id
    LEFT JOIN animals a ON a.animal_id = d.animal_id
)
""".format(fund=GENERAL_FUND)


class Database:
    def __init__(self, path):
        path = Path(path)
        is_new = not path.exists()
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.executescript(SCHEMA)
        if is_new:
            self._seed()

    def close(self):
        self.conn.close()

    
    def username_exists(self, username):
        row = self.conn.execute("SELECT 1 FROM admin WHERE lower(username)=lower(?)",
                                (username,)).fetchone()
        return row is not None

    def add_admin(self, name, username, raw_password):
        self.conn.execute("INSERT INTO admin (name, username, password) VALUES (?,?,?)",
                          (name, username, Admin.hash_password(raw_password)))
        self.conn.commit()

    def get_admin(self, username):
        r = self.conn.execute("SELECT * FROM admin WHERE lower(username)=lower(?)",
                              (username,)).fetchone()
        return Admin(r["id"], r["name"], r["username"], r["password"]) if r else None

   
    def add_animal(self, name, species, health, rescue_date):
        self.conn.execute("INSERT INTO animals (name,species,health_status,rescue_date) VALUES (?,?,?,?)",
                          (name, species, health, rescue_date))
        self.conn.commit()

    def update_animal(self, animal_id, name, species, health, rescue_date):
        self.conn.execute("UPDATE animals SET name=?,species=?,health_status=?,rescue_date=? WHERE animal_id=?",
                          (name, species, health, rescue_date, animal_id))
        self.conn.commit()

    def delete_animal(self, animal_id):
        self.conn.execute("DELETE FROM animals WHERE animal_id=?", (animal_id,))
        self.conn.commit()

    def get_animals(self, search=""):
        like = f"%{search}%"
        return self.conn.execute(
            "SELECT * FROM animals WHERE name LIKE ? OR species LIKE ? OR health_status LIKE ? "
            "ORDER BY animal_id", (like, like, like)).fetchall()

    def get_animal(self, animal_id):
        r = self.conn.execute("SELECT * FROM animals WHERE animal_id=?", (animal_id,)).fetchone()
        return Animal.create(r["animal_id"], r["name"], r["species"],
                             r["health_status"], r["rescue_date"]) if r else None


    def add_donor(self, name, email, phone, level, date_added):
        self.conn.execute("INSERT INTO donors (name,email,phone,donor_type,date_added) VALUES (?,?,?,?,?)",
                          (name, email, phone, level, date_added))
        self.conn.commit()

    def update_donor(self, donor_id, name, email, phone, level, date_added):
        self.conn.execute("UPDATE donors SET name=?,email=?,phone=?,donor_type=?,date_added=? WHERE donor_id=?",
                          (name, email, phone, level, date_added, donor_id))
        self.conn.commit()

    def delete_donor(self, donor_id):
        self.conn.execute("DELETE FROM donors WHERE donor_id=?", (donor_id,))
        self.conn.commit()

    def get_donors(self, search=""):
        like = f"%{search}%"
        return self.conn.execute(
            "SELECT * FROM donors WHERE name LIKE ? OR email LIKE ? OR phone LIKE ? OR donor_type LIKE ? "
            "OR ('D' || printf('%04d', donor_id)) LIKE ? ORDER BY donor_id",
            (like, like, like, like, like)).fetchall()

    def get_donor(self, donor_id):
        r = self.conn.execute("SELECT * FROM donors WHERE donor_id=?", (donor_id,)).fetchone()
        if not r:
            return None
        total = self.conn.execute("SELECT COALESCE(SUM(amount),0) FROM donations WHERE donor_id=?",
                                  (donor_id,)).fetchone()[0]
        return Donor(r["donor_id"], r["name"], r["email"], r["phone"], r["donor_type"],
                     r["date_added"], total)

   
    def add_donation(self, donor_id, animal_id, amount, dtype, date_received):
        self.conn.execute(
            "INSERT INTO donations (donor_id,animal_id,amount,type,date_received) VALUES (?,?,?,?,?)",
            (donor_id, animal_id, amount, dtype, date_received))
        self.conn.commit()

    def delete_donation(self, donation_id):
        self.conn.execute("DELETE FROM donations WHERE donation_id=?", (donation_id,))
        self.conn.commit()

    def get_donations(self, search="", dtype="", limit=None):
        like = f"%{search}%"
        sql = _DONATION_SELECT + " WHERE (donor_name LIKE ? OR target LIKE ? OR type LIKE ?)"
        params = [like, like, like]
        if dtype:
            sql += " AND type = ?"
            params.append(dtype)
        sql += " ORDER BY date_received DESC, donation_id DESC"
        if limit:
            sql += " LIMIT ?"
            params.append(limit)
        return [Donation(r["donation_id"], r["donor_id"], r["donor_name"], r["animal_id"],
                         r["target"], r["amount"], r["type"], r["date_received"])
                for r in self.conn.execute(sql, params).fetchall()]

    
    def total_raised(self):
        return self.conn.execute("SELECT COALESCE(SUM(amount),0) FROM donations").fetchone()[0]

    def count_animals(self):
        return self.conn.execute("SELECT COUNT(*) FROM animals").fetchone()[0]

    def count_donors(self):
        return self.conn.execute("SELECT COUNT(*) FROM donors").fetchone()[0]

    def count_donations(self):
        return self.conn.execute("SELECT COUNT(*) FROM donations").fetchone()[0]

    def totals_by_type(self):
        return [(r["type"], r["total"]) for r in self.conn.execute(
            "SELECT type, SUM(amount) AS total FROM donations GROUP BY type ORDER BY total DESC")]

    
    def _seed(self):
        """First run only: default admin + sample records so the screens aren't empty."""
        self.add_admin("Shelter Administrator", "admin", "admin123")
        animals = [("Snowy", "Cat", "Healthy", "2026-09-10"), ("Max", "Dog", "In Treatment", "2026-09-05"),
                   ("Luna", "Cat", "Healthy", "2026-09-12"), ("Rocky", "Dog", "Vaccinated", "2026-09-08"),
                   ("Mittens", "Cat", "Sick", "2026-09-11"), ("Buddy", "Dog", "Healthy", "2026-09-07")]
        for a in animals:
            self.add_animal(*a)
        donors = [("Juan Dela Cruz", "juan@email.com", "09171234567", "Premium", "2026-09-15"),
                  ("Maria Santos", "maria@email.com", "09981234567", "Regular", "2026-09-20"),
                  ("Pedro Reyes", "pedro@email.com", "09071234567", "Supporter", "2026-09-25"),
                  ("Ana Garcia", "ana@email.com", "09191234567", "Regular", "2026-09-28"),
                  ("Luis Cruz", "luis@email.com", "09231234567", "Donor", "2026-10-01")]
        for d in donors:
            self.add_donor(*d)
        donations = [(1, 2, 500, "Cash", "2026-10-01 11:22:00"), (2, 3, 1200, "Food Supplies", "2026-09-30 09:15:00"),
                     (3, None, 800, "Medical Fund", "2026-09-29 16:45:00"), (4, 5, 2500, "Online (GCash)", "2026-10-02 14:30:00"),
                     (5, None, 350, "Pet Supplies", "2026-10-03 10:05:00"), (1, None, 5000, "Bank Transfer", "2026-10-05 13:40:00"),
                     (2, 4, 1500, "Medical Fund", "2026-10-07 15:10:00"), (3, 1, 630, "Cash", "2026-10-09 08:55:00")]
        for d in donations:
            self.add_donation(*d)

    @staticmethod
    def now():
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
