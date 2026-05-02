import tkinter as tk
from tkinter import ttk, messagebox
from config import (
    THEME_COLOR, CONTENT_BG, CARD_BG, BORDER_COLOR,
    INPUT_BG, FONT_HEADING, FONT_NORMAL, FONT_SMALL,
    BLOOD_GROUPS, GENDERS, TEXT_LIGHT, TEXT_DARK,
)
from gui.ui_helpers import pretty_button, make_scrollable


class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.configure(bg=CONTENT_BG)
        self._build_login_ui()

    # ─────────────────────────────────────────────
    # LOGIN SCREEN
    # ─────────────────────────────────────────────

    def _build_login_ui(self):
        self._clear_root()
        self.root.configure(bg=CONTENT_BG)

        # Full-window container
        outer = tk.Frame(self.root, bg=CONTENT_BG)
        outer.place(relx=0, rely=0, relwidth=1, relheight=1)

        # ── Left blue brand panel ──────────────────────────────
        left = tk.Frame(outer, bg=THEME_COLOR)
        left.place(relx=0, rely=0, relwidth=0.42, relheight=1)

        # Blue gradient strips at top and bottom for depth
        tk.Frame(left, bg="#1d4ed8", height=6).pack(fill="x", side="bottom")

        brand_inner = tk.Frame(left, bg=THEME_COLOR)
        brand_inner.place(relx=0.5, rely=0.5, anchor="center")

        # Logo circle
        logo_f = tk.Frame(brand_inner, bg="#1d4ed8", width=90, height=90)
        logo_f.pack()
        logo_f.pack_propagate(False)
        tk.Label(logo_f, text="✚", font=("Helvetica", 42, "bold"),
                 bg="#1d4ed8", fg="white").place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(brand_inner, text="MediCare", font=("Helvetica", 32, "bold"),
                 bg=THEME_COLOR, fg="white").pack(pady=(14, 0))
        tk.Label(brand_inner, text="Hospital Management System",
                 font=("Helvetica", 11, "bold"), bg=THEME_COLOR, fg="#bfdbfe").pack()
        tk.Frame(brand_inner, bg="#bfdbfe", height=1, width=200).pack(pady=(16, 10))
        features = [
            "Patient & Doctor Management",
            "Appointment Scheduling",
            "IPD & Bed Tracking",
            "Billing & Payments",
            "Analytics & Reports",
        ]
        for feat in features:
            row = tk.Frame(brand_inner, bg=THEME_COLOR)
            row.pack(anchor="w", pady=2)
            tk.Label(row, text="✓ ", font=FONT_NORMAL, bg=THEME_COLOR, fg="#93c5fd"
                     ).pack(side="left")
            tk.Label(row, text=feat, font=FONT_NORMAL, bg=THEME_COLOR, fg="#bfdbfe"
                     ).pack(side="left")

        # ── Right dark form panel ──────────────────────────────
        right = tk.Frame(outer, bg=CARD_BG)
        right.place(relx=0.42, rely=0, relwidth=0.58, relheight=1)

        form_wrap = tk.Frame(right, bg=CARD_BG)
        form_wrap.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(form_wrap, text="Welcome Back", font=("Helvetica", 22, "bold"),
                 bg=CARD_BG, fg=TEXT_DARK).pack(pady=(0, 4))
        tk.Label(form_wrap, text="Sign in to your account", font=FONT_NORMAL,
                 bg=CARD_BG, fg=TEXT_LIGHT).pack(pady=(0, 20))

        # Mode toggle
        toggle = tk.Frame(form_wrap, bg=CONTENT_BG, pady=4, padx=4)
        toggle.pack(pady=(0, 18))

        self.login_mode = tk.StringVar(value="patient")

        def set_mode(mode):
            self.login_mode.set(mode)
            if mode == "patient":
                patient_btn.config(bg=THEME_COLOR, fg="white")
                staff_btn.config(bg=CONTENT_BG, fg=TEXT_LIGHT)
                id_label.config(text="Contact Number")
                id_hint.config(text="10-digit registered mobile number")
            else:
                staff_btn.config(bg=THEME_COLOR, fg="white")
                patient_btn.config(bg=CONTENT_BG, fg=TEXT_LIGHT)
                id_label.config(text="Username")
                id_hint.config(text="Your staff login username")

        patient_btn = tk.Button(toggle, text="  Patient  ", font=FONT_NORMAL,
                                bg=THEME_COLOR, fg="white", relief="flat", cursor="hand2",
                                padx=14, pady=6, command=lambda: set_mode("patient"))
        patient_btn.pack(side="left", padx=2)

        staff_btn = tk.Button(toggle, text="  Staff  ", font=FONT_NORMAL,
                              bg=CONTENT_BG, fg=TEXT_LIGHT, relief="flat", cursor="hand2",
                              padx=14, pady=6, command=lambda: set_mode("staff"))
        staff_btn.pack(side="left", padx=2)

        # Inputs
        id_label = tk.Label(form_wrap, text="Contact Number", font=("Helvetica", 9, "bold"),
                            bg=CARD_BG, fg=TEXT_DARK, anchor="w")
        id_label.pack(fill="x")

        id_hint = tk.Label(form_wrap, text="10-digit registered mobile number",
                           font=FONT_SMALL, bg=CARD_BG, fg=TEXT_LIGHT, anchor="w")
        id_hint.pack(fill="x", pady=(0, 4))

        self.identifier_var = tk.StringVar()
        id_entry = tk.Entry(form_wrap, textvariable=self.identifier_var,
                            font=FONT_NORMAL, width=36,
                            bg=INPUT_BG, fg=TEXT_DARK, insertbackground=TEXT_DARK,
                            relief="solid", bd=1)
        id_entry.pack(pady=(0, 12), ipady=8)

        tk.Label(form_wrap, text="Password", font=("Helvetica", 9, "bold"),
                 bg=CARD_BG, fg=TEXT_DARK, anchor="w").pack(fill="x")

        self.password_var = tk.StringVar()
        pw_entry = tk.Entry(form_wrap, textvariable=self.password_var,
                            font=FONT_NORMAL, width=36, show="*",
                            bg=INPUT_BG, fg=TEXT_DARK, insertbackground=TEXT_DARK,
                            relief="solid", bd=1)
        pw_entry.pack(pady=(4, 20), ipady=8)
        pw_entry.bind("<Return>", lambda e: self._do_login())

        pretty_button(form_wrap, "Sign In", command=self._do_login,
                      kind="primary", width=30, pady=11).pack()

        # Register link
        reg_row = tk.Frame(form_wrap, bg=CARD_BG)
        reg_row.pack(pady=(16, 0))
        tk.Label(reg_row, text="New patient?", font=FONT_NORMAL,
                 bg=CARD_BG, fg=TEXT_LIGHT).pack(side="left", padx=(0, 6))
        tk.Button(reg_row, text="Register here →", font=("Helvetica", 10, "bold"),
                  bg=CARD_BG, fg=THEME_COLOR, relief="flat", cursor="hand2",
                  activebackground=CARD_BG, activeforeground="#1d4ed8",
                  command=self._open_self_registration).pack(side="left")

        tk.Label(form_wrap,
                 text="Staff defaults — admin/admin123  |  reception/reception123",
                 font=("Helvetica", 8), bg=CARD_BG, fg="#475569"
                 ).pack(pady=(22, 0))

    def _do_login(self):
        identifier = self.identifier_var.get().strip()
        password   = self.password_var.get().strip()
        mode       = self.login_mode.get()

        if not identifier or not password:
            messagebox.showwarning("Missing Fields", "Please enter your login ID and password.")
            return

        import db
        if mode == "patient":
            user = db.login_patient(identifier, password)
            if not user:
                messagebox.showerror("Login Failed",
                    "No patient account with this contact number and password.\n\n"
                    "Please check your number or register first.")
                return
        else:
            user = db.login_staff(identifier, password)
            if not user:
                messagebox.showerror("Login Failed", "Incorrect username or password.")
                return

        self._redirect_by_role(user)

    def _redirect_by_role(self, user):
        role = user.get("role", "")
        self._clear_root()
        if role == "Admin":
            from gui.admin_dashboard import AdminDashboard
            AdminDashboard(self.root, user)
        elif role == "Doctor":
            from gui.doctor_dashboard import DoctorDashboard
            DoctorDashboard(self.root, user)
        elif role == "Receptionist":
            from gui.receptionist_dashboard import ReceptionistDashboard
            ReceptionistDashboard(self.root, user)
        elif role == "Patient":
            from gui.patient_dashboard import PatientDashboard
            PatientDashboard(self.root, user)
        else:
            messagebox.showerror("Unknown Role", f"No dashboard for role: {role}")

    # ─────────────────────────────────────────────
    # SELF-REGISTRATION
    # ─────────────────────────────────────────────

    def _open_self_registration(self):
        self._clear_root()
        self._build_registration_form(
            title="Patient Self-Registration",
            subtitle="Create your portal account — login with Contact No. + Password",
            on_submit=self._submit_self_registration,
            on_back=self._build_login_ui,
        )

    def _submit_self_registration(self, data, profile):
        import db
        success, message, patient_id = db.register_patient_self(
            profile_data=profile, password=data["password"])
        if success:
            messagebox.showinfo("Registration Successful",
                f"{message}\n\nUse Patient Login to sign in with your contact number.")
            self._build_login_ui()
        else:
            messagebox.showerror("Registration Failed", message)

    def _build_registration_form(self, title, subtitle, on_submit, on_back):
        self.root.configure(bg=CONTENT_BG)
        self.reg_vars = {}
        self._reg_on_submit = on_submit

        scroll_frame = make_scrollable(self.root, bg=CONTENT_BG)

        outer = tk.Frame(scroll_frame, bg=CONTENT_BG)
        outer.pack(pady=20)

        card = tk.Frame(outer, bg=CARD_BG, padx=40, pady=0,
                        highlightthickness=1, highlightbackground=BORDER_COLOR)
        card.pack()

        # Header strip
        hdr = tk.Frame(card, bg=THEME_COLOR, padx=0, pady=16)
        hdr.pack(fill="x", pady=(0, 20))
        tk.Label(hdr, text=title, font=FONT_HEADING,
                 bg=THEME_COLOR, fg="white").pack()
        tk.Label(hdr, text=subtitle, font=FONT_NORMAL,
                 bg=THEME_COLOR, fg="#bfdbfe").pack(pady=(2, 0))

        def section(text):
            f = tk.LabelFrame(card, text=f"  {text}  ",
                              font=("Helvetica", 9, "bold"),
                              bg=CARD_BG, fg=THEME_COLOR, padx=14, pady=10,
                              relief="groove", bd=1)
            f.pack(fill="x", pady=(0, 12))
            return f

        sec1 = section("Personal Information")
        self._entry(sec1, "Full Name *",              "name",             0, 0)
        self._entry(sec1, "Age *",                    "age",              0, 1, width=10)
        self._dropdown(sec1, "Gender *",              "gender",   GENDERS,   1, 0)
        self._dropdown(sec1, "Blood Group *",         "blood_group", BLOOD_GROUPS, 1, 1, width=10)
        self._entry(sec1, "Contact No. *",            "contact",          2, 0)
        self._entry(sec1, "Emergency Contact (Opt.)", "emergency_contact",2, 1)
        self._entry(sec1, "Address *",                "address",          3, 0)
        self._entry(sec1, "Aadhar No. (Opt.)",        "aadhar",           3, 1, width=18)

        sec2 = section("Medical History (Optional)")
        self._entry(sec2, "Known Allergies",    "allergies",    0, 0)
        self._entry(sec2, "Past Diseases",      "past_diseases",0, 1)
        self._entry(sec2, "Previous Surgeries", "surgeries",    1, 0)

        sec3 = section("Set Login Password")
        tk.Label(sec3, text="Patient logs in using Contact Number + Password",
                 font=FONT_SMALL, bg=CARD_BG, fg=TEXT_LIGHT
                 ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 6))

        tk.Label(sec3, text="Set Password *", font=FONT_NORMAL,
                 bg=CARD_BG, fg=TEXT_DARK, anchor="w"
                 ).grid(row=1, column=0, sticky="w", padx=(0, 10), pady=(4, 2))
        self.reg_vars["password"] = tk.StringVar()
        tk.Entry(sec3, textvariable=self.reg_vars["password"], font=FONT_NORMAL,
                 width=20, show="*", bg=INPUT_BG, fg=TEXT_DARK,
                 insertbackground=TEXT_DARK, relief="solid", bd=1
                 ).grid(row=1, column=1, sticky="w", pady=(4, 2), ipady=5)

        tk.Label(sec3, text="Confirm Password *", font=FONT_NORMAL,
                 bg=CARD_BG, fg=TEXT_DARK, anchor="w"
                 ).grid(row=1, column=2, sticky="w", padx=(20, 10), pady=(4, 2))
        self.reg_vars["confirm_password"] = tk.StringVar()
        tk.Entry(sec3, textvariable=self.reg_vars["confirm_password"], font=FONT_NORMAL,
                 width=20, show="*", bg=INPUT_BG, fg=TEXT_DARK,
                 insertbackground=TEXT_DARK, relief="solid", bd=1
                 ).grid(row=1, column=3, sticky="w", pady=(4, 2), ipady=5)

        tk.Label(sec3, text="Min. 6 characters. Case-sensitive.",
                 font=FONT_SMALL, bg=CARD_BG, fg=TEXT_LIGHT
                 ).grid(row=2, column=0, columnspan=4, sticky="w", pady=(4, 0))

        btn_frame = tk.Frame(card, bg=CARD_BG)
        btn_frame.pack(pady=(14, 20))

        tk.Button(btn_frame, text="← Back to Login", font=FONT_NORMAL,
                  bg=CARD_BG, fg=THEME_COLOR, relief="flat", cursor="hand2",
                  activebackground=CARD_BG, activeforeground="#1d4ed8",
                  command=on_back).pack(side="left", padx=(0, 20))

        pretty_button(btn_frame, "Register Now", command=self._validate_and_submit,
                      kind="success", padx=22).pack(side="left")

    def _validate_and_submit(self):
        data = {k: v.get().strip() for k, v in self.reg_vars.items()}
        required = ["name", "age", "gender", "blood_group", "contact",
                    "address", "password", "confirm_password"]

        for field in required:
            if not data.get(field):
                messagebox.showwarning("Missing Field",
                    f"Please fill in: {field.replace('_', ' ').title()}")
                return

        if not data["age"].isdigit() or not (1 <= int(data["age"]) <= 120):
            messagebox.showwarning("Invalid Age", "Please enter a valid age (1-120).")
            return

        import db
        ok, reason = db.validate_contact_number(data["contact"])
        if not ok:
            messagebox.showwarning("Invalid Contact", reason)
            return
        # Normalise: strip formatting so DB stores clean digits only
        data["contact"] = data["contact"].replace(" ", "").replace("-", "").replace("+", "")

        if len(data["password"]) < 6:
            messagebox.showwarning("Weak Password", "Password must be at least 6 characters.")
            return

        if data["password"] != data["confirm_password"]:
            messagebox.showwarning("Password Mismatch", "Passwords do not match.")
            return

        profile = {
            "name":              data["name"],
            "age":               int(data["age"]),
            "gender":            data["gender"],
            "blood_group":       data["blood_group"],
            "contact":           data["contact"],
            "emergency_contact": data.get("emergency_contact", ""),
            "address":           data["address"],
            "aadhar":            data.get("aadhar", ""),
            "medical_history": {
                "allergies":     data.get("allergies", ""),
                "past_diseases": data.get("past_diseases", ""),
                "surgeries":     data.get("surgeries", ""),
            },
        }
        self._reg_on_submit(data, profile)

    def _entry(self, parent, label, key, row, col, width=22):
        tk.Label(parent, text=label, font=FONT_NORMAL, bg=CARD_BG,
                 fg=TEXT_DARK, anchor="w"
                 ).grid(row=row, column=col * 2, sticky="w",
                        padx=(0 if col == 0 else 16, 8), pady=(6, 2))
        var = tk.StringVar()
        self.reg_vars[key] = var
        tk.Entry(parent, textvariable=var, font=FONT_NORMAL, width=width,
                 bg=INPUT_BG, fg=TEXT_DARK, insertbackground=TEXT_DARK,
                 relief="solid", bd=1
                 ).grid(row=row, column=col * 2 + 1, sticky="w", pady=(6, 2), ipady=5)

    def _dropdown(self, parent, label, key, options, row, col, width=20):
        tk.Label(parent, text=label, font=FONT_NORMAL, bg=CARD_BG,
                 fg=TEXT_DARK, anchor="w"
                 ).grid(row=row, column=col * 2, sticky="w",
                        padx=(0 if col == 0 else 16, 8), pady=(6, 2))
        var = tk.StringVar(value=options[0])
        self.reg_vars[key] = var
        ttk.Combobox(parent, textvariable=var, values=options, font=FONT_NORMAL,
                     width=width, state="readonly"
                     ).grid(row=row, column=col * 2 + 1, sticky="w", pady=(6, 2))

    def _clear_root(self):
        for w in self.root.winfo_children():
            w.destroy()
