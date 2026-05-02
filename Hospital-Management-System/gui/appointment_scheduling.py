import os
import tkinter as tk
from tkinter import ttk, messagebox
import db
import datetime
from config import (
    THEME_COLOR, CONTENT_BG, CARD_BG, INPUT_BG,
    SUCCESS_COLOR, DANGER_COLOR, TEXT_DARK, TEXT_LIGHT,
    BORDER_COLOR, FONT_HEADING, FONT_NORMAL, FONT_BUTTON,
    FONT_SMALL, SPECIALIZATIONS, TIME_SLOTS,
)

from gui.date_picker import DatePicker


def _entry(parent, var, width=28, show=None):
    kwargs = dict(textvariable=var, font=FONT_NORMAL, width=width,
                  bg=INPUT_BG, fg=TEXT_DARK, insertbackground=TEXT_DARK,
                  relief="solid", bd=1)
    if show:
        kwargs["show"] = show
    return tk.Entry(parent, **kwargs)


class AppointmentScheduling:
    def __init__(self, parent_frame, user, prefill_patient_id=None):
        self.parent = parent_frame
        self.user   = user
        self.role   = user.get("role", "")
        self.prefill_patient_id = prefill_patient_id
        self._build_ui()

    def _build_ui(self):
        for w in self.parent.winfo_children():
            w.destroy()

        # ── Toolbar ──
        toolbar = tk.Frame(self.parent, bg=CONTENT_BG)
        toolbar.pack(fill="x", padx=24, pady=(18, 0))
        tk.Label(toolbar, text="Appointment Scheduling", font=FONT_HEADING,
                 bg=CONTENT_BG, fg=TEXT_DARK).pack(side="left")

        btn_f = tk.Frame(toolbar, bg=CONTENT_BG)
        btn_f.pack(side="right")
        tk.Button(btn_f, text="+ Book Appointment", font=FONT_BUTTON,
                  bg=SUCCESS_COLOR, fg="white", relief="flat", cursor="hand2",
                  pady=7, padx=14, command=self._open_book_form
                  ).pack(side="left", padx=(0, 6))
        tk.Button(btn_f, text="Export CSV", font=FONT_NORMAL,
                  bg="#64748b", fg="white", relief="flat", cursor="hand2",
                  pady=7, padx=12, command=self._export_csv).pack(side="left")

        # ── Filter bar ──
        fcard = tk.Frame(self.parent, bg=CARD_BG,
                         highlightthickness=1, highlightbackground=BORDER_COLOR)
        fcard.pack(fill="x", padx=24, pady=(12, 0))
        inner = tk.Frame(fcard, bg=CARD_BG, pady=8, padx=12)
        inner.pack(fill="x")

        tk.Label(inner, text="Date:", font=FONT_NORMAL,
                 bg=CARD_BG, fg=TEXT_DARK).pack(side="left", padx=(0, 6))
        self.filter_date_var = tk.StringVar()
        self._filter_date_picker = DatePicker(
            inner,
            initial=None,
            on_change=lambda v: self.filter_date_var.set(v),
            width=16,
        )
        self._filter_date_picker.pack(side="left", padx=(0, 14))

        tk.Label(inner, text="Status:", font=FONT_NORMAL,
                 bg=CARD_BG, fg=TEXT_DARK).pack(side="left", padx=(0, 4))
        self.filter_status_var = tk.StringVar(value="All")
        ttk.Combobox(inner, textvariable=self.filter_status_var,
                     values=["All", "Booked", "Completed", "Cancelled"],
                     font=FONT_NORMAL, width=12, state="readonly").pack(side="left", padx=(0, 12))

        tk.Button(inner, text="Apply", font=FONT_NORMAL, bg=THEME_COLOR, fg="white",
                  relief="flat", cursor="hand2", padx=12, pady=4,
                  command=self._apply_filter).pack(side="left", padx=(0, 4))
        tk.Button(inner, text="Clear", font=FONT_NORMAL, bg="#64748b", fg="white",
                  relief="flat", cursor="hand2", padx=12, pady=4,
                  command=self._load_all).pack(side="left")

        tk.Frame(self.parent, bg=BORDER_COLOR, height=1).pack(fill="x", padx=24, pady=(10, 0))

        # ── Table ──
        tf = tk.Frame(self.parent, bg=CONTENT_BG)
        tf.pack(fill="both", expand=True, padx=24, pady=10)

        cols = ("appointment_id", "patient_id", "patient_name", "doctor_name",
                "specialization", "date", "time_slot", "status")
        self.tree = ttk.Treeview(tf, columns=cols, show="headings", selectmode="browse")

        col_cfg = [
            ("appointment_id", "Appt. ID",     110),
            ("patient_id",     "Patient ID",    95),
            ("patient_name",   "Patient",      150),
            ("doctor_name",    "Doctor",       150),
            ("specialization", "Dept.",        120),
            ("date",           "Date",          95),
            ("time_slot",      "Time",          90),
            ("status",         "Status",       100),
        ]
        for col_id, heading, width in col_cfg:
            self.tree.heading(col_id, text=heading, anchor="w")
            self.tree.column(col_id, width=width, anchor="w")

        self.tree.tag_configure("Booked",    background="#dbeafe")
        self.tree.tag_configure("Completed", background="#dcfce7")
        self.tree.tag_configure("Cancelled", background="#fee2e2")

        vsb = ttk.Scrollbar(tf, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tf, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        tf.rowconfigure(0, weight=1)
        tf.columnconfigure(0, weight=1)

        # ── Action bar ──
        ab = tk.Frame(self.parent, bg=CONTENT_BG)
        ab.pack(fill="x", padx=24, pady=(0, 14))

        if self.role != "Patient":
            tk.Button(ab, text="Mark Completed", font=FONT_NORMAL,
                      bg=SUCCESS_COLOR, fg="white", relief="flat", cursor="hand2",
                      pady=7, padx=12,
                      command=lambda: self._update_status("Completed")
                      ).pack(side="left", padx=(0, 6))

        tk.Button(ab, text="Cancel Appointment", font=FONT_NORMAL,
                  bg=DANGER_COLOR, fg="white", relief="flat", cursor="hand2",
                  pady=7, padx=12,
                  command=lambda: self._update_status("Cancelled")
                  ).pack(side="left", padx=(0, 6))

        if self.role == "Admin":
            tk.Button(ab, text="Delete", font=FONT_NORMAL,
                      bg="#64748b", fg="white", relief="flat", cursor="hand2",
                      pady=7, padx=12, command=self._delete_appointment
                      ).pack(side="left")

        self._load_all()

    # ──────────────── DATA ────────────────

    def _load_all(self):
        self.filter_date_var.set("")
        self.filter_status_var.set("All")
        self._populate_table(self._get_role_appointments())

    def _get_role_appointments(self):
        if self.role == "Doctor":
            did = self.user.get("doctor_id", "")
            return db.get_appointments_by_doctor(did) if did else []
        elif self.role == "Patient":
            pid = self.user.get("patient_id", "")
            return db.get_appointments_by_patient(pid) if pid else []
        return db.get_all_appointments()

    def _apply_filter(self):
        apts     = self._get_role_appointments()
        date_f   = self.filter_date_var.get().strip()
        status_f = self.filter_status_var.get()

        if date_f:
            apts = [a for a in apts if a.get("date", "") == date_f]
        if status_f and status_f != "All":
            apts = [a for a in apts if a.get("status") == status_f]
        self._populate_table(apts)

    def _populate_table(self, apts):
        self.tree.delete(*self.tree.get_children())
        seen = set()
        for a in sorted(apts,
                        key=lambda x: (x.get("date", ""), x.get("time_slot", "")),
                        reverse=True):
            apt_id = a.get("appointment_id", "")
            if not apt_id or apt_id in seen:
                continue   # skip duplicates (defensive — prevents TclError)
            seen.add(apt_id)

            pat    = db.get_patient_by_id(a.get("patient_id", ""))
            doc    = db.get_doctor_by_id(a.get("doctor_id", ""))
            status = a.get("status", "")
            try:
                self.tree.insert("", "end", iid=apt_id, tags=(status,), values=(
                    apt_id, a.get("patient_id", ""),
                    pat.get("name", "—") if pat else "—",
                    f"Dr. {doc.get('name', '—')}" if doc else "—",
                    a.get("specialization", ""), a.get("date", ""),
                    a.get("time_slot", ""), status,
                ))
            except tk.TclError:
                # Item already exists — safe to ignore
                continue

    def _selected_apt_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Please select an appointment.")
            return None
        return sel[0]

    def _update_status(self, status):
        apt_id = self._selected_apt_id()
        if not apt_id:
            return

        if status == "Completed":
            ok, reason = db.appointment_can_be_completed(apt_id)
            if not ok:
                messagebox.showwarning("Cannot Complete", reason)
                return
        elif status == "Cancelled":
            ok, reason = db.appointment_can_be_cancelled(apt_id, grace_hours=2)
            if not ok:
                messagebox.showwarning("Cannot Cancel", reason)
                return

        db.update_appointment_status(apt_id, status)
        messagebox.showinfo("Updated", f"Appointment marked as {status}.")
        self._load_all()

    def _delete_appointment(self):
        apt_id = self._selected_apt_id()
        if not apt_id:
            return
        if messagebox.askyesno("Delete", "Permanently delete this appointment?"):
            db.delete_appointment(apt_id)
            messagebox.showinfo("Deleted", "Appointment deleted.")
            self._load_all()

    # ──────────────── BOOKING FORM ────────────────

    def _open_book_form(self):
        win = tk.Toplevel(self.parent)
        win.title("Book New Appointment")
        win.geometry("700x860")
        win.configure(bg=CARD_BG)
        win.resizable(False, True)
        win.grab_set()

        canvas = tk.Canvas(win, bg=CARD_BG, highlightthickness=0)
        vsb = tk.Scrollbar(win, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        frm = tk.Frame(canvas, bg=CARD_BG, padx=28, pady=0)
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

        def cleanup():
            canvas.unbind_all("<MouseWheel>")
            canvas.unbind_all("<Button-4>")
            canvas.unbind_all("<Button-5>")
            win.destroy()

        win.protocol("WM_DELETE_WINDOW", cleanup)

        # ── Header ──
        hdr = tk.Frame(frm, bg=THEME_COLOR, pady=14)
        hdr.pack(fill="x", pady=(0, 16))
        tk.Label(hdr, text="Book New Appointment", font=FONT_HEADING,
                 bg=THEME_COLOR, fg="white").pack()

        patient_id_var = tk.StringVar()
        spec_var       = tk.StringVar(value=SPECIALIZATIONS[0])
        doctor_var     = tk.StringVar()
        date_var       = tk.StringVar(value=datetime.datetime.now().strftime("%Y-%m-%d"))
        doctor_map     = {}

        def lbl(text):
            tk.Label(frm, text=text, font=("Helvetica", 9, "bold"),
                     bg=CARD_BG, fg=TEXT_DARK, anchor="w").pack(fill="x", pady=(10, 2))

        # ── Patient search ──
        pat_sec = tk.LabelFrame(frm, text="  Find Patient  ",
                                font=("Helvetica", 9, "bold"),
                                bg=CARD_BG, fg=THEME_COLOR, padx=12, pady=8,
                                relief="groove", bd=1)
        pat_sec.pack(fill="x", pady=(0, 10))

        if self.role == "Patient":
            patient_id_var.set(self.user.get("patient_id", ""))
            tk.Label(pat_sec,
                     text=f"{self.user.get('name', '')}  (ID: {self.user.get('patient_id', '')})",
                     font=FONT_NORMAL, bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w")
        else:
            search_by_var = tk.StringVar(value="id")
            radio_row = tk.Frame(pat_sec, bg=CARD_BG)
            radio_row.pack(anchor="w", pady=(0, 6))
            tk.Label(radio_row, text="Search by:", font=FONT_NORMAL,
                     bg=CARD_BG, fg=TEXT_DARK).pack(side="left", padx=(0, 8))
            for text, val in [("Patient ID", "id"), ("Name", "name"), ("Phone", "phone")]:
                tk.Radiobutton(radio_row, text=text, variable=search_by_var, value=val,
                               font=FONT_NORMAL, bg=CARD_BG, fg=TEXT_DARK,
                               selectcolor=INPUT_BG, activebackground=CARD_BG
                               ).pack(side="left", padx=(0, 12))

            search_row = tk.Frame(pat_sec, bg=CARD_BG)
            search_row.pack(fill="x")
            search_entry_var = tk.StringVar()
            search_entry = _entry(search_row, search_entry_var, width=28)
            search_entry.pack(side="left", ipady=6, padx=(0, 8))

            pat_result_lbl = tk.Label(search_row, text="—", font=FONT_NORMAL,
                                      bg=CARD_BG, fg=TEXT_LIGHT, wraplength=200)
            pat_result_lbl.pack(side="left")

            pat_choice_var = tk.StringVar()
            pat_choice_cb  = ttk.Combobox(pat_sec, textvariable=pat_choice_var,
                                          font=FONT_NORMAL, width=48, state="readonly")
            pat_choice_map = {}

            def do_search(e=None):
                query = search_entry_var.get().strip()
                mode  = search_by_var.get()
                if not query:
                    pat_result_lbl.config(text="Enter a value", fg=TEXT_LIGHT)
                    pat_choice_cb.pack_forget()
                    return
                results = ([db.get_patient_by_id(query)] if mode == "id"
                           else db.search_patients(query))
                results = [r for r in results if r]
                if not results:
                    patient_id_var.set("")
                    pat_result_lbl.config(text="No patient found", fg=DANGER_COLOR)
                    pat_choice_cb.pack_forget()
                    return
                if len(results) == 1:
                    patient_id_var.set(results[0]["patient_id"])
                    pat_result_lbl.config(
                        text=f"{results[0]['name']}  |  {results[0].get('contact','')}",
                        fg=SUCCESS_COLOR)
                    pat_choice_cb.pack_forget()
                else:
                    pat_choice_map.clear()
                    opts = []
                    for p in results:
                        label = f"{p['name']}  |  {p.get('contact','')}  |  {p['patient_id']}"
                        pat_choice_map[label] = p
                        opts.append(label)
                    pat_choice_cb["values"] = opts
                    pat_choice_var.set(opts[0])
                    patient_id_var.set(results[0]["patient_id"])
                    pat_result_lbl.config(text=f"{len(results)} found", fg=THEME_COLOR)
                    pat_choice_cb.pack(fill="x", pady=(6, 0))

            def on_choice(e=None):
                key = pat_choice_var.get()
                if key in pat_choice_map:
                    patient_id_var.set(pat_choice_map[key]["patient_id"])

            pat_choice_cb.bind("<<ComboboxSelected>>", on_choice)

            tk.Button(search_row, text="Lookup", font=FONT_NORMAL,
                      bg=THEME_COLOR, fg="white", relief="flat", cursor="hand2",
                      padx=12, pady=5, command=do_search).pack(side="left")
            search_entry.bind("<Return>", do_search)

            if self.prefill_patient_id:
                search_by_var.set("id")
                search_entry_var.set(self.prefill_patient_id)
                do_search()

        # ── Specialization ──
        lbl("Specialization *")
        spec_cb = ttk.Combobox(frm, textvariable=spec_var, values=SPECIALIZATIONS,
                               font=FONT_NORMAL, width=42, state="readonly")
        spec_cb.pack(anchor="w")

        # ── Doctor ──
        lbl("Doctor *")
        doctor_cb = ttk.Combobox(frm, textvariable=doctor_var, font=FONT_NORMAL,
                                 width=42, state="readonly")
        doctor_cb.pack(anchor="w")

        doc_info_lbl = tk.Label(frm, text="", font=FONT_SMALL,
                                bg=CARD_BG, fg=TEXT_LIGHT)
        doc_info_lbl.pack(anchor="w")

        def load_doctors(*_):
            spec    = spec_var.get()
            doctors = [d for d in db.get_all_doctors() if d.get("specialization") == spec]
            doctor_map.clear()
            names = []
            for d in doctors:
                label = f"Dr. {d['name']}  (Fee: ₹{d.get('consultation_fee', 0)})"
                doctor_map[label] = d
                names.append(label)
            doctor_cb["values"] = names
            doctor_var.set(names[0] if names else "")
            on_doc_select()
            load_slots()

        def on_doc_select(e=None):
            key = doctor_var.get()
            if key in doctor_map:
                d    = doctor_map[key]
                days = ", ".join(d.get("available_days", []))
                doc_info_lbl.config(
                    text=f"Available: {days}  |  Consultation Fee: ₹{d.get('consultation_fee',0)}")

        spec_cb.bind("<<ComboboxSelected>>", load_doctors)
        doctor_cb.bind("<<ComboboxSelected>>",
                       lambda e: (on_doc_select(e), load_slots()))

        # ── Date picker (compact — opens popup calendar) ──
        lbl("Appointment Date *")
        date_row = tk.Frame(frm, bg=CARD_BG)
        date_row.pack(fill="x", pady=(0, 8))

        def _on_date_change(val):
            date_var.set(val)
            load_slots()

        date_picker = DatePicker(
            date_row,
            initial=date_var.get(),
            min_date=datetime.date.today(),
            on_change=_on_date_change,
            width=20,
        )
        date_picker.pack(side="left")

        tk.Label(date_row, text="  Click the date to pick another day",
                 font=FONT_SMALL, bg=CARD_BG, fg=TEXT_LIGHT).pack(side="left", padx=(8, 0))

        # ── Time slots ──
        lbl("Available Time Slots *  (click to select)")

        slot_outer = tk.Frame(frm, bg=CARD_BG)
        slot_outer.pack(fill="x", pady=(0, 4))

        slot_lb = tk.Listbox(slot_outer, font=FONT_NORMAL, height=6,
                             selectmode="single", activestyle="none",
                             selectbackground=THEME_COLOR, selectforeground="white",
                             bg=INPUT_BG, fg=TEXT_DARK, relief="solid", bd=1)
        slot_lb.pack(side="left", fill="x", expand=True)
        slot_vsb = tk.Scrollbar(slot_outer, orient="vertical", command=slot_lb.yview)
        slot_vsb.pack(side="right", fill="y")
        slot_lb.configure(yscrollcommand=slot_vsb.set)

        avail_lbl = tk.Label(frm, text="", font=FONT_SMALL, bg=CARD_BG, fg=TEXT_LIGHT)
        avail_lbl.pack(anchor="w")

        def _past_slots_for_today():
            now    = datetime.datetime.now()
            passed = set()
            for ts in TIME_SLOTS:
                try:
                    slot_time = datetime.datetime.strptime(
                        f"{now.strftime('%Y-%m-%d')} {ts}", "%Y-%m-%d %I:%M %p")
                    if slot_time <= now:
                        passed.add(ts)
                except ValueError:
                    pass
            return passed

        def load_slots(*_):
            slot_lb.delete(0, "end")
            doc_key = doctor_var.get()
            if not doc_key or doc_key not in doctor_map:
                return
            doc  = doctor_map[doc_key]
            date = date_var.get().strip()
            if not date:
                return
            try:
                parsed = datetime.datetime.strptime(date, "%Y-%m-%d").date()
            except ValueError:
                avail_lbl.config(text="Invalid date — use YYYY-MM-DD", fg=DANGER_COLOR)
                return

            today = datetime.date.today()
            if parsed < today:
                avail_lbl.config(text="Cannot book past dates.", fg=DANGER_COLOR)
                return

            # ── Check doctor's availability for this weekday ──
            weekday_name = parsed.strftime("%A")   # 'Monday', 'Tuesday', ...
            available_days = doc.get("available_days", []) or []
            if available_days and weekday_name not in available_days:
                days_str = ", ".join(available_days)
                avail_lbl.config(
                    text=(f"Dr. {doc.get('name', '')} is not available on "
                          f"{weekday_name}.  Available days: {days_str}"),
                    fg=DANGER_COLOR)
                return

            booked     = set(db.get_booked_slots(doc["doctor_id"], date))
            past_slots = _past_slots_for_today() if parsed == today else set()
            available  = [s for s in TIME_SLOTS
                          if s not in booked and s not in past_slots]

            for s in available:
                slot_lb.insert("end", f"  {s}   (Available)")
            avail_lbl.config(
                text=(f"{len(available)} slot(s) available on {weekday_name}  "
                      f"|  {len(booked)} booked"
                      + (f"  |  {len(past_slots)} past" if past_slots else "")),
                fg=SUCCESS_COLOR if available else DANGER_COLOR)

        tk.Button(frm, text="Reload Slots", font=FONT_NORMAL,
                  bg="#64748b", fg="white", relief="flat", cursor="hand2",
                  pady=5, padx=12, command=load_slots).pack(anchor="w", pady=(2, 6))

        # ── Submit ──
        def submit():
            pid = patient_id_var.get().strip()
            if not pid:
                messagebox.showwarning("Missing", "Please find and select a patient.", parent=win)
                return
            patient = db.get_patient_by_id(pid)
            if not patient:
                messagebox.showerror("Not Found", f"No patient with ID: {pid}", parent=win)
                return

            doc_key = doctor_var.get()
            if not doc_key or doc_key not in doctor_map:
                messagebox.showwarning("Missing", "Please select a doctor.", parent=win)
                return
            doc = doctor_map[doc_key]

            date = date_var.get().strip()
            try:
                parsed_date = datetime.datetime.strptime(date, "%Y-%m-%d").date()
            except ValueError:
                messagebox.showwarning("Invalid Date", "Date must be YYYY-MM-DD.", parent=win)
                return

            if parsed_date < datetime.date.today():
                messagebox.showwarning("Past Date",
                    "Cannot book appointments on past dates.\n"
                    "Please select today or a future date.", parent=win)
                return

            # ── Hard guard: doctor must be available on this weekday ──
            weekday_name = parsed_date.strftime("%A")
            available_days = doc.get("available_days", []) or []
            if available_days and weekday_name not in available_days:
                days_str = ", ".join(available_days)
                messagebox.showwarning(
                    "Doctor Not Available",
                    f"Dr. {doc.get('name', '')} is not available on {weekday_name}.\n\n"
                    f"Available days: {days_str}\n\n"
                    f"Please pick a different date.",
                    parent=win)
                return

            sel = slot_lb.curselection()
            if not sel:
                messagebox.showwarning("Missing", "Please select a time slot.", parent=win)
                return
            parts     = slot_lb.get(sel[0]).strip().split()
            time_slot = parts[0] + " " + parts[1]

            if parsed_date == datetime.date.today():
                try:
                    now     = datetime.datetime.now()
                    slot_dt = datetime.datetime.strptime(
                        f"{date} {time_slot}", "%Y-%m-%d %I:%M %p")
                    if slot_dt <= now:
                        messagebox.showwarning("Past Time",
                            "This time slot has already passed.\n"
                            "Please select a future slot.", parent=win)
                        return
                except ValueError:
                    pass

            if not db.check_slot_available(doc["doctor_id"], date, time_slot):
                messagebox.showwarning("Slot Taken",
                    "Someone just booked this slot. Reloading available slots.",
                    parent=win)
                load_slots()
                return

            # ── Block duplicate same-day appointment with same doctor ──
            if db.patient_has_appointment_on(pid, doc["doctor_id"], date):
                messagebox.showwarning("Duplicate Appointment",
                    f"{patient.get('name', 'This patient')} already has a "
                    f"non-cancelled appointment with Dr. {doc.get('name', '')} "
                    f"on {date}.\n\n"
                    f"Cancel the existing appointment first, or pick another date.",
                    parent=win)
                return

            apt_data = {
                "patient_id":     pid,
                "doctor_id":      doc["doctor_id"],
                "specialization": spec_var.get(),
                "date":           date,
                "time_slot":      time_slot,
                "booked_by":      self.user.get("name", ""),
            }
            apt_id = db.book_appointment(apt_data)

            fee = float(doc.get("consultation_fee", 0))
            db.create_bill({
                "patient_id":       pid,
                "patient_name":     patient.get("name", ""),
                "consultation_fee": fee,
                "bed_charges":      0, "misc_charges": 0,
                "discount_type":    "%", "discount_value": 0,
                "discount_amount":  0, "total_amount":   fee,
                "admission_id":     "", "ward": "", "days_stayed": 0,
                "appointment_id":   apt_id,
                "billed_by":        "Auto (Appointment)",
            })

            messagebox.showinfo("Booked!",
                f"Appointment confirmed!\n\n"
                f"ID:     {apt_id}\n"
                f"Patient: {patient.get('name')}\n"
                f"Doctor:  Dr. {doc.get('name')}\n"
                f"Date:    {date}  |  {time_slot}\n"
                f"Fee:     ₹{fee:.0f}",
                parent=win)
            cleanup()
            self._load_all()

        tk.Button(frm, text="Confirm & Book Appointment",
                  font=FONT_BUTTON, bg=SUCCESS_COLOR, fg="white",
                  relief="flat", cursor="hand2", pady=11, padx=28,
                  command=submit).pack(pady=(14, 24))

        load_doctors()

    # ──────────────── EXPORT ────────────────

    def _export_csv(self):
        from utils import export_appointments_to_csv, ensure_export_dir
        ensure_export_dir()
        apts = self._get_role_appointments()
        if not apts:
            messagebox.showinfo("No Data", "No appointments to export.")
            return
        filepath = export_appointments_to_csv(apts)
        messagebox.showinfo("Exported", f"Saved to:\n{os.path.abspath(filepath)}")
