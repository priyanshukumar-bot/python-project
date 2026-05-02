import tkinter as tk
from tkinter import ttk, messagebox
import db
import datetime
from config import (
    THEME_COLOR, CONTENT_BG, CARD_BG, INPUT_BG, SUCCESS_COLOR, DANGER_COLOR,
    WARNING_COLOR, ACCENT_COLOR, TEXT_DARK, TEXT_LIGHT, BORDER_COLOR,
    FONT_HEADING, FONT_SUBHEADING, FONT_NORMAL, FONT_BUTTON, FONT_SMALL,
)
from gui.dashboard_base import BaseDashboard

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


class DoctorDashboard(BaseDashboard):
    NAV_ITEMS = [
        ("Today's Schedule",  "", "show_today_appointments"),
        ("All Appointments",  "", "show_all_appointments"),
        ("My Patients",       "", "show_my_patients"),
        ("Prescriptions",     "", "show_prescriptions"),
        ("---", "", ""),
        ("My Profile",        "", "show_my_profile"),
        ("Edit Profile",      "", "show_edit_profile"),
        ("Change Password",   "", "show_change_password"),
        ("---", "", ""),
        ("Logout",            "", "show_logout"),
    ]

    def show_prescriptions(self):
        self._clear_content()
        from gui.prescriptions import PrescriptionViewer
        PrescriptionViewer(self.content, self.user)

    # ─────────────────────────────────────────────
    # MY PROFILE
    # ─────────────────────────────────────────────

    def show_my_profile(self):
        self._clear_content()
        self._page_header("My Profile", "Your doctor profile and availability")

        doctor_id = self.user.get("doctor_id", "")
        doc = db.get_doctor_by_id(doctor_id) if doctor_id else None

        if not doc:
            tk.Label(self.content, text="Doctor profile not found.",
                     font=FONT_SUBHEADING, bg=CONTENT_BG, fg=TEXT_LIGHT
                     ).pack(pady=(60, 0))
            return

        canvas = tk.Canvas(self.content, bg=CONTENT_BG, highlightthickness=0)
        vsb    = tk.Scrollbar(self.content, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        frm = tk.Frame(canvas, bg=CONTENT_BG, padx=28, pady=10)
        wid = canvas.create_window((0, 0), window=frm, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(wid, width=e.width))
        frm.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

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

        # Header card
        hdr_card = tk.Frame(frm, bg=CARD_BG, padx=24, pady=20,
                            highlightthickness=1, highlightbackground=BORDER_COLOR)
        hdr_card.pack(fill="x", pady=(0, 14))

        av = tk.Frame(hdr_card, bg=SUCCESS_COLOR, width=60, height=60)
        av.pack(side="left", padx=(0, 20))
        av.pack_propagate(False)
        tk.Label(av, text=doc.get("name", "D")[:1].upper(),
                 font=("Helvetica", 26, "bold"), bg=SUCCESS_COLOR, fg="white"
                 ).place(relx=0.5, rely=0.5, anchor="center")

        info = tk.Frame(hdr_card, bg=CARD_BG)
        info.pack(side="left", fill="both", expand=True)
        tk.Label(info, text=f"Dr. {doc.get('name', '')}",
                 font=("Helvetica", 16, "bold"), bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w")
        tk.Label(info, text=doc.get("specialization", ""),
                 font=FONT_NORMAL, bg=CARD_BG, fg=THEME_COLOR).pack(anchor="w")
        tk.Label(info, text=f"ID: {doc.get('doctor_id', '')}",
                 font=FONT_SMALL, bg=CARD_BG, fg=TEXT_LIGHT).pack(anchor="w")

        tags_f = tk.Frame(info, bg=CARD_BG)
        tags_f.pack(anchor="w", pady=(6, 0))

        def tag(text, color):
            pill = tk.Frame(tags_f, bg=color, padx=10, pady=4)
            pill.pack(side="left", padx=(0, 8))
            tk.Label(pill, text=text, font=FONT_SMALL, bg=color, fg="white").pack()

        tag(f"Exp: {doc.get('experience', 0)} yrs", THEME_COLOR)
        tag(f"Fee: ₹{doc.get('consultation_fee', 0)}", SUCCESS_COLOR)
        tag(doc.get("qualification", "—")[:30], ACCENT_COLOR)

        tk.Button(hdr_card, text="Edit Profile", font=FONT_SMALL,
                  bg=ACCENT_COLOR, fg="white", relief="flat", cursor="hand2",
                  padx=10, pady=5, command=self.show_edit_profile
                  ).pack(side="right", anchor="n")

        def sec(title, color=THEME_COLOR):
            s = tk.LabelFrame(frm, text=f"  {title}  ",
                              font=("Helvetica", 9, "bold"),
                              bg=CARD_BG, fg=color, padx=16, pady=10,
                              relief="groove", bd=1)
            s.pack(fill="x", pady=(0, 10))
            return s

        def frow(parent, label, value, row):
            tk.Label(parent, text=label + ":", font=("Helvetica", 9, "bold"),
                     bg=CARD_BG, fg=TEXT_DARK, anchor="w"
                     ).grid(row=row, column=0, sticky="w", pady=4, padx=(0, 20))
            tk.Label(parent, text=str(value) if value else "—",
                     font=FONT_NORMAL, bg=CARD_BG, fg=TEXT_DARK, anchor="w"
                     ).grid(row=row, column=1, sticky="w", pady=4)

        s1 = sec("Contact & Credentials", THEME_COLOR)
        frow(s1, "Contact Number", doc.get("contact"), 0)
        frow(s1, "Username",       doc.get("username"), 1)

        s2 = sec("Availability Schedule", SUCCESS_COLOR)
        avail_days = doc.get("available_days", [])
        days_f = tk.Frame(s2, bg=CARD_BG)
        days_f.pack(anchor="w")
        for day in DAYS:
            active = day in avail_days
            color  = SUCCESS_COLOR if active else BORDER_COLOR
            fg_c   = "white" if active else TEXT_LIGHT
            pill   = tk.Frame(days_f, bg=color, padx=10, pady=4)
            pill.pack(side="left", padx=(0, 6))
            tk.Label(pill, text=day[:3], font=FONT_SMALL, bg=color, fg=fg_c).pack()

        # Stats
        did  = self.user.get("doctor_id", "")
        apts = db.get_appointments_by_doctor(did) if did else []

        s3 = sec("Appointment Statistics", ACCENT_COLOR)
        stat_row = tk.Frame(s3, bg=CARD_BG)
        stat_row.pack(anchor="w")
        for label, count, color in [
            ("Total",     len(apts),                                            THEME_COLOR),
            ("Completed", sum(1 for a in apts if a.get("status") == "Completed"), SUCCESS_COLOR),
            ("Pending",   sum(1 for a in apts if a.get("status") == "Booked"),    WARNING_COLOR),
            ("Cancelled", sum(1 for a in apts if a.get("status") == "Cancelled"), DANGER_COLOR),
        ]:
            cell = tk.Frame(stat_row, bg=color, padx=14, pady=8)
            cell.pack(side="left", padx=(0, 8))
            tk.Label(cell, text=str(count), font=("Helvetica", 16, "bold"),
                     bg=color, fg="white").pack()
            tk.Label(cell, text=label, font=FONT_SMALL, bg=color, fg="white").pack()

    # ─────────────────────────────────────────────
    # EDIT PROFILE — INLINE, SCROLLABLE
    # ─────────────────────────────────────────────

    def show_edit_profile(self):
        doctor_id = self.user.get("doctor_id", "")
        doc = db.get_doctor_by_id(doctor_id) if doctor_id else None
        if not doc:
            messagebox.showwarning("Not Found", "Doctor profile not found.")
            return

        self._clear_content()

        canvas = tk.Canvas(self.content, bg=CONTENT_BG, highlightthickness=0)
        vsb    = tk.Scrollbar(self.content, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        scroll_frm = tk.Frame(canvas, bg=CONTENT_BG)
        wid = canvas.create_window((0, 0), window=scroll_frm, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(wid, width=e.width))
        scroll_frm.bind("<Configure>",
                        lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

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

        outer = tk.Frame(scroll_frm, bg=CONTENT_BG)
        outer.pack(fill="x", padx=28, pady=16)

        card = tk.Frame(outer, bg=CARD_BG,
                        highlightthickness=1, highlightbackground=BORDER_COLOR)
        card.pack(fill="x")

        hdr = tk.Frame(card, bg=SUCCESS_COLOR, pady=16)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Edit My Profile", font=FONT_HEADING,
                 bg=SUCCESS_COLOR, fg="white").pack()
        tk.Label(hdr, text="Update your contact and availability days",
                 font=FONT_SMALL, bg=SUCCESS_COLOR, fg="#bbf7d0").pack(pady=(4, 0))

        frm = tk.Frame(card, bg=CARD_BG, padx=32, pady=18)
        frm.pack(fill="x")

        tk.Label(frm, text="Read-Only", font=("Helvetica", 8, "bold"),
                 bg=CARD_BG, fg=TEXT_LIGHT).pack(anchor="w", pady=(0, 2))

        ro_f = tk.Frame(frm, bg="#f8fafc", padx=14, pady=10,
                        highlightthickness=1, highlightbackground=BORDER_COLOR)
        ro_f.pack(fill="x", pady=(0, 14))
        for label, val in [
            ("Name",           f"Dr. {doc.get('name', '')}"),
            ("Specialization", doc.get("specialization", "")),
            ("Doctor ID",      doc.get("doctor_id", "")),
            ("Qualification",  doc.get("qualification", "")),
            ("Experience",     f"{doc.get('experience', 0)} years"),
        ]:
            row_f = tk.Frame(ro_f, bg="#f8fafc")
            row_f.pack(fill="x", pady=2)
            tk.Label(row_f, text=f"{label}:", font=("Helvetica", 9, "bold"),
                     bg="#f8fafc", fg=TEXT_DARK, width=18, anchor="w").pack(side="left")
            tk.Label(row_f, text=str(val), font=FONT_NORMAL,
                     bg="#f8fafc", fg=TEXT_DARK).pack(side="left")

        # Editable fields
        tk.Frame(frm, bg=BORDER_COLOR, height=1).pack(fill="x", pady=(6, 12))

        tk.Label(frm, text="Contact Number", font=("Helvetica", 9, "bold"),
                 bg=CARD_BG, fg=TEXT_DARK, anchor="w").pack(fill="x", pady=(0, 4))
        contact_var = tk.StringVar(value=doc.get("contact", ""))
        tk.Entry(frm, textvariable=contact_var, font=FONT_NORMAL, width=36,
                 bg=INPUT_BG, fg=TEXT_DARK, insertbackground=TEXT_DARK,
                 relief="solid", bd=1).pack(fill="x", ipady=7)

        tk.Frame(frm, bg=BORDER_COLOR, height=1).pack(fill="x", pady=(16, 12))
        tk.Label(frm, text="Available Days  (check all that apply)",
                 font=("Helvetica", 9, "bold"), bg=CARD_BG, fg=TEXT_DARK
                 ).pack(fill="x", pady=(0, 8))

        avail_days = doc.get("available_days", [])
        day_vars   = {}
        days_grid  = tk.Frame(frm, bg=CARD_BG)
        days_grid.pack(fill="x")
        for i, day in enumerate(DAYS):
            var = tk.BooleanVar(value=day in avail_days)
            day_vars[day] = var
            row_ = i // 4
            col_ = i % 4
            tk.Checkbutton(days_grid, text=day, variable=var, font=FONT_NORMAL,
                           bg=CARD_BG, fg=TEXT_DARK, selectcolor=INPUT_BG,
                           activebackground=CARD_BG, cursor="hand2"
                           ).grid(row=row_, column=col_, sticky="w", padx=8, pady=4)

        msg_var = tk.StringVar()
        msg_lbl = tk.Label(frm, textvariable=msg_var, font=FONT_SMALL,
                           bg=CARD_BG, fg=DANGER_COLOR)
        msg_lbl.pack(anchor="w", pady=(12, 0))

        def save():
            contact = contact_var.get().strip()
            if contact:
                digits = contact.replace(" ", "").replace("-", "")
                if not digits.isdigit() or len(digits) < 10:
                    msg_var.set("Contact must be ≥ 10 digits.")
                    msg_lbl.config(fg=DANGER_COLOR)
                    return

            selected_days = [d for d, v in day_vars.items() if v.get()]
            if not selected_days:
                msg_var.set("Select at least one available day.")
                msg_lbl.config(fg=DANGER_COLOR)
                return

            # Warn if dropping a day that has upcoming appointments
            old_days = set(doc.get("available_days", []) or [])
            dropped  = old_days - set(selected_days)
            if dropped:
                today_str = datetime.datetime.now().strftime("%Y-%m-%d")
                upcoming = db.get_appointments_by_doctor(doctor_id) or []
                conflicts = []
                for a in upcoming:
                    if a.get("status") in ("Cancelled", "Completed"):
                        continue
                    if a.get("date", "") < today_str:
                        continue
                    try:
                        day = datetime.datetime.strptime(
                            a["date"], "%Y-%m-%d").strftime("%A")
                    except (ValueError, KeyError):
                        continue
                    if day in dropped:
                        conflicts.append(f"  • {a['date']} {a.get('time_slot','')} "
                                         f"({a.get('appointment_id','?')})")
                if conflicts:
                    confirm = messagebox.askyesno(
                        "Appointment Conflict",
                        f"You have {len(conflicts)} upcoming appointment(s) on days "
                        f"you're removing ({', '.join(sorted(dropped))}):\n\n"
                        + "\n".join(conflicts[:8])
                        + ("\n  …" if len(conflicts) > 8 else "")
                        + "\n\nThose appointments will remain booked but on days "
                        "you won't be available. Continue anyway?")
                    if not confirm:
                        return

            db.update_doctor(doctor_id, {
                "contact":        contact,
                "available_days": selected_days,
            })
            msg_var.set("Profile saved successfully!")
            msg_lbl.config(fg=SUCCESS_COLOR)

        btn_row = tk.Frame(frm, bg=CARD_BG)
        btn_row.pack(pady=(16, 24))

        tk.Button(btn_row, text="<  Back to Profile", font=FONT_NORMAL,
                  bg=BORDER_COLOR, fg=TEXT_DARK, relief="flat", cursor="hand2",
                  padx=14, pady=9, command=self.show_my_profile
                  ).pack(side="left", padx=(0, 12))

        tk.Button(btn_row, text="Save Changes", font=FONT_BUTTON,
                  bg=SUCCESS_COLOR, fg="white", relief="flat", cursor="hand2",
                  padx=22, pady=9, command=save).pack(side="left")

    # ─────────────────────────────────────────────
    # TODAY'S SCHEDULE
    # ─────────────────────────────────────────────

    def show_today_appointments(self):
        self._clear_content()
        self._page_header("Today's Schedule",
                          datetime.datetime.now().strftime("%A, %d %B %Y"))

        doctor_id = self.user.get("doctor_id", "")
        apts = ([a for a in db.get_todays_appointments()
                 if a.get("doctor_id") == doctor_id]
                if doctor_id else db.get_todays_appointments())

        stats = tk.Frame(self.content, bg=CONTENT_BG)
        stats.pack(fill="x", padx=24, pady=(14, 0))
        for i in range(3):
            stats.columnconfigure(i, weight=1)

        for i, (s, c) in enumerate([
            ("Booked", THEME_COLOR), ("Completed", SUCCESS_COLOR), ("Cancelled", DANGER_COLOR)
        ]):
            count = sum(1 for a in apts if a.get("status") == s)
            self._stat_card(stats, s, count, c, "", 0, i)

        if not apts:
            frm = tk.Frame(self.content, bg=CONTENT_BG)
            frm.pack(expand=True)
            tk.Label(frm, text="No appointments scheduled for today.",
                     font=FONT_SUBHEADING, bg=CONTENT_BG, fg=TEXT_LIGHT).pack(pady=(40, 0))
            return

        self._appointment_table(apts, on_change=self.show_today_appointments)

    def show_all_appointments(self):
        self._clear_content()
        self._page_header("All My Appointments", "Complete appointment history")
        did  = self.user.get("doctor_id", "")
        apts = db.get_appointments_by_doctor(did) if did else db.get_all_appointments()
        if not apts:
            frm = tk.Frame(self.content, bg=CONTENT_BG)
            frm.pack(expand=True)
            tk.Label(frm, text="No appointments found.",
                     font=FONT_SUBHEADING, bg=CONTENT_BG, fg=TEXT_LIGHT).pack(pady=(60, 0))
            return
        self._appointment_table(apts, on_change=self.show_all_appointments)

    def _appointment_table(self, apts, on_change=None):
        tf = tk.Frame(self.content, bg=CONTENT_BG)
        tf.pack(fill="both", expand=True, padx=24, pady=12)

        cols = ("appointment_id", "patient_id", "patient_name",
                "date", "time_slot", "specialization", "status")
        tree = ttk.Treeview(tf, columns=cols, show="headings", selectmode="browse")
        col_cfg = [
            ("appointment_id", "Appt. ID",       110),
            ("patient_id",     "Patient ID",      100),
            ("patient_name",   "Patient",         160),
            ("date",           "Date",             90),
            ("time_slot",      "Time",             90),
            ("specialization", "Specialization",  140),
            ("status",         "Status",          100),
        ]
        for col_id, heading, width in col_cfg:
            tree.heading(col_id, text=heading, anchor="w")
            tree.column(col_id, width=width, anchor="w")

        tree.tag_configure("Booked",    background="#dbeafe")
        tree.tag_configure("Completed", background="#dcfce7")
        tree.tag_configure("Cancelled", background="#fee2e2")

        vsb = ttk.Scrollbar(tf, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(tf, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        tf.rowconfigure(0, weight=1)
        tf.columnconfigure(0, weight=1)

        seen_apt = set()
        for a in sorted(apts,
                        key=lambda x: (x.get("date", ""), x.get("time_slot", "")),
                        reverse=True):
            apt_id = a.get("appointment_id", "")
            if not apt_id or apt_id in seen_apt:
                continue
            seen_apt.add(apt_id)
            pat    = db.get_patient_by_id(a.get("patient_id", ""))
            status = a.get("status", "")
            try:
                tree.insert("", "end", iid=apt_id, tags=(status,), values=(
                    apt_id, a.get("patient_id", ""),
                    pat.get("name", "—") if pat else "—",
                    a.get("date", ""), a.get("time_slot", ""),
                    a.get("specialization", ""), status,
                ))
            except tk.TclError:
                continue

        ab = tk.Frame(self.content, bg=CONTENT_BG)
        ab.pack(fill="x", padx=24, pady=(0, 12))

        def mark(status):
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("No Selection", "Select an appointment first.")
                return
            apt_id = sel[0]

            # Guard: can only complete on or after appointment date
            if status == "Completed":
                ok, reason = db.appointment_can_be_completed(apt_id)
                if not ok:
                    messagebox.showwarning("Cannot Complete", reason)
                    return

            # Guard: can't cancel last-minute or past appointments
            if status == "Cancelled":
                ok, reason = db.appointment_can_be_cancelled(apt_id, grace_hours=2)
                if not ok:
                    messagebox.showwarning("Cannot Cancel", reason)
                    return

            db.update_appointment_status(apt_id, status)
            messagebox.showinfo("Updated", f"Appointment marked as {status}.")
            if on_change:
                on_change()

        def write_rx():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("No Selection",
                    "Select an appointment to write a prescription for.")
                return
            apt_id = sel[0]
            apt = next((a for a in apts if a.get("appointment_id") == apt_id), None)
            if not apt:
                return
            # Already has a prescription? Warn.
            existing = db.get_prescription_by_appointment(apt_id)
            if existing:
                if not messagebox.askyesno(
                    "Prescription Exists",
                    f"A prescription ({existing.get('prescription_id')}) already "
                    f"exists for this appointment.\n\nWrite another one anyway?"):
                    return
            from gui.prescriptions import WritePrescriptionForm
            WritePrescriptionForm(self.content.winfo_toplevel(),
                                  self.user, apt,
                                  on_success=on_change)

        tk.Button(ab, text="✓  Mark Completed", font=FONT_NORMAL,
                  bg=SUCCESS_COLOR, fg="white", relief="flat", cursor="hand2",
                  pady=7, padx=14, command=lambda: mark("Completed")
                  ).pack(side="left", padx=(0, 6))
        tk.Button(ab, text="Rx  Write Prescription", font=FONT_NORMAL,
                  bg=THEME_COLOR, fg="white", relief="flat", cursor="hand2",
                  pady=7, padx=14, command=write_rx
                  ).pack(side="left", padx=(0, 6))
        tk.Button(ab, text="✕  Cancel Appointment", font=FONT_NORMAL,
                  bg=DANGER_COLOR, fg="white", relief="flat", cursor="hand2",
                  pady=7, padx=14, command=lambda: mark("Cancelled")
                  ).pack(side="left")

    # ─────────────────────────────────────────────
    # MY PATIENTS
    # ─────────────────────────────────────────────

    def show_my_patients(self):
        self._clear_content()
        self._page_header("My Patients", "Patients who have appointments with you")

        did      = self.user.get("doctor_id", "")
        apts     = db.get_appointments_by_doctor(did) if did else []
        pat_ids  = list({a.get("patient_id") for a in apts if a.get("patient_id")})
        patients = [db.get_patient_by_id(pid) for pid in pat_ids]
        patients = [p for p in patients if p]

        if not patients:
            frm = tk.Frame(self.content, bg=CONTENT_BG)
            frm.pack(expand=True)
            tk.Label(frm, text="No patients found.",
                     font=FONT_SUBHEADING, bg=CONTENT_BG, fg=TEXT_LIGHT).pack(pady=(60, 0))
            return

        cards_row = tk.Frame(self.content, bg=CONTENT_BG)
        cards_row.pack(fill="x", padx=24, pady=(14, 0))
        cards_row.columnconfigure(0, weight=1)
        self._stat_card(cards_row, "Total Unique Patients", len(patients), THEME_COLOR, "", 0, 0)

        tf = tk.Frame(self.content, bg=CONTENT_BG)
        tf.pack(fill="both", expand=True, padx=24, pady=12)

        cols = ("patient_id", "name", "age", "gender", "blood_group", "contact", "status")
        tree = ttk.Treeview(tf, columns=cols, show="headings", selectmode="browse")
        col_cfg = [
            ("patient_id",  "Patient ID",   110),
            ("name",        "Name",         180),
            ("age",         "Age",           50),
            ("gender",      "Gender",        80),
            ("blood_group", "Blood Group",   90),
            ("contact",     "Contact",      130),
            ("status",      "Status",        90),
        ]
        for col_id, heading, width in col_cfg:
            tree.heading(col_id, text=heading, anchor="w")
            tree.column(col_id, width=width, anchor="w")

        tree.tag_configure("OPD",        background="#dbeafe")
        tree.tag_configure("Admitted",   background="#fce7f3")
        tree.tag_configure("Discharged", background="#dcfce7")

        vsb = ttk.Scrollbar(tf, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        tf.rowconfigure(0, weight=1)
        tf.columnconfigure(0, weight=1)

        seen_pat = set()
        for p in patients:
            pid = p.get("patient_id", "")
            if not pid or pid in seen_pat:
                continue
            seen_pat.add(pid)
            status = p.get("status", "OPD")
            try:
                tree.insert("", "end", iid=pid, tags=(status,), values=(
                    pid, p.get("name", ""),
                    p.get("age", ""), p.get("gender", ""),
                    p.get("blood_group", ""), p.get("contact", ""), status,
                ))
            except tk.TclError:
                continue
