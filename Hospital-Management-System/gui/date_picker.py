"""
Compact, reusable Date Picker widget.

Shows a button with the selected date (e.g. "Tue, 22 Apr 2026") that opens
a small popup month calendar. Built from scratch so it has no external
dependency and stays visually consistent with the app theme.

Usage:
    picker = DatePicker(parent, on_change=callback, min_date=date.today())
    picker.pack()
    picker.get()          # "2026-04-22"
"""

import tkinter as tk
import calendar
import datetime
from config import (
    THEME_COLOR, CARD_BG, BORDER_COLOR, TEXT_DARK,
    TEXT_LIGHT, FONT_NORMAL, FONT_SMALL, INPUT_BG,
    DANGER_COLOR,
)

_DAY_LABELS = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]


class DatePicker(tk.Frame):
    """
    A compact date picker.

    Parameters
    ----------
    parent : widget
    initial : datetime.date | str("YYYY-MM-DD") | None
    min_date : datetime.date | None     Earliest selectable date
    max_date : datetime.date | None     Latest selectable date
    on_change : callable(date_str)      Fired whenever the user picks a date
    width : int                         Button width in chars
    """

    def __init__(self, parent, initial=None, min_date=None, max_date=None,
                 on_change=None, width=18):
        super().__init__(parent, bg=parent.cget("bg"))

        self.on_change = on_change
        self.min_date  = min_date
        self.max_date  = max_date

        today = datetime.date.today()
        self._date = self._coerce(initial) or today
        if self.min_date and self._date < self.min_date:
            self._date = self.min_date

        self._popup = None
        self._view_year  = self._date.year
        self._view_month = self._date.month

        self._btn = tk.Button(
            self, text=self._format(self._date), font=FONT_NORMAL,
            bg=INPUT_BG, fg=TEXT_DARK, relief="solid", bd=1, cursor="hand2",
            width=width, anchor="w", padx=10, pady=6,
            activebackground=INPUT_BG, activeforeground=TEXT_DARK,
            command=self._toggle_popup,
        )
        self._btn.pack(side="left")

        # Calendar icon suffix
        self._icon = tk.Label(self, text="📅", bg=INPUT_BG, fg=THEME_COLOR,
                              font=FONT_NORMAL, cursor="hand2",
                              padx=4, pady=4, relief="solid", bd=1)
        self._icon.pack(side="left", padx=(0, 0), ipady=1)
        self._icon.bind("<Button-1>", lambda e: self._toggle_popup())

    # ─────────────────────────────────────────
    # PUBLIC
    # ─────────────────────────────────────────

    def get(self):
        """Return the selected date as YYYY-MM-DD string."""
        return self._date.strftime("%Y-%m-%d")

    # ─────────────────────────────────────────
    # INTERNAL
    # ─────────────────────────────────────────

    @staticmethod
    def _coerce(value):
        if isinstance(value, datetime.date):
            return value
        if isinstance(value, str):
            try:
                return datetime.datetime.strptime(value, "%Y-%m-%d").date()
            except ValueError:
                return None
        return None

    @staticmethod
    def _format(d):
        return d.strftime("%a, %d %b %Y")

    def _toggle_popup(self):
        if self._popup is not None and self._popup.winfo_exists():
            self._close_popup()
        else:
            self._open_popup()

    def _open_popup(self):
        x = self._btn.winfo_rootx()
        y = self._btn.winfo_rooty() + self._btn.winfo_height() + 2

        self._popup = tk.Toplevel(self)
        self._popup.overrideredirect(True)
        self._popup.configure(bg=BORDER_COLOR)
        self._popup.attributes("-topmost", True)
        self._popup.geometry(f"+{x}+{y}")

        # Close on outside click
        self._popup.bind("<FocusOut>", lambda e: self._close_popup())

        self._build_popup()

        # Focus to capture FocusOut for auto-close
        self._popup.focus_set()

    def _close_popup(self):
        if self._popup is not None:
            try:
                self._popup.destroy()
            except Exception:
                pass
            self._popup = None

    def _build_popup(self):
        for w in self._popup.winfo_children():
            w.destroy()

        outer = tk.Frame(self._popup, bg=CARD_BG, padx=1, pady=1)
        outer.pack(padx=1, pady=1)

        # ── Header with prev/next and month/year ─────────────
        hdr = tk.Frame(outer, bg=THEME_COLOR, padx=8, pady=8)
        hdr.pack(fill="x")

        tk.Button(hdr, text="‹", font=("Helvetica", 14, "bold"),
                  bg=THEME_COLOR, fg="white", bd=0, relief="flat", cursor="hand2",
                  activebackground=THEME_COLOR, activeforeground="white",
                  padx=8, command=self._prev_month).pack(side="left")

        title = f"{calendar.month_name[self._view_month]} {self._view_year}"
        tk.Label(hdr, text=title, font=("Helvetica", 11, "bold"),
                 bg=THEME_COLOR, fg="white").pack(side="left", expand=True)

        tk.Button(hdr, text="›", font=("Helvetica", 14, "bold"),
                  bg=THEME_COLOR, fg="white", bd=0, relief="flat", cursor="hand2",
                  activebackground=THEME_COLOR, activeforeground="white",
                  padx=8, command=self._next_month).pack(side="right")

        # ── Day labels ───────────────────────────────────────
        days = tk.Frame(outer, bg=CARD_BG)
        days.pack(fill="x", padx=6, pady=(6, 0))
        for i, d in enumerate(_DAY_LABELS):
            fg = DANGER_COLOR if i >= 5 else TEXT_LIGHT
            tk.Label(days, text=d, font=FONT_SMALL, bg=CARD_BG, fg=fg,
                     width=4).grid(row=0, column=i, padx=1, pady=1)

        # ── Grid of day buttons ──────────────────────────────
        grid = tk.Frame(outer, bg=CARD_BG)
        grid.pack(fill="both", padx=6, pady=(0, 6))

        today      = datetime.date.today()
        first_wday = datetime.date(self._view_year, self._view_month, 1).weekday()  # 0=Monday
        days_in_mo = calendar.monthrange(self._view_year, self._view_month)[1]

        row, col = 0, first_wday
        for day in range(1, days_in_mo + 1):
            d = datetime.date(self._view_year, self._view_month, day)

            # Determine styling
            disabled = (self.min_date and d < self.min_date) or \
                       (self.max_date and d > self.max_date)
            is_today    = (d == today)
            is_selected = (d == self._date)
            is_weekend  = (d.weekday() >= 5)

            if is_selected:
                bg, fg = THEME_COLOR, "white"
            elif disabled:
                bg, fg = CARD_BG, "#cbd5e1"
            elif is_today:
                bg, fg = "#dbeafe", THEME_COLOR
            elif is_weekend:
                bg, fg = CARD_BG, DANGER_COLOR
            else:
                bg, fg = CARD_BG, TEXT_DARK

            btn = tk.Button(
                grid, text=str(day), font=FONT_NORMAL,
                bg=bg, fg=fg, bd=0, relief="flat",
                activebackground="#dbeafe" if not disabled else CARD_BG,
                activeforeground=THEME_COLOR,
                width=3, cursor="hand2" if not disabled else "arrow",
                state="disabled" if disabled else "normal",
                command=lambda dd=d: self._select(dd),
            )
            btn.grid(row=row, column=col, padx=1, pady=1, ipady=2)

            col += 1
            if col > 6:
                col = 0
                row += 1

        # ── Footer ───────────────────────────────────────────
        foot = tk.Frame(outer, bg=CARD_BG, padx=6, pady=6)
        foot.pack(fill="x")

        today_disabled = (self.min_date and today < self.min_date) or \
                         (self.max_date and today > self.max_date)

        tk.Button(foot, text="Today", font=FONT_SMALL,
                  bg=CARD_BG, fg=THEME_COLOR, bd=0, relief="flat", cursor="hand2",
                  state="disabled" if today_disabled else "normal",
                  command=lambda: self._select(today)).pack(side="left")

        tk.Button(foot, text="Close", font=FONT_SMALL,
                  bg=CARD_BG, fg=TEXT_LIGHT, bd=0, relief="flat", cursor="hand2",
                  command=self._close_popup).pack(side="right")

    def _prev_month(self):
        if self._view_month == 1:
            self._view_month = 12
            self._view_year -= 1
        else:
            self._view_month -= 1
        self._build_popup()

    def _next_month(self):
        if self._view_month == 12:
            self._view_month = 1
            self._view_year += 1
        else:
            self._view_month += 1
        self._build_popup()

    def _select(self, d):
        self._date = d
        self._btn.config(text=self._format(d))
        self._close_popup()
        if self.on_change:
            try:
                self.on_change(self.get())
            except Exception:
                pass
