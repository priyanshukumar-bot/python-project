import tkinter as tk
import db
from config import (
    THEME_COLOR, CONTENT_BG, CARD_BG, SUCCESS_COLOR, DANGER_COLOR,
    WARNING_COLOR, ACCENT_COLOR, TEXT_DARK, TEXT_LIGHT, BORDER_COLOR,
    FONT_HEADING, FONT_SUBHEADING, FONT_NORMAL, FONT_SMALL,
)
from utils import (
    calculate_average_age, calculate_average_bill,
    calculate_appointment_completion_rate,
    get_department_counts, get_status_counts, get_payment_status_counts,
    get_bed_occupancy,
    age_statistics, age_histogram, bill_statistics,
)

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

_DARK_FG    = "#1e293b"
_DARK_BG    = "#ffffff"
_CHART_CLRS = [THEME_COLOR, SUCCESS_COLOR, WARNING_COLOR, DANGER_COLOR, ACCENT_COLOR,
               "#0891b2", "#16a34a", "#7c3aed", "#db2777", "#ea580c"]


class AnalyticsDashboard:
    def __init__(self, parent_frame, user):
        self.parent = parent_frame
        self.user   = user
        self._build_ui()

    def _build_ui(self):
        for w in self.parent.winfo_children():
            w.destroy()

        toolbar = tk.Frame(self.parent, bg=CONTENT_BG)
        toolbar.pack(fill="x", padx=24, pady=(18, 0))

        tk.Label(toolbar, text="Analytics & Reports", font=FONT_HEADING,
                 bg=CONTENT_BG, fg=TEXT_DARK).pack(side="left")

        tk.Button(toolbar, text="Refresh Data", font=FONT_NORMAL,
                  bg=THEME_COLOR, fg="white", relief="flat", cursor="hand2",
                  pady=7, padx=14, command=self._refresh
                  ).pack(side="right")

        tk.Frame(self.parent, bg=BORDER_COLOR, height=1).pack(fill="x", padx=24, pady=(10, 0))

        # Scrollable area
        canvas = tk.Canvas(self.parent, bg=CONTENT_BG, highlightthickness=0)
        vsb = tk.Scrollbar(self.parent, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        self._scroll_frame = tk.Frame(canvas, bg=CONTENT_BG)
        wid = canvas.create_window((0, 0), window=self._scroll_frame, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(wid, width=e.width))
        self._scroll_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        def _scroll(event):
            try:
                if event.num == 4:   canvas.yview_scroll(-1, "units")
                elif event.num == 5: canvas.yview_scroll(1, "units")
                else:                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            except Exception:
                pass

        canvas.bind_all("<MouseWheel>", _scroll)
        canvas.bind_all("<Button-4>", _scroll)
        canvas.bind_all("<Button-5>", _scroll)
        self._canvas = canvas

        self._populate()

    def _refresh(self):
        for w in self._scroll_frame.winfo_children():
            w.destroy()
        self._populate()

    def _populate(self):
        frm = self._scroll_frame

        patients     = db.get_all_patients()
        appointments = db.get_all_appointments()
        beds         = db.get_all_beds()
        bills        = db.get_all_bills()

        avg_age       = calculate_average_age(patients)
        avg_bill      = calculate_average_bill(bills)
        completion    = calculate_appointment_completion_rate(appointments)
        bed_info      = get_bed_occupancy(beds)
        dept_counts   = get_department_counts(appointments)
        status_counts = get_status_counts(appointments)
        payment_counts = get_payment_status_counts(bills)

        # ── Summary stat cards ──────────────────────────────────
        tk.Label(frm, text="Summary", font=FONT_SUBHEADING,
                 bg=CONTENT_BG, fg=TEXT_DARK).pack(anchor="w", padx=24, pady=(16, 8))

        cards = tk.Frame(frm, bg=CONTENT_BG)
        cards.pack(fill="x", padx=18)
        for c in range(4):
            cards.columnconfigure(c, weight=1)

        self._stat_card(cards, "Total Patients",        len(patients),             THEME_COLOR,   0, 0)
        self._stat_card(cards, "Total Appointments",    len(appointments),         ACCENT_COLOR,  0, 1)
        self._stat_card(cards, "Total Bills",           len(bills),                WARNING_COLOR, 0, 2)
        self._stat_card(cards, "Beds Available",        bed_info["available"],     SUCCESS_COLOR, 0, 3)

        row2 = tk.Frame(frm, bg=CONTENT_BG)
        row2.pack(fill="x", padx=18)
        for c in range(4):
            row2.columnconfigure(c, weight=1)

        self._stat_card(row2, "Avg. Patient Age",       f"{avg_age} yrs",          "#0891b2",     0, 0)
        self._stat_card(row2, "Avg. Bill Amount",       f"₹{avg_bill:,.0f}",       WARNING_COLOR, 0, 1)
        self._stat_card(row2, "Completion Rate",        f"{completion}%",          SUCCESS_COLOR, 0, 2)
        self._stat_card(row2, "Beds Occupied",          bed_info["occupied"],      DANGER_COLOR,  0, 3)

        # ── Charts ──────────────────────────────────────────────
        charts_row = tk.Frame(frm, bg=CONTENT_BG)
        charts_row.pack(fill="x", padx=18, pady=(18, 0))
        charts_row.columnconfigure(0, weight=1)
        charts_row.columnconfigure(1, weight=1)

        self._pie_chart(charts_row, "Appointment Status", status_counts, 0)
        self._bar_chart(charts_row, "Appointments by Department",
                        dept_counts, _CHART_CLRS, 1)

        # ── Bills: Paid vs Pending pie chart ────────────────────
        if payment_counts:
            bills_row = tk.Frame(frm, bg=CONTENT_BG)
            bills_row.pack(fill="x", padx=18, pady=(10, 0))
            bills_row.columnconfigure(0, weight=1)
            bills_row.columnconfigure(1, weight=1)
            # Green for Paid, amber for Pending — matches the billing screen
            pay_colors = [SUCCESS_COLOR if k == "Paid" else WARNING_COLOR
                          for k in payment_counts.keys()]
            self._pie_chart(bills_row, "Bills: Paid vs Pending",
                            payment_counts, 0, colors=pay_colors)

        # ── NumPy-powered statistics ────────────────────────────
        tk.Label(frm, text="Statistical Insights  (NumPy)",
                 font=FONT_SUBHEADING, bg=CONTENT_BG, fg=TEXT_DARK
                 ).pack(anchor="w", padx=24, pady=(20, 6))

        age_stats  = age_statistics(patients)
        bill_stats = bill_statistics(bills)

        stats_row = tk.Frame(frm, bg=CONTENT_BG)
        stats_row.pack(fill="x", padx=18, pady=(0, 10))
        stats_row.columnconfigure(0, weight=1)
        stats_row.columnconfigure(1, weight=1)

        # Age stats card
        age_card = tk.Frame(stats_row, bg=CARD_BG, padx=18, pady=14,
                            highlightthickness=1, highlightbackground=BORDER_COLOR)
        age_card.grid(row=0, column=0, padx=6, pady=6, sticky="nsew")
        tk.Label(age_card, text="Patient Age Distribution",
                 font=("Helvetica", 11, "bold"),
                 bg=CARD_BG, fg=THEME_COLOR).pack(anchor="w", pady=(0, 8))

        age_rows = [
            ("Patients",         age_stats["count"]),
            ("Mean age",         f"{age_stats['mean']} yrs"),
            ("Median age",       f"{age_stats['median']} yrs"),
            ("Std. deviation",   f"{age_stats['std']}"),
            ("Min / Max",        f"{age_stats['min']} / {age_stats['max']} yrs"),
            ("25th / 75th pct.", f"{age_stats['p25']} / {age_stats['p75']} yrs"),
        ]
        for k, v in age_rows:
            r = tk.Frame(age_card, bg=CARD_BG)
            r.pack(fill="x", pady=1)
            tk.Label(r, text=k, font=FONT_NORMAL, bg=CARD_BG,
                     fg=TEXT_LIGHT, width=18, anchor="w").pack(side="left")
            tk.Label(r, text=str(v), font=("Helvetica", 10, "bold"),
                     bg=CARD_BG, fg=TEXT_DARK).pack(side="left")

        # Revenue stats card
        rev_card = tk.Frame(stats_row, bg=CARD_BG, padx=18, pady=14,
                            highlightthickness=1, highlightbackground=BORDER_COLOR)
        rev_card.grid(row=0, column=1, padx=6, pady=6, sticky="nsew")
        tk.Label(rev_card, text="Revenue Statistics",
                 font=("Helvetica", 11, "bold"),
                 bg=CARD_BG, fg=SUCCESS_COLOR).pack(anchor="w", pady=(0, 8))

        rev_rows = [
            ("Total bills",       bill_stats["count"]),
            ("Total revenue",     f"₹{bill_stats['total']:,.0f}"),
            ("Mean bill",         f"₹{bill_stats['mean']:,.0f}"),
            ("Median bill",       f"₹{bill_stats['median']:,.0f}"),
            ("Std. deviation",    f"₹{bill_stats['std']:,.0f}"),
            ("Min / Max bill",    f"₹{bill_stats['min']:,.0f} / ₹{bill_stats['max']:,.0f}"),
        ]
        for k, v in rev_rows:
            r = tk.Frame(rev_card, bg=CARD_BG)
            r.pack(fill="x", pady=1)
            tk.Label(r, text=k, font=FONT_NORMAL, bg=CARD_BG,
                     fg=TEXT_LIGHT, width=18, anchor="w").pack(side="left")
            tk.Label(r, text=str(v), font=("Helvetica", 10, "bold"),
                     bg=CARD_BG, fg=TEXT_DARK).pack(side="left")

        # ── Age histogram chart ─────────────────────────────────
        age_labels, age_counts = age_histogram(patients)
        if sum(age_counts) > 0:
            hist_row = tk.Frame(frm, bg=CONTENT_BG)
            hist_row.pack(fill="x", padx=18, pady=(10, 0))
            hist_row.columnconfigure(0, weight=1)
            self._histogram_chart(hist_row, "Patient Age Groups (NumPy histogram)",
                                  age_labels, age_counts, 0)

        # Bed occupancy
        tk.Label(frm, text="Bed Occupancy by Ward", font=FONT_SUBHEADING,
                 bg=CONTENT_BG, fg=TEXT_DARK).pack(anchor="w", padx=24, pady=(18, 8))

        ward_info = {}
        for b in beds:
            w = b.get("ward", "General")
            ward_info.setdefault(w, {"total": 0, "occupied": 0})
            ward_info[w]["total"] += 1
            if b.get("status") == "Occupied":
                ward_info[w]["occupied"] += 1

        ward_row = tk.Frame(frm, bg=CONTENT_BG)
        ward_row.pack(fill="x", padx=18, pady=(0, 20))
        ward_colors = [THEME_COLOR, DANGER_COLOR, ACCENT_COLOR]
        for i, (ward, info) in enumerate(ward_info.items()):
            pct = round(info["occupied"] / info["total"] * 100, 1) if info["total"] else 0
            card = tk.Frame(ward_row, bg=CARD_BG, padx=20, pady=16,
                            highlightthickness=1, highlightbackground=BORDER_COLOR)
            card.pack(side="left", fill="both", expand=True, padx=6)
            c = ward_colors[i % len(ward_colors)]
            tk.Label(card, text=ward, font=("Helvetica", 11, "bold"),
                     bg=CARD_BG, fg=c).pack(anchor="w")
            tk.Label(card, text=f"{info['occupied']}/{info['total']} beds occupied",
                     font=FONT_NORMAL, bg=CARD_BG, fg=TEXT_LIGHT).pack(anchor="w")
            tk.Label(card, text=f"{pct}% full", font=("Helvetica", 18, "bold"),
                     bg=CARD_BG, fg=c).pack(anchor="w", pady=(6, 0))

    def _stat_card(self, parent, title, value, color, row, col):
        f = tk.Frame(parent, bg=CARD_BG, padx=14, pady=12,
                     highlightthickness=1, highlightbackground=BORDER_COLOR)
        f.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
        tk.Frame(f, bg=color, height=3).pack(fill="x")
        tk.Label(f, text=str(value), font=("Helvetica", 20, "bold"),
                 bg=CARD_BG, fg=color).pack(anchor="w", pady=(8, 0))
        tk.Label(f, text=title, font=FONT_SMALL,
                 bg=CARD_BG, fg=TEXT_LIGHT).pack(anchor="w")

    def _pie_chart(self, parent, title, data, col, colors=None):
        if not data:
            return
        card = tk.Frame(parent, bg=CARD_BG, padx=10, pady=10,
                        highlightthickness=1, highlightbackground=BORDER_COLOR)
        card.grid(row=0, column=col, padx=6, pady=6, sticky="nsew")
        tk.Label(card, text=title, font=FONT_SUBHEADING,
                 bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w", pady=(0, 8))
        try:
            fig = Figure(figsize=(4.2, 3.2), dpi=80, facecolor=_DARK_BG)
            ax = fig.add_subplot(111)
            ax.set_facecolor(_DARK_BG)
            labels = list(data.keys())
            sizes  = list(data.values())
            clrs   = (colors or _CHART_CLRS)[:len(labels)]
            wedges, texts, autotexts = ax.pie(
                sizes, labels=labels, autopct="%1.0f%%",
                colors=clrs, startangle=90,
                textprops={"color": _DARK_FG, "fontsize": 9})
            for at in autotexts:
                at.set_color(_DARK_FG)
            ax.axis("equal")
            fig.tight_layout()
            cv = FigureCanvasTkAgg(fig, master=card)
            cv.draw()
            cv.get_tk_widget().pack(fill="both", expand=True)
        except Exception as e:
            tk.Label(card, text=f"Chart unavailable:\n{e}", font=FONT_SMALL,
                     bg=CARD_BG, fg=TEXT_LIGHT).pack(expand=True)

    def _bar_chart(self, parent, title, data, colors, col):
        if not data:
            return
        card = tk.Frame(parent, bg=CARD_BG, padx=10, pady=10,
                        highlightthickness=1, highlightbackground=BORDER_COLOR)
        card.grid(row=0, column=col, padx=6, pady=6, sticky="nsew")
        tk.Label(card, text=title, font=FONT_SUBHEADING,
                 bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w", pady=(0, 8))
        try:
            sorted_d = sorted(data.items(), key=lambda x: x[1], reverse=True)[:8]
            labels   = [k[:12] for k, _ in sorted_d]
            values   = [v for _, v in sorted_d]
            clrs     = colors[:len(labels)]

            fig = Figure(figsize=(4.8, 3.2), dpi=80, facecolor=_DARK_BG)
            ax = fig.add_subplot(111)
            ax.set_facecolor(_DARK_BG)
            bars = ax.barh(labels, values, color=clrs, height=0.55)
            ax.tick_params(colors=_DARK_FG, labelsize=8)
            ax.spines[:].set_color(BORDER_COLOR)
            ax.xaxis.label.set_color(_DARK_FG)
            for val, bar in zip(values, bars):
                ax.text(val + 0.1, bar.get_y() + bar.get_height() / 2,
                        str(val), va="center", color=_DARK_FG, fontsize=8)
            fig.tight_layout()
            cv = FigureCanvasTkAgg(fig, master=card)
            cv.draw()
            cv.get_tk_widget().pack(fill="both", expand=True)
        except Exception as e:
            tk.Label(card, text=f"Chart unavailable:\n{e}", font=FONT_SMALL,
                     bg=CARD_BG, fg=TEXT_LIGHT).pack(expand=True)

    def _histogram_chart(self, parent, title, labels, values, col):
        if not labels or sum(values) == 0:
            return
        card = tk.Frame(parent, bg=CARD_BG, padx=10, pady=10,
                        highlightthickness=1, highlightbackground=BORDER_COLOR)
        card.grid(row=0, column=col, padx=6, pady=6, sticky="nsew")
        tk.Label(card, text=title, font=FONT_SUBHEADING,
                 bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w", pady=(0, 8))
        try:
            fig = Figure(figsize=(9.5, 3.2), dpi=80, facecolor=_DARK_BG)
            ax = fig.add_subplot(111)
            ax.set_facecolor(_DARK_BG)
            bars = ax.bar(labels, values, color=THEME_COLOR, width=0.6)
            ax.set_ylabel("Patients", color=_DARK_FG, fontsize=9)
            ax.set_xlabel("Age Group", color=_DARK_FG, fontsize=9)
            ax.tick_params(colors=_DARK_FG, labelsize=9)
            ax.spines[:].set_color(BORDER_COLOR)
            ax.grid(axis="y", linestyle="--", alpha=0.3)
            for val, bar in zip(values, bars):
                if val > 0:
                    ax.text(bar.get_x() + bar.get_width() / 2, val + 0.05,
                            str(val), ha="center", va="bottom",
                            color=_DARK_FG, fontsize=9, fontweight="bold")
            fig.tight_layout()
            cv = FigureCanvasTkAgg(fig, master=card)
            cv.draw()
            cv.get_tk_widget().pack(fill="both", expand=True)
        except Exception as e:
            tk.Label(card, text=f"Chart unavailable:\n{e}", font=FONT_SMALL,
                     bg=CARD_BG, fg=TEXT_LIGHT).pack(expand=True)
