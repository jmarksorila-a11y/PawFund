"""PawFund - theme + reusable Tkinter widgets (every widget is its own class)."""
import tkinter as tk
from tkinter import ttk, font as tkfont



class Theme:
    NAVY_DARK = "#122650"
    NAVY = "#1E3A6E"
    BLUE = "#2B5BA8"
    ACCENT = "#1F6FD1"
    GOLD = "#E3A92B"
    BG = "#F1F4F9"
    CARD = "#FFFFFF"
    BORDER = "#D6DEEA"
    TEXT = "#1E2A44"
    MUTED = "#6B778C"
    GREEN = "#1E8E4E"
    RED = "#D64541"
    STRIPE = "#F6F8FC"
    FAMILY = "TkDefaultFont"

    @classmethod
    def init(cls, root):
        available = set(tkfont.families(root))
        for name in ("Segoe UI", "SF Pro Text", "Helvetica Neue", "Ubuntu", "Noto Sans",
                     "DejaVu Sans", "Arial"):
            if name in available:
                cls.FAMILY = name
                break
        root.option_add("*Font", (cls.FAMILY, 11))
        for widget in ("Frame", "Canvas", "Label"):
            root.option_add(f"*{widget}.highlightColor", cls.BORDER)
        root.option_add("*TCombobox*Listbox.font", (cls.FAMILY, 11))
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("Treeview", background="white", fieldbackground="white",
                        foreground=cls.TEXT, rowheight=38, borderwidth=0, font=(cls.FAMILY, 10))
        style.configure("Treeview.Heading", background="#E6ECF5", foreground=cls.NAVY,
                        font=(cls.FAMILY, 10, "bold"), relief="flat", padding=(8, 10))
        style.map("Treeview.Heading", background=[("active", "#D9E2F0")])
        style.map("Treeview", background=[("selected", "#1F6FD1")],
                  foreground=[("selected", "white")])
        style.configure("Paw.TCombobox", padding=7, fieldbackground="white", background="white",
                        bordercolor=cls.BORDER, lightcolor=cls.BORDER, darkcolor=cls.BORDER,
                        arrowsize=16)
        style.map("Paw.TCombobox", fieldbackground=[("readonly", "white")],
                  bordercolor=[("focus", cls.ACCENT)])
        style.configure("Vertical.TScrollbar", background="#CBD5E4", troughcolor="#F1F4F9",
                        bordercolor="#F1F4F9", arrowcolor=cls.NAVY, relief="flat")


def font(size=11, weight="normal"):
    return (Theme.FAMILY, size, weight)



def draw_icon(c, kind, cx, cy, s, color, tag="icon"):
    kw = dict(fill=color, outline=color, tags=tag)
    if kind == "paw":
        c.create_oval(cx - .55 * s, cy - .05 * s, cx + .55 * s, cy + .85 * s, **kw)
        for dx, dy in ((-.85, -.2), (-.3, -.8), (.3, -.8), (.85, -.2)):
            c.create_oval(cx + dx * s - .27 * s, cy + dy * s - .34 * s,
                          cx + dx * s + .27 * s, cy + dy * s + .34 * s, **kw)
    elif kind == "heart":
        c.create_oval(cx - s, cy - .9 * s, cx + .05 * s, cy + .15 * s, **kw)
        c.create_oval(cx - .05 * s, cy - .9 * s, cx + s, cy + .15 * s, **kw)
        c.create_polygon(cx - .93 * s, cy - .1 * s, cx + .93 * s, cy - .1 * s, cx, cy + s, **kw)
    elif kind == "home":
        c.create_polygon(cx - s, cy - .05 * s, cx, cy - s, cx + s, cy - .05 * s, **kw)
        c.create_rectangle(cx - .7 * s, cy - .1 * s, cx + .7 * s, cy + .9 * s, **kw)
    elif kind == "users":
        c.create_oval(cx - .38 * s, cy - .95 * s, cx + .38 * s, cy - .2 * s, **kw)
        c.create_arc(cx - .85 * s, cy - .05 * s, cx + .85 * s, cy + 1.5 * s,
                     start=0, extent=180, style="pieslice", **kw)
    elif kind == "list":
        for i in (-.62, 0, .62):
            c.create_rectangle(cx - s, cy + i * s - .13 * s, cx + s, cy + i * s + .13 * s, **kw)
    elif kind == "logout":
        c.create_line(cx - .1 * s, cy - .9 * s, cx - .9 * s, cy - .9 * s, cx - .9 * s,
                      cy + .9 * s, cx - .1 * s, cy + .9 * s, fill=color, width=2, tags=tag)
        c.create_line(cx - .35 * s, cy, cx + .55 * s, cy, fill=color, width=2, tags=tag)
        c.create_polygon(cx + .35 * s, cy - .5 * s, cx + s, cy, cx + .35 * s, cy + .5 * s, **kw)
    elif kind == "history":
        c.create_oval(cx - s, cy - s, cx + s, cy + s, outline=color, width=2, tags=tag)
        c.create_line(cx, cy - .55 * s, cx, cy, cx + .45 * s, cy + .3 * s,
                      fill=color, width=2, tags=tag)


