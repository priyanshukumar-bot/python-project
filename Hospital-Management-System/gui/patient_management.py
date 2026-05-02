import tkinter as tk
from tkinter import ttk, messagebox
import db
from config import (
    THEME_COLOR, CONTENT_BG, CARD_BG, SUCCESS_COLOR, DANGER_COLOR,
    TEXT_DARK, TEXT_LIGHT, FONT_HEADING, FONT_NORMAL,
    FONT_BUTTON, FONT_SMALL, SIDEBAR_COLOR, BLOOD_GROUPS,
    GENDERS,
)


class PatientManagement:
    def __init__(self, parent_frame, user):
        self.parent = parent_frame
        self.user = user
        self.role = user.get("role", "")
        self._build_ui()

    # ─────────────────────────────────────────────
    # MAIN UI
    # ─────────────────────────────────────────────

    def _build_ui(self):
        for w in self.parent.winfo_children():
            w.destroy()

        # ── Toolbar ──
        toolbar = tk.Frame(self.parent, bg=CONTENT_BG)
        toolbar.pack(fill="x", padx=30, pady=(20, 0))

        tk.Label(
            toolbar,
            text="Patient Management",
            font=FONT_HEADING,
            bg=CONTENT_BG,
            fg=TEXT_DARK,
        ).pack(side="left")

        btn_frame = tk.Frame(toolbar, bg=CONTENT_BG)
        btn_frame.pack(side="right")

        if self.role in ("Admin", "Receptionist"):
            tk.Button(
                btn_frame,
                text="+ Register New Patient",
                font=FONT_BUTTON,
                bg=SUCCESS_COLOR,
                fg="white",
                relief="flat",
                cursor="hand2",
                pady=7,
                padx=14,
                command=self._open_add_patient,
            ).pack(side="left", padx=(0, 6))

        export_btn = tk.Button(
            btn_frame,
            text="Export CSV",
            font=FONT_NORMAL,
            bg="#d5d5d5",
            fg="#333333",
            relief="flat",
            cursor="hand2",
            pady=7,
            padx=12,
            command=self._export_csv,
        )
        export_btn.pack(side="left")

        # ── Search bar ──
        search_frame = tk.Frame(self.parent, bg=CONTENT_BG)
        search_frame.pack(fill="x", padx=30, pady=(14, 0))

        tk.Label(
            search_frame,
            text="Search by:",
            font=FONT_NORMAL,
            bg=CONTENT_BG,
            fg=TEXT_DARK,
        ).pack(side="left", padx=(0, 8))

        # Radio buttons: which field to search in
        self.search_field_var = tk.StringVar(value="name")
        for label, val in [("Name", "name"),
                           ("Patient ID", "patient_id"),
                           ("Phone", "contact")]:
            tk.Radiobutton(
                search_frame, text=label, variable=self.search_field_var,
                value=val, font=FONT_NORMAL,
                bg=CONTENT_BG, fg=TEXT_DARK,
                activebackground=CONTENT_BG, selectcolor=CARD_BG,
            ).pack(side="left", padx=(0, 8))

        self.search_var = tk.StringVar()
        search_entry = tk.Entry(
            search_frame,
            textvariable=self.search_var,
            font=FONT_NORMAL,
            width=28,
            relief="solid",
            bd=1,
        )
        search_entry.pack(side="left", ipady=5, padx=(6, 0))
        search_entry.bind("<Return>", lambda e: self._do_search())

        tk.Button(
            search_frame,
            text="Search",
            font=FONT_NORMAL,
            bg="#d5d5d5",
            fg="#333333",
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=5,
            command=self._do_search,
        ).pack(side="left", padx=6)

        tk.Button(
            search_frame,
            text="Show All",
            font=FONT_NORMAL,
            bg="#d5d5d5",
            fg="#333333",
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=5,
            command=self._load_all,
        ).pack(side="left")

        # ── Divider ──
        tk.Frame(self.parent, bg="#dde3ea", height=1).pack(
            fill="x", padx=30, pady=(12, 0)
        )

        # ── Table ──
        table_frame = tk.Frame(self.parent, bg=CONTENT_BG)
        table_frame.pack(fill="both", expand=True, padx=30, pady=12)

        cols = ("patient_id", "name", "age", "gender", "blood_group", "contact", "status")
        self.tree = ttk.Treeview(
            table_frame,
            columns=cols,
            show="headings",
            selectmode="browse",
        )

        col_cfg = [
            ("patient_id",  "Patient ID",   100),
            ("name",        "Name",         180),
            ("age",         "Age",           50),
            ("gender",      "Gender",        80),
            ("blood_group", "Blood Group",   90),
            ("contact",     "Contact",      120),
            ("status",      "Status",        90),
        ]
        for col_id, heading, width in col_cfg:
            self.tree.heading(col_id, text=heading, anchor="w")
            self.tree.column(col_id, width=width, anchor="w")


        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        self.tree.bind("<Double-1>", lambda e: self._view_patient())

        # ── Row action buttons ──
        action_bar = tk.Frame(self.parent, bg=CONTENT_BG)
        action_bar.pack(fill="x", padx=30, pady=(0, 16))

        tk.Button(
            action_bar,
            text="View Details",
            font=FONT_NORMAL,
            bg="#d5d5d5",
            fg="#333333",
            relief="flat",
            cursor="hand2",
            pady=7,
            padx=14,
            command=self._view_patient,
        ).pack(side="left", padx=(0, 6))

        tk.Button(
            action_bar,
            text="Edit",
            font=FONT_NORMAL,
            bg="#d5d5d5",
            fg="#333333",
            relief="flat",
            cursor="hand2",
            pady=7,
            padx=14,
            command=self._edit_patient,
        ).pack(side="left", padx=(0, 6))

        if self.role == "Admin":
            tk.Button(
                action_bar,
                text="Delete",
                font=FONT_NORMAL,
                bg=DANGER_COLOR,
                fg="white",
                relief="flat",
                cursor="hand2",
                pady=7,
                padx=14,
                command=self._delete_patient,
            ).pack(side="left")

        self._load_all()

    # ─────────────────────────────────────────────
    # DATA LOADING
    # ─────────────────────────────────────────────

    def _load_all(self):
        self.search_var.set("")
        patients = db.get_all_patients()
        self._populate_table(patients)

    def _do_search(self):
        q = self.search_var.get().strip().lower()
        if not q:
            self._load_all()
            return
        field = self.search_field_var.get()   # "name" / "patient_id" / "contact"
        patients = db.get_all_patients()
        results = [p for p in patients
                   if q in str(p.get(field, "")).lower()]
        self._populate_table(results)

    def _populate_table(self, patients):
        self.tree.delete(*self.tree.get_children())
        seen = set()
        for p in patients:
            pid = p.get("patient_id", "")
            if not pid or pid in seen:
                continue
            seen.add(pid)
            try:
                self.tree.insert(
                    "",
                    "end",
                    iid=pid,
                    values=(
                        pid,
                        p.get("name", ""),
                        p.get("age", ""),
                        p.get("gender", ""),
                        p.get("blood_group", ""),
                        p.get("contact", ""),
                        p.get("status", "OPD"),
                    ),
                )
            except tk.TclError:
                continue

    def _selected_patient_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Please select a patient from the table.")
            return None
        return sel[0]

    # ─────────────────────────────────────────────
    # VIEW PATIENT DETAILS
    # ─────────────────────────────────────────────

    def _view_patient(self):
        pid = self._selected_patient_id()
        if not pid:
            return
        p = db.get_patient_by_id(pid)
        if not p:
            messagebox.showerror("Error", "Patient not found.")
            return

        win = tk.Toplevel(self.parent)
        win.title(f"Patient Details — {p.get('name', '')}")
        win.geometry("560x620")
        win.configure(bg="white")
        win.resizable(False, False)
        win.grab_set()

        canvas = tk.Canvas(win, bg="white", highlightthickness=0)
        vsb = tk.Scrollbar(win, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        frm = tk.Frame(canvas, bg="white", padx=30, pady=20)
        wid = canvas.create_window((0, 0), window=frm, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(wid, width=e.width))
        frm.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        def _scroll(event):
            try:
                if event.num == 4:
                    canvas.yview_scroll(-1, "units")
                elif event.num == 5:
                    canvas.yview_scroll(1, "units")
                else:
                    canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            except Exception:
                pass

        canvas.bind_all("<MouseWheel>", _scroll)
        canvas.bind_all("<Button-4>", _scroll)
        canvas.bind_all("<Button-5>", _scroll)
        win.protocol("WM_DELETE_WINDOW", lambda: (canvas.unbind_all("<MouseWheel>"), canvas.unbind_all("<Button-4>"), canvas.unbind_all("<Button-5>"), win.destroy()))

        tk.Label(
            frm,
            text=p.get("name", "Unknown"),
            font=("Helvetica", 16, "bold"),
            bg="white",
            fg=SIDEBAR_COLOR,
        ).pack()
        tk.Label(
            frm,
            text=f"Patient ID: {p.get('patient_id', '')}",
            font=FONT_NORMAL,
            bg="white",
            fg=TEXT_LIGHT,
        ).pack(pady=(2, 14))

        def section(title):
            sec = tk.LabelFrame(
                frm,
                text=f"  {title}  ",
                font=FONT_NORMAL,
                bg="white",
                fg=THEME_COLOR,
                padx=14,
                pady=10,
            )
            sec.pack(fill="x", pady=(0, 12))
            return sec

        def field(parent, label, value, row):
            tk.Label(
                parent,
                text=label + ":",
                font=("Helvetica", 10, "bold"),
                bg="white",
                fg=TEXT_DARK,
                anchor="w",
            ).grid(row=row, column=0, sticky="w", pady=3, padx=(0, 10))
            tk.Label(
                parent,
                text=str(value) if value else "—",
                font=FONT_NORMAL,
                bg="white",
                fg=TEXT_DARK,
                anchor="w",
            ).grid(row=row, column=1, sticky="w", pady=3)

        sec1 = section("Personal Information")
        field(sec1, "Age", p.get("age"), 0)
        field(sec1, "Gender", p.get("gender"), 1)
        field(sec1, "Blood Group", p.get("blood_group"), 2)
        field(sec1, "Contact", p.get("contact"), 3)
        field(sec1, "Emergency Contact", p.get("emergency_contact"), 4)
        field(sec1, "Address", p.get("address"), 5)
        field(sec1, "Aadhar No.", p.get("aadhar"), 6)

        sec2 = section("Medical History")
        mh = p.get("medical_history", {})
        field(sec2, "Allergies", mh.get("allergies"), 0)
        field(sec2, "Past Diseases", mh.get("past_diseases"), 1)
        field(sec2, "Previous Surgeries", mh.get("surgeries"), 2)

        sec3 = section("Status & Registration")
        field(sec3, "Patient Status", p.get("status", "OPD"), 0)
        field(sec3, "Registered By", p.get("registered_by"), 1)
        reg_at = p.get("registered_at")
        field(sec3, "Registered On", reg_at.strftime("%d %b %Y, %I:%M %p") if reg_at else "—", 2)

        tk.Button(
            frm,
            text="Close",
            font=FONT_BUTTON,
            bg="#d5d5d5",
            fg="#333333",
            relief="flat",
            cursor="hand2",
            pady=8,
            padx=24,
            command=lambda: (canvas.unbind_all("<MouseWheel>"), canvas.unbind_all("<Button-4>"), canvas.unbind_all("<Button-5>"), win.destroy()),
        ).pack(pady=(8, 0))

    # ─────────────────────────────────────────────
    # ADD PATIENT
    # ─────────────────────────────────────────────

    def _open_add_patient(self):
        win = tk.Toplevel(self.parent)
        win.title("Register New Patient")
        win.geometry("700x700")
        win.configure(bg="white")
        win.grab_set()

        canvas = tk.Canvas(win, bg="white", highlightthickness=0)
        vsb = tk.Scrollbar(win, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        frm = tk.Frame(canvas, bg="white", padx=30, pady=20)
        wid = canvas.create_window((0, 0), window=frm, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(wid, width=e.width))
        frm.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        def _scroll(event):
            try:
                if event.num == 4:
                    canvas.yview_scroll(-1, "units")
                elif event.num == 5:
                    canvas.yview_scroll(1, "units")
                else:
                    canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            except Exception:
                pass
        canvas.bind_all("<MouseWheel>", _scroll)
        canvas.bind_all("<Button-4>", _scroll)
        canvas.bind_all("<Button-5>", _scroll)

        win.protocol(
            "WM_DELETE_WINDOW",
            lambda: (canvas.unbind_all("<MouseWheel>"), canvas.unbind_all("<Button-4>"), canvas.unbind_all("<Button-5>"), win.destroy()),
        )

        tk.Label(frm, text="Register New Patient", font=FONT_HEADING, bg="white", fg=SIDEBAR_COLOR).pack(pady=(0, 20))

        vars_ = {}

        def lf(title):
            f = tk.LabelFrame(frm, text=f"  {title}  ", font=FONT_NORMAL, bg="white", fg=THEME_COLOR, padx=14, pady=12)
            f.pack(fill="x", pady=(0, 12))
            return f

        def ent(parent, label, key, row, col, width=22):
            tk.Label(parent, text=label, font=FONT_NORMAL, bg="white", fg=TEXT_DARK, anchor="w").grid(
                row=row, column=col * 2, sticky="w", padx=(0 if col == 0 else 16, 6), pady=(6, 2))
            v = tk.StringVar()
            vars_[key] = v
            tk.Entry(parent, textvariable=v, font=FONT_NORMAL, width=width, relief="solid", bd=1).grid(
                row=row, column=col * 2 + 1, sticky="w", pady=(6, 2), ipady=5)

        def ddl(parent, label, key, opts, row, col, width=20):
            tk.Label(parent, text=label, font=FONT_NORMAL, bg="white", fg=TEXT_DARK, anchor="w").grid(
                row=row, column=col * 2, sticky="w", padx=(0 if col == 0 else 16, 6), pady=(6, 2))
            v = tk.StringVar(value=opts[0])
            vars_[key] = v
            ttk.Combobox(parent, textvariable=v, values=opts, font=FONT_NORMAL, width=width, state="readonly").grid(
                row=row, column=col * 2 + 1, sticky="w", pady=(6, 2))

        sec1 = lf("Personal Information")
        ent(sec1, "Full Name *", "name", 0, 0)
        ent(sec1, "Age *", "age", 0, 1, width=8)
        ddl(sec1, "Gender *", "gender", GENDERS, 1, 0)
        ddl(sec1, "Blood Group *", "blood_group", BLOOD_GROUPS, 1, 1, width=10)
        ent(sec1, "Contact No. *", "contact", 2, 0)
        ent(sec1, "Emergency Contact", "emergency_contact", 2, 1)
        ent(sec1, "Address *", "address", 3, 0)
        ent(sec1, "Aadhar No.", "aadhar", 3, 1, width=16)

        sec2 = lf("Medical History (Optional)")
        ent(sec2, "Allergies", "allergies", 0, 0)
        ent(sec2, "Past Diseases", "past_diseases", 0, 1)
        ent(sec2, "Previous Surgeries", "surgeries", 1, 0)

        sec3 = lf("Set Login Password")
        tk.Label(sec3, text="Patient logs in with Contact No. + this password", font=FONT_SMALL, bg="white", fg=TEXT_LIGHT).grid(
            row=0, column=0, columnspan=4, sticky="w", pady=(0, 6))
        ent(sec3, "Password *", "password", 1, 0)
        ent(sec3, "Confirm Password *", "confirm_password", 1, 1)

        def submit():
            data = {k: v.get().strip() for k, v in vars_.items()}
            for req in ["name", "age", "gender", "blood_group", "contact", "address", "password", "confirm_password"]:
                if not data.get(req):
                    messagebox.showwarning("Missing Field", f"Please fill: {req.replace('_', ' ').title()}", parent=win)
                    return
            if not data["age"].isdigit() or not (1 <= int(data["age"]) <= 120):
                messagebox.showwarning("Invalid Age", "Enter a valid age (1–120).", parent=win)
                return
            ok, reason = db.validate_contact_number(data["contact"])
            if not ok:
                messagebox.showwarning("Invalid Contact", reason, parent=win)
                return
            data["contact"] = data["contact"].replace(" ", "").replace("-", "").replace("+", "")
            if len(data["password"]) < 6:
                messagebox.showwarning("Weak Password", "Password must be at least 6 characters.", parent=win)
                return
            if data["password"] != data["confirm_password"]:
                messagebox.showwarning("Password Mismatch", "Passwords do not match.", parent=win)
                return

            profile = {
                "name": data["name"],
                "age": int(data["age"]),
                "gender": data["gender"],
                "blood_group": data["blood_group"],
                "contact": data["contact"],
                "emergency_contact": data.get("emergency_contact", ""),
                "address": data["address"],
                "aadhar": data.get("aadhar", ""),
                "medical_history": {
                    "allergies": data.get("allergies", ""),
                    "past_diseases": data.get("past_diseases", ""),
                    "surgeries": data.get("surgeries", ""),
                },
            }

            success, message, patient_id = db.register_patient_by_receptionist(
                profile_data=profile,
                password=data["password"],
                registered_by=self.user.get("name", "Staff"),
            )

            if success:
                messagebox.showinfo("Registered", f"{message}", parent=win)
                canvas.unbind_all("<MouseWheel>")
                canvas.unbind_all("<Button-4>")
                canvas.unbind_all("<Button-5>")
                win.destroy()
                self._load_all()
            else:
                messagebox.showerror("Error", message, parent=win)

        tk.Button(
            frm,
            text="Register Patient",
            font=FONT_BUTTON,
            bg=SUCCESS_COLOR,
            fg="white",
            relief="flat",
            cursor="hand2",
            pady=9,
            padx=24,
            command=submit,
        ).pack(pady=(10, 0))

    # ─────────────────────────────────────────────
    # EDIT PATIENT
    # ─────────────────────────────────────────────

    def _edit_patient(self):
        pid = self._selected_patient_id()
        if not pid:
            return
        p = db.get_patient_by_id(pid)
        if not p:
            messagebox.showerror("Error", "Patient not found.")
            return

        win = tk.Toplevel(self.parent)
        win.title(f"Edit Patient — {p.get('name', '')}")
        win.geometry("680x580")
        win.configure(bg="white")
        win.grab_set()

        canvas = tk.Canvas(win, bg="white", highlightthickness=0)
        vsb = tk.Scrollbar(win, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        frm = tk.Frame(canvas, bg="white", padx=30, pady=20)
        wid = canvas.create_window((0, 0), window=frm, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(wid, width=e.width))
        frm.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        def _scroll(event):
            try:
                if event.num == 4:
                    canvas.yview_scroll(-1, "units")
                elif event.num == 5:
                    canvas.yview_scroll(1, "units")
                else:
                    canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            except Exception:
                pass
        canvas.bind_all("<MouseWheel>", _scroll)
        canvas.bind_all("<Button-4>", _scroll)
        canvas.bind_all("<Button-5>", _scroll)

        win.protocol(
            "WM_DELETE_WINDOW",
            lambda: (canvas.unbind_all("<MouseWheel>"), canvas.unbind_all("<Button-4>"), canvas.unbind_all("<Button-5>"), win.destroy()),
        )

        tk.Label(frm, text=f"Edit Patient: {p.get('name', '')}", font=FONT_HEADING, bg="white", fg=SIDEBAR_COLOR).pack(pady=(0, 20))

        vars_ = {}
        mh = p.get("medical_history", {})

        def lf(title):
            f = tk.LabelFrame(frm, text=f"  {title}  ", font=FONT_NORMAL, bg="white", fg=THEME_COLOR, padx=14, pady=12)
            f.pack(fill="x", pady=(0, 12))
            return f

        def ent(parent, label, key, default, row, col, width=22):
            tk.Label(parent, text=label, font=FONT_NORMAL, bg="white", fg=TEXT_DARK, anchor="w").grid(
                row=row, column=col * 2, sticky="w", padx=(0 if col == 0 else 16, 6), pady=(6, 2))
            v = tk.StringVar(value=str(default) if default else "")
            vars_[key] = v
            tk.Entry(parent, textvariable=v, font=FONT_NORMAL, width=width, relief="solid", bd=1).grid(
                row=row, column=col * 2 + 1, sticky="w", pady=(6, 2), ipady=5)

        def ddl(parent, label, key, opts, default, row, col, width=20):
            tk.Label(parent, text=label, font=FONT_NORMAL, bg="white", fg=TEXT_DARK, anchor="w").grid(
                row=row, column=col * 2, sticky="w", padx=(0 if col == 0 else 16, 6), pady=(6, 2))
            v = tk.StringVar(value=default if default in opts else opts[0])
            vars_[key] = v
            ttk.Combobox(parent, textvariable=v, values=opts, font=FONT_NORMAL, width=width, state="readonly").grid(
                row=row, column=col * 2 + 1, sticky="w", pady=(6, 2))

        sec1 = lf("Personal Information")
        ent(sec1, "Full Name *", "name", p.get("name"), 0, 0)
        ent(sec1, "Age *", "age", p.get("age"), 0, 1, width=8)
        ddl(sec1, "Gender *", "gender", GENDERS, p.get("gender"), 1, 0)
        ddl(sec1, "Blood Group *", "blood_group", BLOOD_GROUPS, p.get("blood_group"), 1, 1, width=10)
        ent(sec1, "Contact No. *", "contact", p.get("contact"), 2, 0)
        ent(sec1, "Emergency Contact", "emergency_contact", p.get("emergency_contact"), 2, 1)
        ent(sec1, "Address *", "address", p.get("address"), 3, 0)
        ent(sec1, "Aadhar No.", "aadhar", p.get("aadhar"), 3, 1, width=16)

        sec2 = lf("Medical History")
        ent(sec2, "Allergies", "allergies", mh.get("allergies"), 0, 0)
        ent(sec2, "Past Diseases", "past_diseases", mh.get("past_diseases"), 0, 1)
        ent(sec2, "Previous Surgeries", "surgeries", mh.get("surgeries"), 1, 0)

        def save():
            data = {k: v.get().strip() for k, v in vars_.items()}
            for req in ["name", "age", "gender", "blood_group", "contact", "address"]:
                if not data.get(req):
                    messagebox.showwarning("Missing Field", f"Please fill: {req.replace('_', ' ').title()}", parent=win)
                    return
            if not data["age"].isdigit() or not (1 <= int(data["age"]) <= 120):
                messagebox.showwarning("Invalid Age", "Enter valid age (1–120).", parent=win)
                return

            # Validate contact number
            ok, reason = db.validate_contact_number(data["contact"])
            if not ok:
                messagebox.showwarning("Invalid Contact", reason, parent=win)
                return
            new_contact = data["contact"].replace(" ", "").replace("-", "").replace("+", "")
            old_contact = (p.get("contact") or "").replace(" ", "").replace("-", "").replace("+", "")

            # If contact changed, make sure it's not already taken by another patient
            if new_contact != old_contact:
                other = db.get_patient_by_contact(new_contact)
                if other and other.get("patient_id") != pid:
                    messagebox.showwarning(
                        "Contact In Use",
                        f"Another patient ({other.get('name', '')}, "
                        f"ID {other.get('patient_id', '')}) already uses this "
                        f"contact number. Please use a different number.",
                        parent=win)
                    return
                # Also update the login account's contact
                db.get_db()["users"].update_one(
                    {"patient_id": pid, "role": "Patient"},
                    {"$set": {"contact": new_contact}})

            update = {
                "name": data["name"],
                "age": int(data["age"]),
                "gender": data["gender"],
                "blood_group": data["blood_group"],
                "contact": new_contact,
                "emergency_contact": data.get("emergency_contact", ""),
                "address": data["address"],
                "aadhar": data.get("aadhar", ""),
                "medical_history": {
                    "allergies": data.get("allergies", ""),
                    "past_diseases": data.get("past_diseases", ""),
                    "surgeries": data.get("surgeries", ""),
                },
            }
            db.update_patient(pid, update)
            # Keep login user's name in sync with patient record
            db.get_db()["users"].update_one(
                {"patient_id": pid, "role": "Patient"},
                {"$set": {"name": data["name"]}})
            messagebox.showinfo("Updated", "Patient details updated successfully.", parent=win)
            canvas.unbind_all("<MouseWheel>")
            canvas.unbind_all("<Button-4>")
            canvas.unbind_all("<Button-5>")
            win.destroy()
            self._load_all()

        tk.Button(
            frm,
            text="Save Changes",
            font=FONT_BUTTON,
            bg=SUCCESS_COLOR,
            fg="white",
            relief="flat",
            cursor="hand2",
            pady=9,
            padx=24,
            command=save,
        ).pack(pady=(10, 0))

    # ─────────────────────────────────────────────
    # DELETE PATIENT (Admin only)
    # ─────────────────────────────────────────────

    def _delete_patient(self):
        pid = self._selected_patient_id()
        if not pid:
            return
        p = db.get_patient_by_id(pid)
        if not p:
            messagebox.showerror("Error", "Patient not found.")
            return

        ok, reason = db.patient_can_be_deleted(pid)
        if not ok:
            messagebox.showwarning("Cannot Delete", reason)
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Permanently delete patient:\n\n"
            f"Name: {p.get('name', '')}\n"
            f"ID: {pid}\n\n"
            "This will also remove their login account.\nThis cannot be undone.",
        )
        if confirm:
            db.delete_patient(pid)
            messagebox.showinfo("Deleted", f"Patient {p.get('name', '')} deleted successfully.")
            self._load_all()

    # ─────────────────────────────────────────────
    # EXPORT CSV
    # ─────────────────────────────────────────────

    def _export_csv(self):
        import os
        from utils import export_patients_to_csv, ensure_export_dir
        ensure_export_dir()
        patients = db.get_all_patients()
        if not patients:
            messagebox.showinfo("No Data", "No patients found to export.")
            return
        filepath = export_patients_to_csv(patients)
        messagebox.showinfo("Exported", f"Patient list exported to:\n{os.path.abspath(filepath)}")
