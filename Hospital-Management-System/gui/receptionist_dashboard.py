import tkinter as tk
from tkinter import ttk
import db
import datetime
from config import (
    THEME_COLOR, CONTENT_BG, SUCCESS_COLOR, DANGER_COLOR,
    WARNING_COLOR, ACCENT_COLOR, TEXT_DARK, TEXT_LIGHT,
    BORDER_COLOR, FONT_SUBHEADING, FONT_NORMAL,
)
from gui.dashboard_base import BaseDashboard


class ReceptionistDashboard(BaseDashboard):
    NAV_ITEMS = [
        ("Overview",        "", "show_overview"),
        ("Patients",        "", "show_patient_list"),
        ("Appointments",    "", "show_all_appointments"),
        ("---", "", ""),
        ("IPD Admissions",  "", "show_ipd"),
        ("Billing",         "", "show_billing"),
        ("---", "", ""),
        ("Logout",          "", "show_logout"),
    ]

    def show_billing(self):
        self._clear_content()
        from gui.billing import Billing
        Billing(self.content, self.user)

    def show_overview(self):
        self._clear_content()
        self._page_header(
            f"Welcome, {self.user.get('name', '')}",
            datetime.datetime.now().strftime("%A, %d %B %Y"),
        )

        total_patients = len(db.get_all_patients())
        today_apts     = len(db.get_todays_appointments())
        all_beds       = db.get_all_beds()
        avail_beds     = sum(1 for b in all_beds if b["status"] == "Available")
        total_beds     = len(all_beds)
        active_admits  = len(db.get_active_admissions())

        cards = tk.Frame(self.content, bg=CONTENT_BG)
        cards.pack(fill="x", padx=20, pady=(16, 0))
        for c in range(4):
            cards.columnconfigure(c, weight=1)

        self._stat_card(cards, "Total Patients",       total_patients,             THEME_COLOR,   "", 0, 0)
        self._stat_card(cards, "Today's Appointments", today_apts,                 WARNING_COLOR, "", 0, 1)
        self._stat_card(cards, "Beds Available",       f"{avail_beds}/{total_beds}", SUCCESS_COLOR, "", 0, 2)
        self._stat_card(cards, "Active Admissions",    active_admits,              ACCENT_COLOR,  "", 0, 3)

        tk.Frame(self.content, bg=BORDER_COLOR, height=1).pack(fill="x", padx=24, pady=(18, 0))
        tk.Label(self.content, text="Quick Actions", font=FONT_SUBHEADING,
                 bg=CONTENT_BG, fg=TEXT_DARK).pack(anchor="w", padx=24, pady=(12, 8))

        qf = tk.Frame(self.content, bg=CONTENT_BG)
        qf.pack(fill="x", padx=24)
        quick = [
            ("+ Register Patient",   SUCCESS_COLOR, self.show_register_patient),
            ("Book Appointment",     THEME_COLOR,   self.show_book_appointment),
            ("All Patients",         "#475569",     self.show_patient_list),
            ("IPD Admissions",       ACCENT_COLOR,  self.show_ipd),
            ("Billing",              DANGER_COLOR,  self.show_billing),
        ]
        for label, color, cmd in quick:
            tk.Button(qf, text=label, font=FONT_NORMAL, bg=color, fg="white",
                      relief="flat", cursor="hand2", pady=8, padx=14, command=cmd
                      ).pack(side="left", padx=(0, 8))

        tk.Frame(self.content, bg=BORDER_COLOR, height=1).pack(fill="x", padx=24, pady=(18, 0))
        tk.Label(self.content, text="Today's Appointments", font=FONT_SUBHEADING,
                 bg=CONTENT_BG, fg=TEXT_DARK).pack(anchor="w", padx=24, pady=(12, 6))

        today_list = db.get_todays_appointments()
        if not today_list:
            tk.Label(self.content, text="No appointments today.",
                     font=FONT_NORMAL, bg=CONTENT_BG, fg=TEXT_LIGHT).pack(anchor="w", padx=24)
        else:
            tf = tk.Frame(self.content, bg=CONTENT_BG)
            tf.pack(fill="x", padx=24, pady=(0, 16))
            cols = ("patient_id", "patient_name", "doctor", "time_slot", "status")
            tree = ttk.Treeview(tf, columns=cols, show="headings", height=6)
            col_cfg = [
                ("patient_id",   "Patient ID",  100),
                ("patient_name", "Patient",     160),
                ("doctor",       "Doctor",      160),
                ("time_slot",    "Time",         90),
                ("status",       "Status",       90),
            ]
            for col_id, heading, width in col_cfg:
                tree.heading(col_id, text=heading, anchor="w")
                tree.column(col_id, width=width, anchor="w")

            # Subtle light-tinted row backgrounds, matching the palette
            # used on every other dashboard (patient/doctor/appointments)
            # for visual consistency.
            tree.tag_configure("Booked",    background="#dbeafe")
            tree.tag_configure("Completed", background="#dcfce7")
            tree.tag_configure("Cancelled", background="#fee2e2")
            tree.pack(fill="x")
            for a in today_list:
                pat    = db.get_patient_by_id(a.get("patient_id", ""))
                doc    = db.get_doctor_by_id(a.get("doctor_id", ""))
                status = a.get("status", "")
                tree.insert("", "end", tags=(status,), values=(
                    a.get("patient_id", ""),
                    pat.get("name", "—") if pat else "—",
                    f"Dr. {doc.get('name', '—')}" if doc else "—",
                    a.get("time_slot", ""), status,
                ))

    def show_register_patient(self):
        self._clear_content()
        from gui.patient_management import PatientManagement
        PatientManagement(self.content, self.user)

    def show_patient_list(self):
        self._clear_content()
        from gui.patient_management import PatientManagement
        PatientManagement(self.content, self.user)

    def show_book_appointment(self):
        self._clear_content()
        from gui.appointment_scheduling import AppointmentScheduling
        AppointmentScheduling(self.content, self.user)

    def show_all_appointments(self):
        self._clear_content()
        from gui.appointment_scheduling import AppointmentScheduling
        AppointmentScheduling(self.content, self.user)

    def show_ipd(self):
        self._clear_content()
        from gui.ipd_management import IPDManagement
        IPDManagement(self.content, self.user)