def draw_gradient(canvas, w, h, top, bottom, steps=80):
    def rgb(hex_):
        return [int(hex_[i:i + 2], 16) for i in (1, 3, 5)]
    a, b = rgb(top), rgb(bottom)
    for i in range(steps):
        col = "#%02x%02x%02x" % tuple(int(a[k] + (b[k] - a[k]) * i / (steps - 1)) for k in range(3))
        canvas.create_rectangle(0, h * i / steps, w, h * (i + 1) / steps + 1,
                                fill=col, outline=col, tags="bg")



class FlatButton(tk.Label):
    STYLES = {
        "primary": (Theme.NAVY, "white", Theme.NAVY_DARK),
        "secondary": ("#E4E9F1", Theme.TEXT, "#D0D9E7"),
        "danger": (Theme.RED, "white", "#B5332F"),
        "gold": (Theme.GOLD, Theme.NAVY_DARK, "#CC951F"),
        "ghost": (Theme.CARD, Theme.NAVY, "#E8EEF8"),
    }

    def __init__(self, parent, text, command=None, variant="primary", size=11, padx=22, pady=10):
        bg, fg, hover = self.STYLES[variant]
        super().__init__(parent, text=text, bg=bg, fg=fg, font=font(size, "bold"),
                         padx=padx, pady=pady, cursor="hand2")
        self._bg, self._hover, self._command = bg, hover, command
        self.bind("<Enter>", lambda e: self.config(bg=self._hover))
        self.bind("<Leave>", lambda e: self.config(bg=self._bg))
        self.bind("<ButtonRelease-1>", self._click)

    def _click(self, event):
        if self._command and 0 <= event.x <= self.winfo_width() and 0 <= event.y <= self.winfo_height():
            self._command()


class Card(tk.Frame):
    """White bordered panel with an optional title (like a LabelFrame)."""

    def __init__(self, parent, title=None, pad=18):
        super().__init__(parent, bg=Theme.CARD, highlightthickness=1,
                         highlightbackground=Theme.BORDER)
        if title:
            tk.Label(self, text=title, bg=Theme.CARD, fg=Theme.NAVY,
                     font=font(13, "bold")).pack(anchor="w", padx=pad, pady=(pad - 2, 0))
            tk.Frame(self, bg=Theme.GOLD, height=3, width=44).pack(anchor="w", padx=pad, pady=(6, 0))
        self.body = tk.Frame(self, bg=Theme.CARD)
        self.body.pack(fill="both", expand=True, padx=pad, pady=pad)


