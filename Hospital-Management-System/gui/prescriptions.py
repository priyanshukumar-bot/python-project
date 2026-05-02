"""
Prescription Module.

Two views:
  - WritePrescriptionForm:  Doctor fills in for a specific appointment
  - PrescriptionViewer:     Read-only detail view
"""

import tkinter as tk
from tkinter import messagebox
import datetime
import db
from config import (
    THEME_COLOR, CONTENT_BG, CARD_BG, INPUT_BG,
    DANGER_COLOR, TEXT_DARK, TEXT_LIGHT, BORDER_COLOR,
    FONT_HEADING, FONT_SUBHEADING, FONT_NORMAL, FONT_SMALL,
)
from gui.ui_helpers import pretty_button, make_scrollable


# ─────────────────────────────────────────────
# SHARED: write/edit prescription in a popup window
# ─────────────────────────────────────────────

class WritePrescriptionForm:
    """Modal window for a doctor to write a new prescription."""

    def __init__(self, parent_root, doctor_user, appointment, on_success=None):
        self.root      = parent_root
        self.doctor    = doctor_user
        self.apt       = appointment
        self.on_success = on_success
        self.patient   = db.get_patient_by_id(appointment.get("patient_id", ""))

        self.medicine_rows = []
        self._build()

    def _build(self):
        win = tk.Toplevel(self.root)
        self.win = win
        win.title("Write Prescription")
        win.configure(bg=CONTENT_BG)
        win.geometry("720x720")
        win.transient(self.root)
        win.grab_set()

        scroll = make_scrollable(win, bg=CONTENT_BG)

        outer = tk.Frame(scroll, bg=CONTENT_BG, padx=24, pady=20)
        outer.pack(fill="both", expand=True)

        card = tk.Frame(outer, bg=CARD_BG,
                        highlightthickness=1, highlightbackground=BORDER_COLOR)
        card.pack(fill="x")

        # Header
        hdr = tk.Frame(card, bg=THEME_COLOR, padx=20, pady=16)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Rx  Write Prescription",
                 font=FONT_HEADING, bg=THEME_COLOR, fg="white").pack(anchor="w")
        tk.Label(hdr, text="Complete the form and save — the patient will be able to view it.",
                 font=FONT_SMALL, bg=THEME_COLOR, fg="#bfdbfe").pack(anchor="w", pady=(2, 0))

        body = tk.Frame(card, bg=CARD_BG, padx=24, pady=18)
        body.pack(fill="both", expand=True)

        # Context — patient / date / doctor summary
        ctx = tk.Frame(body, bg="#f1f5f9", padx=14, pady=10)
        ctx.pack(fill="x", pady=(0, 14))

        def ctx_row(label, value):
            r = tk.Frame(ctx, bg="#f1f5f9")
            r.pack(fill="x", pady=1)
            tk.Label(r, text=f"{label}:", font=("Helvetica", 9, "bold"),
                     bg="#f1f5f9", fg=TEXT_DARK, width=14, anchor="w").pack(side="left")
            tk.Label(r, text=value, font=FONT_NORMAL,
                     bg="#f1f5f9", fg=TEXT_DARK).pack(side="left")

        pname = self.patient.get("name", "—") if self.patient else "—"
        pid = self.apt.get("patient_id", "—")
        page = self.patient.get("age", "—") if self.patient else "—"
        pgen = self.patient.get("gender", "—") if self.patient else "—"
        dname = f"Dr. {self.doctor.get('name', '—')}"

        ctx_row("Patient", f"{pname}  (ID: {pid}, Age: {page}, Gender: {pgen})")
        ctx_row("Doctor",  dname)
        ctx_row("Date",    datetime.date.today().strftime("%A, %d %B %Y"))
        apt_date = self.apt.get("date", "")
        if apt_date:
            ctx_row("Appointment", f"{apt_date}  {self.apt.get('time_slot', '')}")

        # Diagnosis
        tk.Label(body, text="Diagnosis / Complaint *",
                 font=("Helvetica", 10, "bold"),
                 bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w", pady=(6, 4))
        self.diag_var = tk.StringVar()
        tk.Entry(body, textvariable=self.diag_var, font=FONT_NORMAL,
                 bg=INPUT_BG, fg=TEXT_DARK, relief="solid", bd=1
                 ).pack(fill="x", ipady=7)

        # Medicines section
        tk.Label(body, text="Medicines",
                 font=FONT_SUBHEADING, bg=CARD_BG, fg=THEME_COLOR
                 ).pack(anchor="w", pady=(16, 4))
        tk.Label(body,
                 text="Add each medicine with dosage, frequency, and duration.",
                 font=FONT_SMALL, bg=CARD_BG, fg=TEXT_LIGHT).pack(anchor="w")

        # Column headers
        hdr_row = tk.Frame(body, bg=CARD_BG)
        hdr_row.pack(fill="x", pady=(8, 2))
        for text, w in [("Medicine Name", 22), ("Dosage", 14),
                        ("Frequency", 14), ("Duration", 12)]:
            tk.Label(hdr_row, text=text, font=("Helvetica", 9, "bold"),
                     bg=CARD_BG, fg=TEXT_LIGHT, width=w, anchor="w"
                     ).pack(side="left", padx=(0, 4))
        tk.Label(hdr_row, text="", width=4, bg=CARD_BG).pack(side="left")

        self.med_container = tk.Frame(body, bg=CARD_BG)
        self.med_container.pack(fill="x", pady=(0, 6))

        # Start with 2 empty rows
        self._add_med_row()
        self._add_med_row()

        pretty_button(body, "+ Add another medicine",
                      command=self._add_med_row,
                      kind="neutral", pady=6, padx=12).pack(anchor="w", pady=(4, 12))

        # Notes
        tk.Label(body, text="Advice / Notes (Optional)",
                 font=("Helvetica", 10, "bold"),
                 bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w", pady=(8, 4))
        self.notes_txt = tk.Text(body, height=4, font=FONT_NORMAL,
                                 bg=INPUT_BG, fg=TEXT_DARK,
                                 relief="solid", bd=1, wrap="word")
        self.notes_txt.pack(fill="x")

        # Buttons
        btn_row = tk.Frame(body, bg=CARD_BG)
        btn_row.pack(fill="x", pady=(18, 0))

        pretty_button(btn_row, "Save Prescription", command=self._save,
                      kind="success", padx=22).pack(side="right")
        pretty_button(btn_row, "Cancel", command=win.destroy,
                      kind="neutral", padx=16).pack(side="right", padx=(0, 8))

    def _add_med_row(self):
        row = tk.Frame(self.med_container, bg=CARD_BG)
        row.pack(fill="x", pady=2)

        vars_ = {}
        for key, placeholder, w in [("name", "e.g. Paracetamol 500mg", 22),
                                     ("dosage", "1 tablet", 14),
                                     ("frequency", "3x daily", 14),
                                     ("duration", "5 days", 12)]:
            v = tk.StringVar()
            e = tk.Entry(row, textvariable=v, font=FONT_NORMAL, width=w,
                         bg=INPUT_BG, fg=TEXT_DARK, relief="solid", bd=1)
            e.pack(side="left", padx=(0, 4), ipady=5)
            vars_[key] = v

        def remove():
            row.destroy()
            if (vars_, row) in self.medicine_rows:
                self.medicine_rows.remove((vars_, row))

        tk.Button(row, text="✕", font=("Helvetica", 9, "bold"),
                  bg=CARD_BG, fg=DANGER_COLOR, relief="flat", cursor="hand2",
                  activebackground="#fee2e2", padx=6,
                  command=remove).pack(side="left")

        self.medicine_rows.append((vars_, row))

    def _save(self):
        diag = self.diag_var.get().strip()
        if not diag:
            messagebox.showwarning("Missing",
                "Please enter a diagnosis or complaint.",
                parent=self.win)
            return

        medicines = []
        for vars_, _ in self.medicine_rows:
            name = vars_["name"].get().strip()
            if not name:
                continue
            medicines.append({
                "name":      name,
                "dosage":    vars_["dosage"].get().strip() or "—",
                "frequency": vars_["frequency"].get().strip() or "—",
                "duration":  vars_["duration"].get().strip() or "—",
            })

        if not medicines:
            messagebox.showwarning("No Medicines",
                "Please add at least one medicine.",
                parent=self.win)
            return

        notes = self.notes_txt.get("1.0", "end").strip()

        rx_data = {
            "patient_id":     self.apt.get("patient_id", ""),
            "patient_name":   self.patient.get("name", "") if self.patient else "",
            "doctor_id":      self.doctor.get("doctor_id", ""),
            "doctor_name":    self.doctor.get("name", ""),
            "appointment_id": self.apt.get("appointment_id", ""),
            "specialization": self.apt.get("specialization", ""),
            "diagnosis":      diag,
            "medicines":      medicines,
            "notes":          notes,
        }
        rx_id = db.create_prescription(rx_data)


        messagebox.showinfo("Prescription Saved",
            f"Prescription {rx_id} saved successfully.\n\n"
            f"The patient can now view it in their dashboard.",
            parent=self.win)
        self.win.destroy()
        if self.on_success:
            try: self.on_success()
            except Exception: pass


# ─────────────────────────────────────────────
# PRESCRIPTION VIEWER  (used by patient)
# ─────────────────────────────────────────────

class PrescriptionViewer:
    """
    Read-only viewer. Shows a list of prescription cards — each card
    displays the diagnosis, medicines, and doctor's notes.
    """

    def __init__(self, parent_frame, user):
        self.parent = parent_frame
        self.user   = user
        self._build()

    def _build(self):
        for w in self.parent.winfo_children():
            w.destroy()

        role = self.user.get("role", "")
        if role == "Patient":
            pid = self.user.get("patient_id", "")
            rxs = db.get_prescriptions_by_patient(pid)
            heading = "My Prescriptions"
        elif role == "Doctor":
            did = self.user.get("doctor_id", "")
            rxs = db.get_prescriptions_by_doctor(did)
            heading = "Prescriptions I've Written"
        else:
            rxs = db.get_all_prescriptions()
            heading = "All Prescriptions"

        # Header
        hdr = tk.Frame(self.parent, bg=CONTENT_BG)
        hdr.pack(fill="x", padx=24, pady=(18, 0))
        tk.Label(hdr, text=heading, font=FONT_HEADING,
                 bg=CONTENT_BG, fg=TEXT_DARK).pack(side="left")
        tk.Label(hdr, text=f"  {len(rxs)} total",
                 font=FONT_NORMAL, bg=CONTENT_BG, fg=TEXT_LIGHT
                 ).pack(side="left", padx=(8, 0))

        tk.Frame(self.parent, bg=BORDER_COLOR, height=1
                 ).pack(fill="x", padx=24, pady=(8, 0))

        if not rxs:
            empty = tk.Frame(self.parent, bg=CONTENT_BG)
            empty.pack(expand=True, fill="both")
            tk.Label(empty, text="No prescriptions yet.",
                     font=FONT_SUBHEADING, bg=CONTENT_BG, fg=TEXT_LIGHT
                     ).pack(pady=(60, 0))
            return

        # List of prescriptions (sorted newest first)
        scroll = make_scrollable(self.parent, bg=CONTENT_BG)

        rxs_sorted = sorted(rxs, key=lambda r: r.get("created_at",
                            datetime.datetime.min), reverse=True)

        for rx in rxs_sorted:
            self._render_card(scroll, rx)

    def _render_card(self, parent, rx):
        card = tk.Frame(parent, bg=CARD_BG,
                        highlightthickness=1, highlightbackground=BORDER_COLOR)
        card.pack(fill="x", padx=24, pady=8)

        # Accent strip
        tk.Frame(card, bg=THEME_COLOR, width=4).pack(side="left", fill="y")

        body = tk.Frame(card, bg=CARD_BG, padx=16, pady=12)
        body.pack(side="left", fill="both", expand=True)

        top = tk.Frame(body, bg=CARD_BG)
        top.pack(fill="x")

        when = rx.get("created_at")
        when_str = when.strftime("%d %b %Y, %I:%M %p") if when else "—"

        tk.Label(top, text=f"Rx  {rx.get('prescription_id', '—')}",
                 font=("Helvetica", 11, "bold"),
                 bg=CARD_BG, fg=THEME_COLOR).pack(side="left")
        tk.Label(top, text=f"  •  {when_str}",
                 font=FONT_SMALL, bg=CARD_BG, fg=TEXT_LIGHT).pack(side="left")

        # Context line (doctor/patient depending on role)
        role = self.user.get("role", "")
        if role == "Patient":
            ctx_text = (f"From Dr. {rx.get('doctor_name', '—')}  "
                        f"({rx.get('specialization', '—')})")
        else:
            ctx_text = (f"For {rx.get('patient_name', '—')}  "
                        f"(ID: {rx.get('patient_id', '—')})")
        tk.Label(body, text=ctx_text, font=FONT_NORMAL,
                 bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w", pady=(2, 6))

        # Diagnosis
        diag = rx.get("diagnosis", "—")
        diag_row = tk.Frame(body, bg=CARD_BG)
        diag_row.pack(fill="x")
        tk.Label(diag_row, text="Diagnosis:", font=("Helvetica", 9, "bold"),
                 bg=CARD_BG, fg=TEXT_LIGHT).pack(side="left")
        tk.Label(diag_row, text=f"  {diag}", font=FONT_NORMAL,
                 bg=CARD_BG, fg=TEXT_DARK, wraplength=600, justify="left"
                 ).pack(side="left", anchor="w")

        # Medicines
        meds = rx.get("medicines", [])
        if meds:
            tk.Label(body, text=f"Medicines ({len(meds)}):",
                     font=("Helvetica", 9, "bold"),
                     bg=CARD_BG, fg=TEXT_LIGHT).pack(anchor="w", pady=(8, 2))
            for m in meds:
                line = (f"  •  {m.get('name', '—')}   —   "
                        f"{m.get('dosage', '—')}, "
                        f"{m.get('frequency', '—')}, "
                        f"for {m.get('duration', '—')}")
                tk.Label(body, text=line, font=FONT_NORMAL,
                         bg=CARD_BG, fg=TEXT_DARK, anchor="w"
                         ).pack(fill="x")

        # Notes
        notes = rx.get("notes", "").strip()
        if notes:
            tk.Label(body, text="Doctor's Notes:",
                     font=("Helvetica", 9, "bold"),
                     bg=CARD_BG, fg=TEXT_LIGHT).pack(anchor="w", pady=(8, 2))
            tk.Label(body, text=notes, font=FONT_NORMAL,
                     bg=CARD_BG, fg=TEXT_DARK, wraplength=600,
                     justify="left").pack(anchor="w")
