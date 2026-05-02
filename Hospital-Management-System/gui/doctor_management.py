import tkinter as tk
from tkinter import ttk, messagebox
import db
from config import (
    THEME_COLOR, CONTENT_BG, CARD_BG, SUCCESS_COLOR, DANGER_COLOR,
    TEXT_DARK, TEXT_LIGHT, FONT_HEADING, FONT_NORMAL,
    FONT_BUTTON, FONT_SMALL, SIDEBAR_COLOR, SPECIALIZATIONS,
    GENDERS,
)

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


class DoctorManagement:
    def __init__(self, parent_frame, user):
        self.parent = parent_frame
        self.user = user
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
            text="Doctor Management",
            font=FONT_HEADING,
            bg=CONTENT_BG,
            fg=TEXT_DARK,
        ).pack(side="left")

        tk.Button(
            toolbar,
            text="+ Add New Doctor",
            font=FONT_BUTTON,
            bg=SUCCESS_COLOR,
            fg="white",
            relief="flat",
            cursor="hand2",
            pady=7,
            padx=14,
            command=self._open_add_doctor,
        ).pack(side="right")

        # ── Search ──
        search_frame = tk.Frame(self.parent, bg=CONTENT_BG)
        search_frame.pack(fill="x", padx=30, pady=(14, 0))

        tk.Label(search_frame, text="Search by:", font=FONT_NORMAL,
                 bg=CONTENT_BG, fg=TEXT_DARK).pack(side="left", padx=(0, 8))

        # Radio buttons: which field to search in
        self.search_field_var = tk.StringVar(value="name")
        for label, val in [("Name", "name"),
                           ("Doctor ID", "doctor_id"),
                           ("Username", "username")]:
            tk.Radiobutton(
                search_frame, text=label, variable=self.search_field_var,
                value=val, font=FONT_NORMAL,
                bg=CONTENT_BG, fg=TEXT_DARK,
                activebackground=CONTENT_BG, selectcolor=CARD_BG,
            ).pack(side="left", padx=(0, 8))

        self.search_var = tk.StringVar()
        se = tk.Entry(search_frame, textvariable=self.search_var,
                      font=FONT_NORMAL, width=28, relief="solid", bd=1)
        se.pack(side="left", ipady=5, padx=(6, 0))
        se.bind("<Return>", lambda e: self._do_search())

        tk.Button(search_frame, text="Search", font=FONT_NORMAL, bg="#d5d5d5", fg="#333333", relief="flat",
                  cursor="hand2", padx=12, pady=5, command=self._do_search).pack(side="left", padx=6)
        tk.Button(search_frame, text="Show All", font=FONT_NORMAL, bg="#d5d5d5", fg="#333333", relief="flat",
                  cursor="hand2", padx=12, pady=5, command=self._load_all).pack(side="left")

        # ── Divider ──
        tk.Frame(self.parent, bg="#dde3ea", height=1).pack(fill="x", padx=30, pady=(12, 0))

        # ── Table ──
        table_frame = tk.Frame(self.parent, bg=CONTENT_BG)
        table_frame.pack(fill="both", expand=True, padx=30, pady=12)

        cols = ("doctor_id", "name", "specialization", "username", "gender", "available_days")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings", selectmode="browse")

        col_cfg = [
            ("doctor_id",      "Doctor ID",      110),
            ("name",           "Name",            160),
            ("specialization", "Specialization",  140),
            ("username",       "Username",        110),
            ("gender",         "Gender",           80),
            ("available_days", "Available Days",  180),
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

        self.tree.bind("<Double-1>", lambda e: self._view_doctor())

        # ── Actions ──
        action_bar = tk.Frame(self.parent, bg=CONTENT_BG)
        action_bar.pack(fill="x", padx=30, pady=(0, 16))

        tk.Button(action_bar, text="View Details", font=FONT_NORMAL, bg="#d5d5d5", fg="#333333",
                  relief="flat", cursor="hand2", pady=7, padx=14, command=self._view_doctor).pack(side="left", padx=(0, 6))
        tk.Button(action_bar, text="Edit", font=FONT_NORMAL, bg="#d5d5d5", fg="#333333",
                  relief="flat", cursor="hand2", pady=7, padx=14, command=self._edit_doctor).pack(side="left", padx=(0, 6))
        tk.Button(action_bar, text="Delete", font=FONT_NORMAL, bg=DANGER_COLOR, fg="white",
                  relief="flat", cursor="hand2", pady=7, padx=14, command=self._delete_doctor).pack(side="left")

        self._load_all()

    # ─────────────────────────────────────────────
    # DATA LOADING
    # ─────────────────────────────────────────────

    def _load_all(self):
        self.search_var.set("")
        doctors = db.get_all_doctors()
        self._populate_table(doctors)

    def _do_search(self):
        q = self.search_var.get().strip().lower()
        if not q:
            self._load_all()
            return
        field = self.search_field_var.get()   # "name" / "doctor_id" / "username"
        doctors = db.get_all_doctors()
        filtered = [d for d in doctors
                    if q in str(d.get(field, "")).lower()]
        self._populate_table(filtered)

    def _populate_table(self, doctors):
        self.tree.delete(*self.tree.get_children())
        seen = set()
        for d in doctors:
            did = d.get("doctor_id", "")
            if not did or did in seen:
                continue
            seen.add(did)
            days = ", ".join(d.get("available_days", [])) or "—"
            try:
                self.tree.insert(
                    "", "end",
                    iid=did,
                    values=(
                        did,
                        d.get("name", ""),
                        d.get("specialization", ""),
                        d.get("username", ""),
                        d.get("gender", ""),
                        days,
                    ),
                )
            except tk.TclError:
                continue

    def _selected_doctor_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Please select a doctor from the table.")
            return None
        return sel[0]

    # ─────────────────────────────────────────────
    # VIEW DOCTOR
    # ─────────────────────────────────────────────

    def _view_doctor(self):
        did = self._selected_doctor_id()
        if not did:
            return
        d = db.get_doctor_by_id(did)
        if not d:
            messagebox.showerror("Error", "Doctor not found.")
            return

        win = tk.Toplevel(self.parent)
        win.title(f"Doctor Details — {d.get('name', '')}")
        win.geometry("480x480")
        win.configure(bg="white")
        win.resizable(False, False)
        win.grab_set()

        frm = tk.Frame(win, bg="white", padx=30, pady=24)
        frm.pack(fill="both", expand=True)

        tk.Label(frm, text=d.get("name", ""), font=("Helvetica", 16, "bold"), bg="white", fg=SIDEBAR_COLOR).pack()
        tk.Label(frm, text=d.get("specialization", ""), font=FONT_NORMAL, bg="white", fg=THEME_COLOR).pack(pady=(2, 14))

        info = tk.Frame(frm, bg="white")
        info.pack(fill="x")

        def row(label, value, r):
            tk.Label(info, text=label + ":", font=("Helvetica", 10, "bold"), bg="white", fg=TEXT_DARK, anchor="w").grid(
                row=r, column=0, sticky="w", pady=4, padx=(0, 16))
            tk.Label(info, text=str(value) if value else "—", font=FONT_NORMAL, bg="white", fg=TEXT_DARK, anchor="w").grid(
                row=r, column=1, sticky="w", pady=4)

        row("Doctor ID", d.get("doctor_id"), 0)
        row("Username", d.get("username"), 1)
        row("Gender", d.get("gender"), 2)
        row("Phone", d.get("phone"), 3)
        row("Email", d.get("email"), 4)
        row("Available Days", ", ".join(d.get("available_days", [])) or "—", 5)
        row("Consultation Fee", f"₹ {d.get('consultation_fee', 0)}", 6)
        created = d.get("created_at")
        row("Joined On", created.strftime("%d %b %Y") if created else "—", 7)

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
            command=win.destroy,
        ).pack(pady=(18, 0))

    # ─────────────────────────────────────────────
    # ADD DOCTOR
    # ─────────────────────────────────────────────

    def _open_add_doctor(self):
        win = tk.Toplevel(self.parent)
        win.title("Add New Doctor")
        win.geometry("680x680")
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

        tk.Label(frm, text="Add New Doctor", font=FONT_HEADING, bg="white", fg=SIDEBAR_COLOR).pack(pady=(0, 20))

        vars_ = {}
        day_vars = {day: tk.BooleanVar() for day in DAYS}

        def lf(title):
            f = tk.LabelFrame(frm, text=f"  {title}  ", font=FONT_NORMAL, bg="white", fg=THEME_COLOR, padx=14, pady=12)
            f.pack(fill="x", pady=(0, 12))
            return f

        def ent(parent, label, key, row, col, width=22, show=None):
            tk.Label(parent, text=label, font=FONT_NORMAL, bg="white", fg=TEXT_DARK, anchor="w").grid(
                row=row, column=col * 2, sticky="w", padx=(0 if col == 0 else 16, 6), pady=(6, 2))
            v = tk.StringVar()
            vars_[key] = v
            kwargs = dict(textvariable=v, font=FONT_NORMAL, width=width, relief="solid", bd=1)
            if show:
                kwargs["show"] = show
            tk.Entry(parent, **kwargs).grid(row=row, column=col * 2 + 1, sticky="w", pady=(6, 2), ipady=5)

        def ddl(parent, label, key, opts, row, col, width=20):
            tk.Label(parent, text=label, font=FONT_NORMAL, bg="white", fg=TEXT_DARK, anchor="w").grid(
                row=row, column=col * 2, sticky="w", padx=(0 if col == 0 else 16, 6), pady=(6, 2))
            v = tk.StringVar(value=opts[0])
            vars_[key] = v
            ttk.Combobox(parent, textvariable=v, values=opts, font=FONT_NORMAL, width=width, state="readonly").grid(
                row=row, column=col * 2 + 1, sticky="w", pady=(6, 2))

        sec1 = lf("Doctor Profile")
        ent(sec1, "Full Name *", "name", 0, 0)
        ddl(sec1, "Gender *", "gender", GENDERS, 0, 1, width=14)
        ddl(sec1, "Specialization *", "specialization", SPECIALIZATIONS, 1, 0, width=22)
        ent(sec1, "Phone", "phone", 1, 1)
        ent(sec1, "Email", "email", 2, 0)
        ent(sec1, "Consultation Fee (₹)", "consultation_fee", 2, 1, width=14)

        sec2 = lf("Available Days")
        for i, day in enumerate(DAYS):
            tk.Checkbutton(
                sec2,
                text=day,
                variable=day_vars[day],
                font=FONT_NORMAL,
                bg="white",
                fg=TEXT_DARK,
                activebackground="white",
                cursor="hand2",
            ).grid(row=i // 4, column=i % 4, sticky="w", padx=8, pady=4)

        sec3 = lf("Login Credentials")
        tk.Label(sec3, text="Doctor will login as staff using these credentials", font=FONT_SMALL, bg="white", fg=TEXT_LIGHT).grid(
            row=0, column=0, columnspan=4, sticky="w", pady=(0, 6))
        ent(sec3, "Username *", "username", 1, 0)
        ent(sec3, "Password *", "password", 1, 1, show="*")

        def submit():
            data = {k: v.get().strip() for k, v in vars_.items()}
            for req in ["name", "gender", "specialization", "username", "password"]:
                if not data.get(req):
                    messagebox.showwarning("Missing Field", f"Please fill: {req.replace('_', ' ').title()}", parent=win)
                    return
            if len(data["password"]) < 6:
                messagebox.showwarning("Weak Password", "Password must be at least 6 characters.", parent=win)
                return

            selected_days = [d for d in DAYS if day_vars[d].get()]

            fee = 0
            try:
                fee = float(data.get("consultation_fee", 0) or 0)
            except ValueError:
                pass

            doc_data = {
                "name": data["name"],
                "gender": data["gender"],
                "specialization": data["specialization"],
                "phone": data.get("phone", ""),
                "email": data.get("email", ""),
                "consultation_fee": fee,
                "available_days": selected_days,
                "username": data["username"],
                "password": data["password"],
            }

            doctor_id, success, msg = db.add_doctor(doc_data)
            if success:
                messagebox.showinfo(
                    "Doctor Added",
                    f"Doctor registered successfully!\nDoctor ID: {doctor_id}\nUsername: {data['username']}",
                    parent=win,
                )
                canvas.unbind_all("<MouseWheel>")
                canvas.unbind_all("<Button-4>")
                canvas.unbind_all("<Button-5>")
                win.destroy()
                self._load_all()
            else:
                messagebox.showerror("Error", msg, parent=win)

        tk.Button(
            frm,
            text="Add Doctor",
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
    # EDIT DOCTOR
    # ─────────────────────────────────────────────

    def _edit_doctor(self):
        did = self._selected_doctor_id()
        if not did:
            return
        d = db.get_doctor_by_id(did)
        if not d:
            messagebox.showerror("Error", "Doctor not found.")
            return

        win = tk.Toplevel(self.parent)
        win.title(f"Edit Doctor — {d.get('name', '')}")
        win.geometry("620x520")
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

        tk.Label(frm, text=f"Edit: {d.get('name', '')}", font=FONT_HEADING, bg="white", fg=SIDEBAR_COLOR).pack(pady=(0, 20))

        vars_ = {}
        day_vars = {day: tk.BooleanVar(value=(day in d.get("available_days", []))) for day in DAYS}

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

        sec1 = lf("Doctor Profile")
        ent(sec1, "Full Name *", "name", d.get("name"), 0, 0)
        ddl(sec1, "Gender", "gender", GENDERS, d.get("gender"), 0, 1, width=14)
        ddl(sec1, "Specialization *", "specialization", SPECIALIZATIONS, d.get("specialization"), 1, 0, width=22)
        ent(sec1, "Phone", "phone", d.get("phone"), 1, 1)
        ent(sec1, "Email", "email", d.get("email"), 2, 0)
        ent(sec1, "Consultation Fee (₹)", "consultation_fee", d.get("consultation_fee", 0), 2, 1, width=14)

        sec2 = lf("Available Days")
        for i, day in enumerate(DAYS):
            tk.Checkbutton(
                sec2,
                text=day,
                variable=day_vars[day],
                font=FONT_NORMAL,
                bg="white",
                fg=TEXT_DARK,
                activebackground="white",
                cursor="hand2",
            ).grid(row=i // 4, column=i % 4, sticky="w", padx=8, pady=4)

        def save():
            data = {k: v.get().strip() for k, v in vars_.items()}
            for req in ["name", "specialization"]:
                if not data.get(req):
                    messagebox.showwarning("Missing Field", f"Please fill: {req.replace('_', ' ').title()}", parent=win)
                    return
            fee = 0
            try:
                fee = float(data.get("consultation_fee", 0) or 0)
            except ValueError:
                pass

            selected_days = [day for day in DAYS if day_vars[day].get()]
            update = {
                "name": data["name"],
                "gender": data.get("gender", ""),
                "specialization": data["specialization"],
                "phone": data.get("phone", ""),
                "email": data.get("email", ""),
                "consultation_fee": fee,
                "available_days": selected_days,
            }
            db.update_doctor(did, update)
            messagebox.showinfo("Updated", "Doctor details updated.", parent=win)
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
    # DELETE DOCTOR
    # ─────────────────────────────────────────────

    def _delete_doctor(self):
        did = self._selected_doctor_id()
        if not did:
            return
        d = db.get_doctor_by_id(did)
        if not d:
            messagebox.showerror("Error", "Doctor not found.")
            return

        ok, reason = db.doctor_can_be_deleted(did)
        if not ok:
            messagebox.showwarning("Cannot Delete", reason)
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Delete doctor:\n\n"
            f"Name: {d.get('name', '')}\n"
            f"Specialization: {d.get('specialization', '')}\n\n"
            "Their login account will also be removed.\nThis cannot be undone.",
        )
        if confirm:
            db.delete_doctor(did)
            messagebox.showinfo("Deleted", f"Dr. {d.get('name', '')} removed successfully.")
            self._load_all()