class LabeledEntry(tk.Frame):
    def __init__(self, parent, label=None, placeholder="", password=False,
                 bg=Theme.CARD, width=19, size=11):
        super().__init__(parent, bg=bg)
        if label:
            tk.Label(self, text=label, bg=bg, fg=Theme.TEXT, font=font(10, "bold"),
                     anchor="w").pack(fill="x")
        self._box = tk.Frame(self, bg="white", highlightthickness=1,
                             highlightbackground=Theme.BORDER, highlightcolor=Theme.BORDER)
        self._box.pack(fill="x", pady=(4 if label else 0, 0))
        self.entry = tk.Entry(self._box, relief="flat", bd=0, bg="white", fg=Theme.TEXT,
                              insertbackground=Theme.TEXT, font=font(size), width=width,
                              highlightthickness=0)
        self.entry.pack(side="left", fill="x", expand=True, ipady=6, padx=(10, 4))
        self._password, self._placeholder, self._ph_active, self._shown = password, placeholder, False, False
        if password:
            self._toggle = tk.Label(self._box, text="Show", bg="white", fg=Theme.ACCENT,
                                    font=font(9, "bold"), cursor="hand2")
            self._toggle.pack(side="right", padx=10)
            self._toggle.bind("<Button-1>", self._toggle_show)
            self.entry.config(show="\u2022")
        self.entry.bind("<FocusIn>", self._focus_in)
        self.entry.bind("<FocusOut>", self._focus_out)
        self._show_placeholder()

    
    def _show_placeholder(self):
        if self._placeholder and not self.entry.get():
            self._ph_active = True
            self.entry.config(fg="#9AA5B8", show="")
            self.entry.insert(0, self._placeholder)

    def _focus_in(self, _e=None):
        self._box.config(highlightbackground=Theme.ACCENT, highlightcolor=Theme.ACCENT)
        if self._ph_active:
            self.entry.delete(0, "end")
            self._ph_active = False
            self.entry.config(fg=Theme.TEXT)
            self._apply_show()

    def _focus_out(self, _e=None):
        self._box.config(highlightbackground=Theme.BORDER, highlightcolor=Theme.BORDER)
        self._show_placeholder()

    def _apply_show(self):
        if self._password and not self._ph_active:
            self.entry.config(show="" if self._shown else "\u2022")

    def _toggle_show(self, _e=None):
        self._shown = not self._shown
        self._toggle.config(text="Hide" if self._shown else "Show")
        self._apply_show()

    
    def get(self):
        return "" if self._ph_active else self.entry.get().strip()

    def set(self, text):
        self._ph_active = False
        self.entry.config(fg=Theme.TEXT)
        self._apply_show()
        self.entry.delete(0, "end")
        self.entry.insert(0, text)
        if not text and self.focus_get() is not self.entry:
            self._show_placeholder()

    def clear(self):
        self.set("")

    def focus(self):
        self.entry.focus_set()

    def bind_key(self, sequence, func):
        self.entry.bind(sequence, func, add="+")

    def set_readonly(self, readonly=True):
        self.entry.config(state="readonly" if readonly else "normal",
                          readonlybackground="#EEF2F8")


class LabeledCombo(tk.Frame):
    def __init__(self, parent, label, values=(), bg=Theme.CARD, width=19):
        super().__init__(parent, bg=bg)
        if label:
            tk.Label(self, text=label, bg=bg, fg=Theme.TEXT, font=font(10, "bold"),
                     anchor="w").pack(fill="x")
        self.combo = ttk.Combobox(self, values=list(values), state="readonly", width=width,
                                  style="Paw.TCombobox", font=font(11))
        self.combo.pack(fill="x", pady=(4 if label else 0, 0))
        if values:
            self.combo.current(0)

    def get(self):
        return self.combo.get()

    def set(self, value):
        self.combo.set(value)

    def set_values(self, values, keep=True):
        old = self.combo.get()
        self.combo.config(values=list(values))
        if keep and old in values:
            self.combo.set(old)
        elif values:
            self.combo.current(0)
        else:
            self.combo.set("")

    def index(self):
        return self.combo.current()


class SearchBar(tk.Frame):
    def __init__(self, parent, placeholder, command, bg=Theme.BG):
        super().__init__(parent, bg=bg)
        tk.Label(self, text="Search:", bg=bg, fg=Theme.NAVY, font=font(11, "bold")).pack(side="left", padx=(0, 10))
        self.field = LabeledEntry(self, placeholder=placeholder, bg=bg, width=40)
        self.field.pack(side="left", fill="x", expand=True)
        self._command = command
        self.field.bind_key("<KeyRelease>", lambda e: command())
        self.field.bind_key("<Return>", lambda e: command())
        FlatButton(self, "Search", command, variant="secondary", pady=8).pack(side="left", padx=(10, 0))

    def get(self):
        return self.field.get()


