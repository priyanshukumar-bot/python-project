import tkinter as tk
from tkinter import ttk, messagebox
import db
from config import (
    THEME_COLOR, CONTENT_BG, CARD_BG, INPUT_BG, SUCCESS_COLOR, DANGER_COLOR,
    WARNING_COLOR, ACCENT_COLOR, TEXT_DARK, TEXT_LIGHT, BORDER_COLOR,
    FONT_HEADING, FONT_SUBHEADING, FONT_NORMAL, FONT_BUTTON, FONT_SMALL,
    BLOOD_GROUPS, GENDERS,
)
from gui.dashboard_base import BaseDashboard


class PatientDashboard(BaseDashboard):
    NAV_ITEMS = [
        ("My Profile",        "", "show_profile"),
        ("Edit Profile",      "", "show_edit_profile"),
        ("My Appointments",   "", "show_appointments"),
        ("Book Appointment",  "", "show_book_appointment"),
        ("My Prescriptions",  "", "show_prescriptions"),
        ("---", "", ""),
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

    def show_profile(self):
        self._clear_content()
        self._page_header("My Profile", "Your personal and medical details")

        pid = self.user.get("patient_id", "")
        p   = db.get_patient_by_id(pid) if pid else None

        if not p:
            tk.Label(self.content, text="Profile not found. Please contact reception.",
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

        # Profile header card
        hdr = tk.Frame(frm, bg=CARD_BG, padx=24, pady=20,
                       highlightthickness=1, highlightbackground=BORDER_COLOR)
        hdr.pack(fill="x", pady=(0, 14))

        status = p.get("status", "OPD")
        av_clr = (THEME_COLOR if status == "OPD" else
                  DANGER_COLOR if status == "Admitted" else "#64748b")

        av = tk.Frame(hdr, bg=av_clr, width=60, height=60)
        av.pack(side="left", padx=(0, 20))
        av.pack_propagate(False)
        tk.Label(av, text=p.get("name", "?")[:1].upper(),
                 font=("Helvetica", 26, "bold"), bg=av_clr, fg="white"
                 ).place(relx=0.5, rely=0.5, anchor="center")

        info = tk.Frame(hdr, bg=CARD_BG)
        info.pack(side="left", fill="both", expand=True)
        tk.Label(info, text=p.get("name", ""), font=("Helvetica", 16, "bold"),
                 bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w")
        tk.Label(info, text=f"Patient ID: {p.get('patient_id', '')}",
                 font=FONT_NORMAL, bg=CARD_BG, fg=TEXT_LIGHT).pack(anchor="w")

        tags_f = tk.Frame(info, bg=CARD_BG)
        tags_f.pack(anchor="w", pady=(6, 0))

        def tag(text, color):
            pill = tk.Frame(tags_f, bg=color, padx=10, pady=4)
            pill.pack(side="left", padx=(0, 8))
            tk.Label(pill, text=text, font=FONT_SMALL, bg=color, fg="white").pack()

        tag(f"Age: {p.get('age', '—')}", THEME_COLOR)
        tag(p.get("gender", "—"), ACCENT_COLOR)
        tag(p.get("blood_group", "—"), DANGER_COLOR)
        tag(status, SUCCESS_COLOR if status == "OPD" else WARNING_COLOR)

        tk.Button(hdr, text="Edit Profile", font=FONT_SMALL,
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

        s1 = sec("Contact & Address", THEME_COLOR)
        frow(s1, "Contact Number",    p.get("contact"),           0)
        frow(s1, "Emergency Contact", p.get("emergency_contact"), 1)
        frow(s1, "Address",           p.get("address"),           2)
        frow(s1, "Aadhar No.",        p.get("aadhar"),            3)

        s2 = sec("Medical History", DANGER_COLOR)
        mh = p.get("medical_history", {})
        frow(s2, "Known Allergies",    mh.get("allergies"),    0)
        frow(s2, "Past Diseases",      mh.get("past_diseases"),1)
        frow(s2, "Previous Surgeries", mh.get("surgeries"),    2)

        s3 = sec("Registration", "#64748b")
        reg_at = p.get("registered_at")
        frow(s3, "Registered By", p.get("registered_by"),                                     0)
        frow(s3, "Registered On", reg_at.strftime("%d %b %Y, %I:%M %p") if reg_at else "—", 1)

    # ─────────────────────────────────────────────
    # EDIT PROFILE — INLINE, SCROLLABLE
    # ─────────────────────────────────────────────

    def show_edit_profile(self):
        pid = self.user.get("patient_id", "")
        p   = db.get_patient_by_id(pid) if pid else None
        if not p:
            messagebox.showwarning("Not Found", "Could not find your profile.")
            return

        self._clear_content()

        # Full scrollable canvas inside the content frame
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

        # Inner card centred in the scroll frame
        outer = tk.Frame(scroll_frm, bg=CONTENT_BG)
        outer.pack(fill="x", padx=28, pady=16)

        card = tk.Frame(outer, bg=CARD_BG,
                        highlightthickness=1, highlightbackground=BORDER_COLOR)
        card.pack(fill="x")

        # Header strip
        hdr = tk.Frame(card, bg=THEME_COLOR, pady=16)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Edit Your Profile", font=FONT_HEADING,
                 bg=THEME_COLOR, fg="white").pack()
        tk.Label(hdr, text="All changes are saved instantly to your profile",
                 font=FONT_SMALL, bg=THEME_COLOR, fg="#bfdbfe").pack(pady=(4, 0))

        frm = tk.Frame(card, bg=CARD_BG, padx=32, pady=18)
        frm.pack(fill="x")

        mh    = p.get("medical_history", {})
        vars_ = {}

        def ef(parent, label, key, val, row):
            tk.Label(parent, text=label, font=("Helvetica", 9, "bold"),
                     bg=CARD_BG, fg=TEXT_DARK, anchor="w"
                     ).grid(row=row, column=0, sticky="w", padx=(0, 14), pady=(8, 2))
            v = tk.StringVar(value=str(val) if val else "")
            vars_[key] = v
            tk.Entry(parent, textvariable=v, font=FONT_NORMAL, width=36,
                     bg=INPUT_BG, fg=TEXT_DARK, insertbackground=TEXT_DARK,
                     relief="solid", bd=1
                     ).grid(row=row, column=1, sticky="w", pady=(8, 2), ipady=6)

        def dd(parent, label, key, val, options, row):
            tk.Label(parent, text=label, font=("Helvetica", 9, "bold"),
                     bg=CARD_BG, fg=TEXT_DARK, anchor="w"
                     ).grid(row=row, column=0, sticky="w", padx=(0, 14), pady=(8, 2))
            v = tk.StringVar(value=val or options[0])
            vars_[key] = v
            ttk.Combobox(parent, textvariable=v, values=options,
                         font=FONT_NORMAL, width=34, state="readonly"
                         ).grid(row=row, column=1, sticky="w", pady=(8, 2))

        def sec(title):
            tk.Frame(frm, bg=BORDER_COLOR, height=1).pack(fill="x", pady=(14, 0))
            tk.Label(frm, text=title, font=("Helvetica", 10, "bold"),
                     bg=CARD_BG, fg=THEME_COLOR, anchor="w").pack(anchor="w", pady=(6, 2))
            f = tk.Frame(frm, bg=CARD_BG)
            f.pack(fill="x")
            return f

        s1 = sec("Personal Information")
        ef(s1, "Full Name",         "name",             p.get("name"),            0)
        ef(s1, "Age",               "age",              p.get("age"),             1)
        dd(s1, "Gender",            "gender",           p.get("gender"),  GENDERS, 2)
        dd(s1, "Blood Group",       "blood_group",      p.get("blood_group"), BLOOD_GROUPS, 3)
        ef(s1, "Emergency Contact", "emergency_contact",p.get("emergency_contact"), 4)
        ef(s1, "Address",           "address",          p.get("address"),          5)
        ef(s1, "Aadhar No.",        "aadhar",           p.get("aadhar"),           6)

        s2 = sec("Medical History")
        ef(s2, "Known Allergies",    "allergies",    mh.get("allergies"),    0)
        ef(s2, "Past Diseases",      "past_diseases",mh.get("past_diseases"),1)
        ef(s2, "Previous Surgeries", "surgeries",    mh.get("surgeries"),    2)

        msg_var = tk.StringVar()
        msg_lbl = tk.Label(frm, textvariable=msg_var, font=FONT_SMALL,
                           bg=CARD_BG, fg=DANGER_COLOR)
        msg_lbl.pack(anchor="w", pady=(10, 0))

        def save():
            data = {k: v.get().strip() for k, v in vars_.items()}
            if not data.get("name"):
                msg_var.set("Name cannot be empty.")
                msg_lbl.config(fg=DANGER_COLOR)
                return
            age_s = data.get("age", "")
            if age_s and (not age_s.isdigit() or not (1 <= int(age_s) <= 120)):
                msg_var.set("Age must be between 1 and 120.")
                msg_lbl.config(fg=DANGER_COLOR)
                return

            update = {
                "name":              data["name"],
                "gender":            data["gender"],
                "blood_group":       data["blood_group"],
                "emergency_contact": data["emergency_contact"],
                "address":           data["address"],
                "aadhar":            data["aadhar"],
                "medical_history": {
                    "allergies":     data["allergies"],
                    "past_diseases": data["past_diseases"],
                    "surgeries":     data["surgeries"],
                },
            }
            if age_s:
                update["age"] = int(age_s)

            db.update_patient(pid, update)
            db.get_db()["users"].update_one(
                {"patient_id": pid}, {"$set": {"name": data["name"]}})
            self.user["name"] = data["name"]

            msg_var.set("Profile saved successfully!")
            msg_lbl.config(fg=SUCCESS_COLOR)

        btn_row = tk.Frame(frm, bg=CARD_BG)
        btn_row.pack(pady=(14, 24))

        tk.Button(btn_row, text="<  Back to Profile", font=FONT_NORMAL,
                  bg=BORDER_COLOR, fg=TEXT_DARK, relief="flat", cursor="hand2",
                  padx=14, pady=9, command=self.show_profile
                  ).pack(side="left", padx=(0, 12))

        tk.Button(btn_row, text="Save Changes", font=FONT_BUTTON,
                  bg=SUCCESS_COLOR, fg="white", relief="flat", cursor="hand2",
                  padx=22, pady=9, command=save).pack(side="left")

    # ─────────────────────────────────────────────
    # MY APPOINTMENTS — no "Mark Complete"
    # ─────────────────────────────────────────────

    def show_appointments(self):
        self._clear_content()
        self._page_header("My Appointments", "Your upcoming and past appointments")

        pid  = self.user.get("patient_id", "")
        apts = db.get_appointments_by_patient(pid) if pid else []

        if not apts:
            frm = tk.Frame(self.content, bg=CONTENT_BG)
            frm.pack(expand=True)
            tk.Label(frm, text="No appointments found.",
                     font=FONT_SUBHEADING, bg=CONTENT_BG, fg=TEXT_LIGHT).pack(pady=(50, 0))
            tk.Button(frm, text="Book Appointment", font=FONT_BUTTON,
                      bg=SUCCESS_COLOR, fg="white", relief="flat", cursor="hand2",
                      pady=8, padx=16, command=self.show_book_appointment).pack(pady=(16, 0))
            return

        # Status pills
        sc = {"Booked": THEME_COLOR, "Completed": SUCCESS_COLOR, "Cancelled": DANGER_COLOR}
        status_counts = {}
        for a in apts:
            s = a.get("status", "Booked")
            status_counts[s] = status_counts.get(s, 0) + 1

        summary = tk.Frame(self.content, bg=CONTENT_BG)
        summary.pack(fill="x", padx=24, pady=(14, 0))
        for i, (s, cnt) in enumerate(status_counts.items()):
            summary.columnconfigure(i, weight=1)
            self._stat_card(summary, s, cnt, sc.get(s, TEXT_LIGHT), "", 0, i)

        tf = tk.Frame(self.content, bg=CONTENT_BG)
        tf.pack(fill="both", expand=True, padx=24, pady=12)

        cols = ("appointment_id", "date", "time_slot", "doctor", "specialization", "status")
        tree = ttk.Treeview(tf, columns=cols, show="headings", selectmode="browse")
        col_cfg = [
            ("appointment_id", "Appt. ID",    120),
            ("date",           "Date",         100),
            ("time_slot",      "Time",          90),
            ("doctor",         "Doctor",       160),
            ("specialization", "Department",   140),
            ("status",         "Status",       100),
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
        for a in sorted(apts, key=lambda x: x.get("date", ""), reverse=True):
            apt_id = a.get("appointment_id", "")
            if not apt_id or apt_id in seen_apt:
                continue
            seen_apt.add(apt_id)
            doc    = db.get_doctor_by_id(a.get("doctor_id", ""))
            status = a.get("status", "")
            try:
                tree.insert("", "end", iid=apt_id, tags=(status,), values=(
                    apt_id, a.get("date", ""), a.get("time_slot", ""),
                    f"Dr. {doc.get('name', '—')}" if doc else "—",
                    a.get("specialization", ""), status,
                ))
            except tk.TclError:
                continue

        ab = tk.Frame(self.content, bg=CONTENT_BG)
        ab.pack(fill="x", padx=24, pady=(0, 14))

        tk.Button(ab, text="+ Book New Appointment", font=FONT_NORMAL,
                  bg=SUCCESS_COLOR, fg="white", relief="flat", cursor="hand2",
                  pady=7, padx=14, command=self.show_book_appointment
                  ).pack(side="left", padx=(0, 8))

        def cancel_apt():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("No Selection", "Select an appointment to cancel.")
                return
            apt_id = sel[0]
            apt = next((a for a in apts if a["appointment_id"] == apt_id), None)
            if not apt:
                return

            ok, reason = db.appointment_can_be_cancelled(apt_id, grace_hours=2)
            if not ok:
                messagebox.showwarning("Cannot Cancel", reason)
                return

            if messagebox.askyesno(
                "Cancel Appointment",
                f"Cancel your appointment on {apt.get('date', '')} "
                f"at {apt.get('time_slot', '')}?\n\n"
                f"This cannot be undone."):
                db.update_appointment_status(apt_id, "Cancelled")
                messagebox.showinfo("Cancelled", "Appointment cancelled.")
                self.show_appointments()

        tk.Button(ab, text="Cancel Appointment", font=FONT_NORMAL,
                  bg=DANGER_COLOR, fg="white", relief="flat", cursor="hand2",
                  pady=7, padx=14, command=cancel_apt).pack(side="left")

    # ─────────────────────────────────────────────
    # BOOK APPOINTMENT
    # ─────────────────────────────────────────────

    def show_book_appointment(self):
        self._clear_content()
        from gui.appointment_scheduling import AppointmentScheduling
        AppointmentScheduling(
            self.content, self.user,
            prefill_patient_id=self.user.get("patient_id", ""),
        )
