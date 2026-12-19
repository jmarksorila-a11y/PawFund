"""PawFund - model classes (the four OOP pillars live here).

Encapsulation : Admin.__password and Donor.__total_donated are private.
Inheritance   : Donor/Admin extend Person; Cat/Dog extend Animal.
Polymorphism  : show_info(), display_profile(), calculate_care_cost(), get_details().
Abstraction   : Person and Animal are abstract base classes.
"""
import hashlib
import hmac
import secrets
from abc import ABC, abstractmethod



class Person(ABC):
    """Abstract parent of every human record in the system."""

    def __init__(self, person_id, name, contact_info=""):
        self._id = person_id
        self._name = name
        self._contact_info = contact_info

    @property
    def id(self):
        return self._id

    @property
    def name(self):
        return self._name

    @property
    def contact_info(self):
        return self._contact_info

    @abstractmethod
    def show_info(self):
        """Return a one-line description of the person."""


class Donor(Person):
    LEVELS = ("Donor", "Supporter", "Regular", "Premium")

    def __init__(self, donor_id, name, email="", phone="", donor_type="Donor",
                 date_added="", total_donated=0.0):
        contact = " | ".join(x for x in (email, phone) if x)
        super().__init__(donor_id, name, contact)
        self.email = email
        self.phone = phone
        self.donor_type = donor_type
        self.date_added = date_added
        self.__total_donated = 0.0          # private financial tally
        self.set_total_donated(total_donated)

    @property
    def code(self):
        return f"D{int(self._id):04d}"

    def get_total_donated(self):
        return self.__total_donated

    def set_total_donated(self, value):
        if value < 0:
            raise ValueError("Total donated cannot be negative.")
        self.__total_donated = float(value)

    def show_info(self):
        return (f"{self.code} - {self.name} ({self.donor_type}) | "
                f"{self.contact_info or 'no contact'} | "
                f"Total given: \u20b1{self.__total_donated:,.2f}")


class Admin(Person):
    """Shelter administrator / manager. Password is stored only as a salted hash."""

    def __init__(self, admin_id, name, username, password_hash):
        super().__init__(admin_id, name, "")
        self.username = username
        self.__password = password_hash

    
    @staticmethod
    def hash_password(raw, salt=None):
        salt = salt or secrets.token_hex(16)
        digest = hashlib.pbkdf2_hmac("sha256", raw.encode(), bytes.fromhex(salt), 120_000)
        return f"{salt}${digest.hex()}"

    def check_password(self, raw):
        try:
            salt, _ = self.__password.split("$", 1)
        except ValueError:
            return False
        return hmac.compare_digest(self.hash_password(raw, salt), self.__password)

    def show_info(self):
        return f"Administrator {self.name} (@{self.username})"



class Animal(ABC):
    SPECIES = ("Cat", "Dog")
    HEALTH = ("Healthy", "Vaccinated", "Recovering", "In Treatment", "Sick")
    _HEALTH_FACTOR = {"Healthy": 1.0, "Vaccinated": 1.1, "Recovering": 1.4,
                      "In Treatment": 1.8, "Sick": 2.0}

    def __init__(self, animal_id, name, health_status, rescue_date):
        self.animal_id = animal_id
        self.name = name
        self.health_status = health_status
        self.rescue_date = rescue_date

    @property
    @abstractmethod
    def species(self):
        ...

    @property
    @abstractmethod
    def base_monthly_cost(self):
        ...

    def calculate_care_cost(self):
        """Estimated monthly care cost in pesos (polymorphic through base_monthly_cost)."""
        return self.base_monthly_cost * self._HEALTH_FACTOR.get(self.health_status, 1.0)

    @abstractmethod
    def display_profile(self):
        ...

    @staticmethod
    def create(animal_id, name, species, health_status, rescue_date):
        """Factory: return a Cat or a Dog depending on species."""
        cls = Cat if species == "Cat" else Dog
        return cls(animal_id, name, health_status, rescue_date)


class Cat(Animal):
    species = "Cat"
    base_monthly_cost = 800

    def __init__(self, animal_id, name, health_status, rescue_date, is_litter_trained=False):
        super().__init__(animal_id, name, health_status, rescue_date)
        self.is_litter_trained = is_litter_trained

    def display_profile(self):
        return (f"{self.name} the cat is {self.health_status.lower()}, rescued on "
                f"{self.rescue_date}. Est. care: \u20b1{self.calculate_care_cost():,.0f}/month "
                f"(litter box, wet food, vet visits).")


class Dog(Animal):
    species = "Dog"
    base_monthly_cost = 1200

    def __init__(self, animal_id, name, health_status, rescue_date, breed_type="Aspin"):
        super().__init__(animal_id, name, health_status, rescue_date)
        self.breed_type = breed_type

    def display_profile(self):
        return (f"{self.name} the dog is {self.health_status.lower()}, rescued on "
                f"{self.rescue_date}. Est. care: \u20b1{self.calculate_care_cost():,.0f}/month "
                f"(dog food, vaccines, walks).")



class Donation:
    def __init__(self, donation_id, donor_id, donor_name, animal_id, target,
                 amount, donation_type, date_received):
        self.donation_id = donation_id
        self.donor_id = donor_id
        self.donor_name = donor_name
        self.animal_id = animal_id
        self.target = target
        self.amount = amount
        self.type = donation_type
        self.date_received = date_received

    def get_details(self):
        return (f"#{self.donation_id}: {self.donor_name} gave \u20b1{self.amount:,.2f} "
                f"({self.type}) to {self.target} on {self.date_received}")