class DataTable(tk.Frame):
    """Striped Treeview with scrollbar and an optional clickable Actions column."""

    def __init__(self, parent, columns, on_select=None, on_delete=None):
        super().__init__(parent, bg=Theme.CARD, highlightthickness=1, highlightbackground=Theme.BORDER)
        self._keys = [c[0] for c in columns]
        cols = list(self._keys) + (["actions"] if on_delete else [])
        self.tree = ttk.Treeview(self, columns=cols, show="headings", selectmode="browse")
        for key, heading, width, anchor in columns:
            self.tree.heading(key, text=heading, anchor=anchor)
            self.tree.column(key, width=width, minwidth=50, anchor=anchor, stretch=True)
        if on_delete:
            self.tree.heading("actions", text="Actions", anchor="center")
            self.tree.column("actions", width=90, minwidth=90, anchor="center", stretch=False)
        self.tree.tag_configure("odd", background="white")
        self.tree.tag_configure("even", background=Theme.STRIPE)
        sb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self._base = {key: width for key, _h, width, _a in columns}
        self._on_select, self._on_delete, self._has_actions = on_select, on_delete, bool(on_delete)
        self.tree.bind("<Configure>", self._fit)
        if on_select:
            self.tree.bind("<<TreeviewSelect>>", self._selected)
        if on_delete:
            self.tree.bind("<Button-1>", self._click, add="+")
            self.tree.bind("<Motion>", self._motion)

    def _fit(self, event):
        """Scale columns proportionally so the whole table always fits its frame."""
        avail = event.width - (90 if self._has_actions else 0) - 2
        total = sum(self._base.values())
        for key, base in self._base.items():
            self.tree.column(key, width=max(40, int(avail * base / total)))

    def load(self, rows):
        """rows = [(iid, (value, value, ...)), ...]"""
        self.tree.delete(*self.tree.get_children())
        for i, (iid, values) in enumerate(rows):
            vals = list(values) + (["\u270e     \u2715"] if self._has_actions else [])
            self.tree.insert("", "end", iid=str(iid), values=vals, tags=("even" if i % 2 else "odd",))

    def selected_id(self):
        sel = self.tree.selection()
        return sel[0] if sel else None

    def clear_selection(self):
        self.tree.selection_remove(*self.tree.selection())

    def _selected(self, _e):
        iid = self.selected_id()
        if iid and self._on_select:
            self._on_select(iid)

    def _in_actions(self, event):
        return (self.tree.identify_region(event.x, event.y) == "cell"
                and self.tree.identify_column(event.x) == f"#{len(self._keys) + 1}")

    def _motion(self, event):
        self.tree.config(cursor="hand2" if self._in_actions(event) else "")

    def _click(self, event):
        if not self._in_actions(event):
            return
        iid = self.tree.identify_row(event.y)
        box = self.tree.bbox(iid, f"#{len(self._keys) + 1}")
        if iid and box and event.x - box[0] > box[2] / 2:          # right half = delete
            self.tree.selection_set(iid)
            self.after_idle(lambda: self._on_delete(iid))


class BrandPanel(tk.Canvas):
    """Left-hand gradient panel of the login / registration screens (logo + titles)."""

    def __init__(self, parent, logos):
        super().__init__(parent, highlightthickness=0, bd=0)
        self.logos = logos
        self.bind("<Configure>", self._draw)

    def _draw(self, _e=None):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        draw_gradient(self, w, h, Theme.NAVY_DARK, Theme.BLUE)
        cx = w / 2
        for r, x, y in ((330, w * .05, h * 1.0), (230, w * .98, h * .02), (140, w * .9, h * .88)):
            self.create_oval(x - r, y - r, x + r, y + r, outline="#3E69B3", width=2)
        logo = self.logos["240"] if h >= 700 else self.logos["150"]
        lh = logo.height()
        block = lh + 34 + 30 + 38 + 40 + 58 + 28
        y = max(24, (h - block) / 2)
        self.create_image(cx, y + lh / 2, image=logo)
        y += lh + 34
        self.create_text(cx, y, text="LEYTE NORMAL UNIVERSITY", fill=Theme.GOLD, font=font(19, "bold"))
        y += 30
        self.create_text(cx, y, text="College of Arts and Sciences  \u2022  BS Information Technology",
                         fill="#C9D7F0", font=font(11))
        y += 38
        self.create_line(cx - 60, y, cx + 60, y, fill=Theme.GOLD, width=2)
        y += 40
        title_font = font(38, "bold")
        text_w = tkfont.Font(font=title_font).measure("PawFund")
        gap, icon = 18, 34
        left = cx - (icon + gap + text_w) / 2
        draw_icon(self, "paw", left + icon / 2, y, 16, Theme.GOLD)
        self.create_text(left + icon + gap, y, text="PawFund", fill="white", font=title_font, anchor="w")
        y += 58
        self.create_text(cx, y, text="Donation Management System\nfor Stray Cats and Dogs",
                         fill="#E3EBFA", font=font(14), justify="center")
        self.create_text(cx, h - 26, text="Object-Oriented Programming  \u2022  Final Project",
                         fill="#8FA7D3", font=font(10))
