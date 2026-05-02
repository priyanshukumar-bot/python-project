import tkinter as tk
import db
import datetime
from config import (
    THEME_COLOR, CONTENT_BG, SUCCESS_COLOR, DANGER_COLOR,
    WARNING_COLOR, ACCENT_COLOR, TEXT_DARK, TEXT_LIGHT,
    BORDER_COLOR, FONT_SUBHEADING, FONT_NORMAL, FONT_SMALL,
)
from gui.dashboard_base import BaseDashboard


class AdminDashboard(BaseDashboard):
    NAV_ITEMS = [
        ("Overview",           "", "show_overview"),
        ("Patient Management", "", "show_patients"),
        ("Doctor Management",  "", "show_doctors"),
        ("---", "", ""),
        ("Appointments",       "", "show_appointments"),
        ("IPD / Beds",         "", "show_ipd"),
        ("Billing",            "", "show_billing"),
        ("Analytics",          "", "show_analytics"),
        ("---", "", ""),
        ("Logout",             "", "show_logout"),
    ]

    def show_billing(self):
        self._clear_content()
        from gui.billing import Billing
        Billing(self.content, self.user)

    def show_overview(self):
        self._clear_content()
        self._page_header("Admin Overview",
                          datetime.datetime.now().strftime("%A, %d %B %Y"))

        total_patients = len(db.get_all_patients())
        total_doctors  = len(db.get_all_doctors())
        today_apts     = len(db.get_todays_appointments())
        all_beds       = db.get_all_beds()
        avail_beds     = sum(1 for b in all_beds if b["status"] == "Available")
        total_beds     = len(all_beds)
        active_admits  = len(db.get_active_admissions())
        occupied_beds  = total_beds - avail_beds
        today_list     = db.get_todays_appointments()
        booked_today   = sum(1 for a in today_list if a.get("status") == "Booked")

        # Row 1
        r1 = tk.Frame(self.content, bg=CONTENT_BG)
        r1.pack(fill="x", padx=20, pady=(16, 0))
        for c in range(4):
            r1.columnconfigure(c, weight=1)

        self._stat_card(r1, "Total Patients",       total_patients,             THEME_COLOR,   "", 0, 0)
        self._stat_card(r1, "Total Doctors",        total_doctors,              SUCCESS_COLOR, "", 0, 1)
        self._stat_card(r1, "Today's Appointments", today_apts,                 WARNING_COLOR, "", 0, 2)
        self._stat_card(r1, "Beds Available",       f"{avail_beds}/{total_beds}", ACCENT_COLOR, "", 0, 3)

        # Row 2
        r2 = tk.Frame(self.content, bg=CONTENT_BG)
        r2.pack(fill="x", padx=20)
        r2.columnconfigure(0, weight=1)
        r2.columnconfigure(1, weight=1)
        r2.columnconfigure(2, weight=1)

        self._stat_card(r2, "Active IPD Admissions",  active_admits,  DANGER_COLOR,  "", 0, 0)
        self._stat_card(r2, "Occupied Beds",          occupied_beds,  WARNING_COLOR, "", 0, 1)
        self._stat_card(r2, "Pending Today (Booked)", booked_today,   "#0891b2",     "", 0, 2)

        # Quick Actions
        tk.Frame(self.content, bg=BORDER_COLOR, height=1).pack(fill="x", padx=24, pady=(16, 0))
        tk.Label(self.content, text="Quick Actions", font=FONT_SUBHEADING,
                 bg=CONTENT_BG, fg=TEXT_DARK).pack(anchor="w", padx=24, pady=(12, 8))

        qf = tk.Frame(self.content, bg=CONTENT_BG)
        qf.pack(fill="x", padx=24)
        quick_btns = [
            ("+ Register Patient",   SUCCESS_COLOR, self.show_patients),
            ("+ Add Doctor",         THEME_COLOR,   self.show_doctors),
            ("Today's Appointments", WARNING_COLOR, self.show_appointments),
            ("IPD / Bed Status",     ACCENT_COLOR,  self.show_ipd),
            ("Billing",              DANGER_COLOR,  self.show_billing),
            ("Analytics",            "#0891b2",     self.show_analytics),
        ]
        for label, color, cmd in quick_btns:
            tk.Button(qf, text=label, font=FONT_NORMAL, bg=color, fg="white",
                      relief="flat", cursor="hand2", pady=8, padx=14, command=cmd
                      ).pack(side="left", padx=(0, 8))

        # Today's appointment status
        tk.Frame(self.content, bg=BORDER_COLOR, height=1).pack(fill="x", padx=24, pady=(18, 0))
        tk.Label(self.content, text="Today's Appointment Status", font=FONT_SUBHEADING,
                 bg=CONTENT_BG, fg=TEXT_DARK).pack(anchor="w", padx=24, pady=(12, 8))

        status_counts = {}
        for a in today_list:
            s = a.get("status", "Booked")
            status_counts[s] = status_counts.get(s, 0) + 1

        status_row = tk.Frame(self.content, bg=CONTENT_BG)
        status_row.pack(fill="x", padx=24)

        status_colors = {"Booked": THEME_COLOR, "Completed": SUCCESS_COLOR, "Cancelled": DANGER_COLOR}
        if status_counts:
            for status in ["Booked", "Completed", "Cancelled"]:
                count = status_counts.get(status, 0)
                pill = tk.Frame(status_row, bg=status_colors[status], padx=16, pady=10)
                pill.pack(side="left", padx=(0, 8))
                tk.Label(pill, text=str(count), font=("Helvetica", 18, "bold"),
                         bg=status_colors[status], fg="white").pack()
                tk.Label(pill, text=status, font=FONT_SMALL,
                         bg=status_colors[status], fg="white").pack()
        else:
            tk.Label(status_row, text="No appointments today.",
                     font=FONT_NORMAL, bg=CONTENT_BG, fg=TEXT_LIGHT).pack(anchor="w")

    def show_patients(self):
        self._clear_content()
        from gui.patient_management import PatientManagement
        PatientManagement(self.content, self.user)

    def show_doctors(self):
        self._clear_content()
        from gui.doctor_management import DoctorManagement
        DoctorManagement(self.content, self.user)

    def show_appointments(self):
        self._clear_content()
        from gui.appointment_scheduling import AppointmentScheduling
        AppointmentScheduling(self.content, self.user)

    def show_ipd(self):
        self._clear_content()
        from gui.ipd_management import IPDManagement
        IPDManagement(self.content, self.user)

    def show_analytics(self):
        self._clear_content()
        from gui.analytics_dashboard import AnalyticsDashboard
        AnalyticsDashboard(self.content, self.user)
