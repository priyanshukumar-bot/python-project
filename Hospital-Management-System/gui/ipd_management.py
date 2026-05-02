import tkinter as tk
from tkinter import ttk, messagebox
import db
import datetime
from config import (
    THEME_COLOR, CONTENT_BG, CARD_BG, SUCCESS_COLOR,
    DANGER_COLOR, ACCENT_COLOR, TEXT_DARK, TEXT_LIGHT,
    BORDER_COLOR, FONT_HEADING, FONT_SUBHEADING, FONT_NORMAL,
    FONT_BUTTON, FONT_SMALL, WARDS, WARD_DAILY_RATES,
)


class IPDManagement:
    def __init__(self, parent_frame, user):
        self.parent = parent_frame
        self.user = user
        self._build_ui()

    def _build_ui(self):
        for w in self.parent.winfo_children():
            w.destroy()

        header = tk.Frame(self.parent, bg=CONTENT_BG)
        header.pack(fill="x", padx=24, pady=(18, 0))

        tk.Label(header, text="IPD & Bed Management", font=FONT_HEADING,
                 bg=CONTENT_BG, fg=TEXT_DARK).pack(side="left")

        tk.Button(header, text="+ Admit Patient", font=FONT_BUTTON,
                  bg=SUCCESS_COLOR, fg="white", relief="flat", cursor="hand2",
                  pady=7, padx=14, command=self._open_admit_form).pack(side="right")

        # Tabs
        tab_bar = tk.Frame(self.parent, bg=CONTENT_BG)
        tab_bar.pack(fill="x", padx=24, pady=(12, 0))

        self._tab_content = tk.Frame(self.parent, bg=CONTENT_BG)
        self._tab_content.pack(fill="both", expand=True)

        self._tab_active_btn = None
        self._tabs = {}

        def make_tab(label, cmd):
            btn = tk.Button(tab_bar, text=label, font=FONT_NORMAL,
                            bg=CARD_BG, fg=TEXT_LIGHT, relief="flat", cursor="hand2",
                            pady=8, padx=18,
                            highlightthickness=1, highlightbackground=BORDER_COLOR,
                            command=lambda: self._switch_tab(btn, cmd))
            btn.pack(side="left", padx=(0, 4))
            self._tabs[label] = btn
            return btn

        tab1 = make_tab("Active Admissions", self._show_admissions)
        tab3 = make_tab("Admission History", self._show_all_admissions)

        self._switch_tab(tab1, self._show_admissions)

    def _switch_tab(self, btn, cmd):
        for w in self._tab_content.winfo_children():
            w.destroy()
        if self._tab_active_btn:
            self._tab_active_btn.config(bg=CARD_BG, fg=TEXT_LIGHT)
        btn.config(bg=THEME_COLOR, fg="white")
        self._tab_active_btn = btn
        cmd()

    # ──────────────── ACTIVE ADMISSIONS ────────────────

    def _show_admissions(self):
        frm = self._tab_content
        for w in frm.winfo_children():
            w.destroy()

        admissions  = db.get_active_admissions()
        all_beds    = db.get_all_beds()
        total_beds  = len(all_beds)
        occupied    = sum(1 for b in all_beds if b["status"] == "Occupied")
        avail       = total_beds - occupied

        # Stats
        stats = tk.Frame(frm, bg=CONTENT_BG)
        stats.pack(fill="x", padx=24, pady=(14, 0))
        for i in range(3):
            stats.columnconfigure(i, weight=1)

        def mini_card(parent, title, value, color, col):
            card = tk.Frame(parent, bg=CARD_BG, padx=16, pady=12,
                            highlightthickness=1, highlightbackground=BORDER_COLOR)
            card.grid(row=0, column=col, padx=6, pady=6, sticky="nsew")
            accent = tk.Frame(card, bg=color, width=4)
            accent.pack(side="left", fill="y", padx=(0, 10))
            info = tk.Frame(card, bg=CARD_BG)
            info.pack(side="left")
            tk.Label(info, text=str(value), font=("Helvetica", 22, "bold"),
                     bg=CARD_BG, fg=color).pack(anchor="w")
            tk.Label(info, text=title, font=FONT_SMALL, bg=CARD_BG, fg=TEXT_LIGHT).pack(anchor="w")

        mini_card(stats, "Active Admissions", len(admissions), ACCENT_COLOR,  0)
        mini_card(stats, "Occupied Beds",     occupied,        DANGER_COLOR,  1)
        mini_card(stats, "Available Beds",    avail,           SUCCESS_COLOR, 2)

        if not admissions:
            empty = tk.Frame(frm, bg=CONTENT_BG)
            empty.pack(expand=True)
            tk.Label(empty, text="No active admissions.",
                     font=FONT_SUBHEADING, bg=CONTENT_BG, fg=TEXT_LIGHT).pack(pady=(40, 0))
            return

        # ── Big action banner with Discharge button ──
        banner = tk.Frame(frm, bg=CARD_BG,
                          highlightthickness=1, highlightbackground=BORDER_COLOR)
        banner.pack(fill="x", padx=24, pady=(14, 0))

        accent = tk.Frame(banner, bg=DANGER_COLOR, width=5)
        accent.pack(side="left", fill="y")

        info_col = tk.Frame(banner, bg=CARD_BG, padx=16, pady=12)
        info_col.pack(side="left", fill="both", expand=True)

        tk.Label(info_col, text="Active Admissions",
                 font=("Helvetica", 13, "bold"),
                 bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w")

        hint_var = tk.StringVar(
            value="Select a patient from the table below, then click 'Discharge Patient'.")
        tk.Label(info_col, textvariable=hint_var, font=FONT_SMALL,
                 bg=CARD_BG, fg=TEXT_LIGHT).pack(anchor="w", pady=(2, 0))

        btn_col = tk.Frame(banner, bg=CARD_BG, padx=16, pady=12)
        btn_col.pack(side="right")

        tk.Frame(frm, bg=BORDER_COLOR, height=1).pack(fill="x", padx=24, pady=(14, 0))

        table_frame = tk.Frame(frm, bg=CONTENT_BG)
        table_frame.pack(fill="both", expand=True, padx=24, pady=10)

        cols = ("admission_id", "patient_id", "patient_name", "ward",
                "bed_number", "admission_date", "days_stayed", "daily_rate")
        tree = ttk.Treeview(table_frame, columns=cols, show="headings", selectmode="browse")

        col_cfg = [
            ("admission_id",   "Admission ID",  120),
            ("patient_id",     "Patient ID",     95),
            ("patient_name",   "Patient",       160),
            ("ward",           "Ward",           90),
            ("bed_number",     "Bed No.",        80),
            ("admission_date", "Admitted On",   120),
            ("days_stayed",    "Days",           60),
            ("daily_rate",     "Daily Rate",     90),
        ]
        for col_id, heading, width in col_cfg:
            tree.heading(col_id, text=heading, anchor="w")
            tree.column(col_id, width=width, anchor="w")

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        seen_adm = set()
        for adm in admissions:
            adm_id = adm.get("admission_id", "")
            if not adm_id or adm_id in seen_adm:
                continue
            seen_adm.add(adm_id)
            pat      = db.get_patient_by_id(adm.get("patient_id", ""))
            pat_name = pat.get("name", "—") if pat else "—"
            adm_date = adm.get("admission_date")
            adm_str  = adm_date.strftime("%d %b %Y") if adm_date else "—"
            days     = (datetime.datetime.now() - adm_date).days if adm_date else 0
            ward     = adm.get("ward", "")
            rate     = WARD_DAILY_RATES.get(ward, 0)
            try:
                tree.insert("", "end", iid=adm_id, values=(
                    adm_id, adm.get("patient_id", ""),
                    pat_name, ward, adm.get("bed_number", ""),
                    adm_str, days, f"₹{rate}/day",
                ))
            except tk.TclError:
                continue

        def discharge():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning(
                    "No Selection",
                    "Please select a patient from the table first.",
                    parent=self.parent.winfo_toplevel())
                return
            adm_id = sel[0]
            adm    = next((a for a in admissions if a["admission_id"] == adm_id), None)
            if not adm:
                return
            pat      = db.get_patient_by_id(adm.get("patient_id", ""))
            pat_name = pat.get("name", "?") if pat else "?"
            adm_date = adm.get("admission_date")
            days     = (datetime.datetime.now() - adm_date).days + 1 if adm_date else 1
            ward     = adm.get("ward", "")
            rate     = WARD_DAILY_RATES.get(ward, 0)
            total    = days * rate

            if messagebox.askyesno(
                "Confirm Discharge",
                f"Discharge {pat_name} from Bed {adm.get('bed_number')} ({ward} Ward)?\n\n"
                f"Days admitted:        {days}\n"
                f"Bed charges:          ₹{total:,}\n\n"
                f"The bed will be freed and a final bill record will be updated.",
                parent=self.parent.winfo_toplevel(),
            ):
                db.discharge_patient_ipd(
                    adm["admission_id"], adm["patient_id"], adm["bed_number"])

                # Update the existing admission bill with final totals
                from utils import calculate_bed_charges
                total_bed = calculate_bed_charges(rate, days)
                bills = [b for b in db.get_all_bills()
                         if b.get("admission_id") == adm["admission_id"]]
                if bills:
                    bill = bills[0]
                    new_total = float(bill.get("consultation_fee", 0)) + total_bed + \
                                float(bill.get("misc_charges", 0)) - \
                                float(bill.get("discount_amount", 0))
                    db.get_db()["bills"].update_one(
                        {"_id": bill["_id"]},
                        {"$set": {
                            "bed_charges":  total_bed,
                            "days_stayed": days,
                            "total_amount": new_total,
                        }})

                messagebox.showinfo(
                    "Discharged",
                    f"{pat_name} has been discharged.\n\n"
                    f"Days stayed:   {days}\n"
                    f"Bed charges:   ₹{total:,}\n\n"
                    f"The bill has been updated. View it in the Billing section.",
                    parent=self.parent.winfo_toplevel())
                self._show_admissions()

        # Create the prominent Discharge button inside the banner
        discharge_btn = tk.Button(
            btn_col, text="  ↳  Discharge Patient  ",
            font=FONT_BUTTON, bg=DANGER_COLOR, fg="white",
            relief="flat", cursor="hand2", pady=10, padx=20,
            activebackground="#b91c1c", activeforeground="white",
            state="disabled", command=discharge,
        )
        discharge_btn.pack()

        def on_select(event=None):
            sel = tree.selection()
            if sel:
                adm_id = sel[0]
                adm    = next((a for a in admissions if a["admission_id"] == adm_id), None)
                if adm:
                    pat = db.get_patient_by_id(adm.get("patient_id", ""))
                    pat_name = pat.get("name", "?") if pat else "?"
                    hint_var.set(
                        f"Selected: {pat_name} — Bed {adm.get('bed_number')} "
                        f"({adm.get('ward', '')} Ward). Click the red button to discharge.")
                    discharge_btn.config(state="normal")
                    return
            hint_var.set(
                "Select a patient from the table below, then click 'Discharge Patient'.")
            discharge_btn.config(state="disabled")

        tree.bind("<<TreeviewSelect>>", on_select)
        tree.bind("<Double-1>", lambda e: discharge())


    # ──────────────── ADMISSION HISTORY ────────────────

    def _show_all_admissions(self):
        frm = self._tab_content
        for w in frm.winfo_children():
            w.destroy()

        admissions = db.get_all_admissions()

        if not admissions:
            empty = tk.Frame(frm, bg=CONTENT_BG)
            empty.pack(expand=True)
            tk.Label(empty, text="No admission records found.",
                     font=FONT_SUBHEADING, bg=CONTENT_BG, fg=TEXT_LIGHT).pack(pady=(50, 0))
            return

        table_frame = tk.Frame(frm, bg=CONTENT_BG)
        table_frame.pack(fill="both", expand=True, padx=24, pady=14)

        cols = ("admission_id", "patient_id", "patient_name", "ward",
                "bed_number", "admission_date", "discharge_date", "status")
        tree = ttk.Treeview(table_frame, columns=cols, show="headings", selectmode="browse")

        col_cfg = [
            ("admission_id",   "Admission ID",  120),
            ("patient_id",     "Patient ID",     95),
            ("patient_name",   "Patient",       150),
            ("ward",           "Ward",           80),
            ("bed_number",     "Bed",            70),
            ("admission_date", "Admitted",      120),
            ("discharge_date", "Discharged",    120),
            ("status",         "Status",        100),
        ]
        for col_id, heading, width in col_cfg:
            tree.heading(col_id, text=heading, anchor="w")
            tree.column(col_id, width=width, anchor="w")

        tree.tag_configure("Admitted",   background="#eff6ff")
        tree.tag_configure("Discharged", background="#f0fdf4")

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        for adm in sorted(admissions,
                          key=lambda a: a.get("admission_date", datetime.datetime.min),
                          reverse=True):
            pat      = db.get_patient_by_id(adm.get("patient_id", ""))
            pat_name = pat.get("name", "—") if pat else "—"
            adm_date = adm.get("admission_date")
            dis_date = adm.get("discharge_date")
            status   = adm.get("status", "")
            tree.insert("", "end", tags=(status,), values=(
                adm.get("admission_id", ""), adm.get("patient_id", ""),
                pat_name, adm.get("ward", ""), adm.get("bed_number", ""),
                adm_date.strftime("%d %b %Y") if adm_date else "—",
                dis_date.strftime("%d %b %Y") if dis_date else "Active",
                status,
            ))

    # ──────────────── ADMIT FORM ────────────────

    def _open_admit_form(self):
        win = tk.Toplevel(self.parent)
        win.title("Admit Patient to IPD")
        win.geometry("560x580")
        win.configure(bg=CARD_BG)
        win.resizable(False, False)
        win.grab_set()

        # Header strip
        hdr = tk.Frame(win, bg=SUCCESS_COLOR, pady=14)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Admit Patient to IPD", font=FONT_HEADING,
                 bg=SUCCESS_COLOR, fg="white").pack()

        frm = tk.Frame(win, bg=CARD_BG, padx=32, pady=20)
        frm.pack(fill="both", expand=True)

        patient_id_var = tk.StringVar()
        ward_var       = tk.StringVar(value=WARDS[0])
        bed_var        = tk.StringVar()
        notes_var      = tk.StringVar()
        bed_map        = {}

        def lbl(text):
            tk.Label(frm, text=text, font=("Helvetica", 9, "bold"),
                     bg=CARD_BG, fg=TEXT_DARK, anchor="w").pack(fill="x", pady=(10, 2))

        # ── Patient Search ──
        pat_section = tk.LabelFrame(frm, text="  Find Patient  ",
                                    font=("Helvetica", 9, "bold"), bg=CARD_BG,
                                    fg=THEME_COLOR, padx=12, pady=8, relief="groove", bd=1)
        pat_section.pack(fill="x", pady=(0, 10))

        search_by_var = tk.StringVar(value="id")
        radio_row = tk.Frame(pat_section, bg=CARD_BG)
        radio_row.pack(anchor="w", pady=(0, 6))
        tk.Label(radio_row, text="Search by:", font=FONT_NORMAL,
                 bg=CARD_BG, fg=TEXT_DARK).pack(side="left", padx=(0, 8))
        for text, val in [("Patient ID", "id"), ("Name", "name"), ("Phone", "phone")]:
            tk.Radiobutton(radio_row, text=text, variable=search_by_var, value=val,
                           font=FONT_NORMAL, bg=CARD_BG, selectcolor=CARD_BG,
                           activebackground=CARD_BG).pack(side="left", padx=(0, 10))

        search_row = tk.Frame(pat_section, bg=CARD_BG)
        search_row.pack(fill="x")
        search_entry_var = tk.StringVar()
        search_entry = tk.Entry(search_row, textvariable=search_entry_var,
                                font=FONT_NORMAL, width=24, relief="solid", bd=1)
        search_entry.pack(side="left", ipady=6, padx=(0, 8))

        pat_lbl = tk.Label(search_row, text="—", font=FONT_NORMAL,
                           bg=CARD_BG, fg=TEXT_LIGHT)
        pat_lbl.pack(side="left")

        pat_choice_var = tk.StringVar()
        pat_choice_cb  = ttk.Combobox(pat_section, textvariable=pat_choice_var,
                                      font=FONT_NORMAL, width=44, state="readonly")
        pat_choice_map = {}

        def do_search(e=None):
            query = search_entry_var.get().strip()
            mode  = search_by_var.get()
            if not query:
                return
            if mode == "id":
                p = db.get_patient_by_id(query)
                results = [p] if p else []
            else:
                results = db.search_patients(query)

            if not results:
                patient_id_var.set("")
                pat_lbl.config(text="Not found", fg=DANGER_COLOR)
                pat_choice_cb.pack_forget()
                return

            if len(results) == 1:
                p = results[0]
                _set_patient(p)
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
                pat_lbl.config(text=f"{len(results)} found", fg=THEME_COLOR)
                pat_choice_cb.pack(fill="x", pady=(6, 0))
                _set_patient(results[0])

        def _set_patient(p):
            patient_id_var.set(p["patient_id"])
            status = p.get("status", "")
            if status == "Admitted":
                pat_lbl.config(
                    text=f"{p.get('name', '')} — Already Admitted!", fg=DANGER_COLOR)
            else:
                pat_lbl.config(
                    text=f"{p.get('name', '')}  |  {p.get('contact', '')}  |  {status}",
                    fg=SUCCESS_COLOR)

        def on_choice(e=None):
            key = pat_choice_var.get()
            if key in pat_choice_map:
                _set_patient(pat_choice_map[key])

        pat_choice_cb.bind("<<ComboboxSelected>>", on_choice)
        tk.Button(search_row, text="Lookup", font=FONT_NORMAL,
                  bg=THEME_COLOR, fg="white", relief="flat", cursor="hand2",
                  padx=12, pady=5, command=do_search).pack(side="left")
        search_entry.bind("<Return>", do_search)

        # ── Ward ──
        lbl("Ward *")
        ward_cb = ttk.Combobox(frm, textvariable=ward_var, values=WARDS,
                               font=FONT_NORMAL, width=26, state="readonly")
        ward_cb.pack(anchor="w")

        rate_label = tk.Label(frm, text="", font=FONT_SMALL, bg=CARD_BG, fg=TEXT_LIGHT)
        rate_label.pack(anchor="w")

        # ── Bed ──
        lbl("Available Bed *")
        bed_cb = ttk.Combobox(frm, textvariable=bed_var, font=FONT_NORMAL,
                              width=26, state="readonly")
        bed_cb.pack(anchor="w")

        def load_beds(*_):
            ward  = ward_var.get()
            avail = db.get_available_beds(ward)
            rate  = WARD_DAILY_RATES.get(ward, 0)
            rate_label.config(text=f"Daily rate: ₹{rate}/day")
            bed_map.clear()
            opts = []
            for b in avail:
                label = f"{b['bed_number']}"
                bed_map[label] = b
                opts.append(label)
            bed_cb["values"] = opts
            if opts:
                bed_var.set(opts[0])
            else:
                bed_cb["values"] = ["No beds available"]
                bed_var.set("No beds available")

        ward_cb.bind("<<ComboboxSelected>>", load_beds)
        load_beds()

        # ── Notes ──
        lbl("Reason / Notes")
        tk.Entry(frm, textvariable=notes_var, font=FONT_NORMAL, width=42,
                 relief="solid", bd=1).pack(anchor="w", ipady=6)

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

            # Authoritative check — actually look for an active admission record
            if db.patient_is_admitted(pid):
                existing = db.get_admission_by_patient(pid)
                existing_id = existing.get("admission_id", "?") if existing else "?"
                messagebox.showerror("Already Admitted",
                    f"{patient.get('name')} already has an active admission "
                    f"({existing_id}).\n\nDischarge them first before re-admitting.",
                    parent=win)
                return

            bed_key = bed_var.get()
            if not bed_key or bed_key not in bed_map:
                messagebox.showwarning("Missing", "Please select a valid bed.", parent=win)
                return
            bed  = bed_map[bed_key]
            ward = ward_var.get()

            adm_data = {
                "patient_id":  pid,
                "ward":        ward,
                "bed_number":  bed["bed_number"],
                "notes":       notes_var.get().strip(),
                "admitted_by": self.user.get("name", ""),
            }
            adm_id = db.admit_patient(adm_data)

            daily_rate = WARD_DAILY_RATES.get(ward, 0)
            db.create_bill({
                "patient_id":       pid,
                "patient_name":     patient.get("name", ""),
                "consultation_fee": 0,
                "bed_charges":      float(daily_rate),
                "misc_charges":     0,
                "discount_type":    "%", "discount_value": 0,
                "discount_amount":  0, "total_amount":   float(daily_rate),
                "admission_id":     adm_id, "ward": ward, "days_stayed": 1,
                "billed_by":        "Auto (IPD Admission)",
            })

            messagebox.showinfo("Admitted",
                f"Patient admitted successfully!\n\n"
                f"Admission ID: {adm_id}\n"
                f"Patient: {patient.get('name')}\n"
                f"Ward: {ward}  |  Bed: {bed['bed_number']}\n"
                f"Daily rate: ₹{daily_rate:,}/day",
                parent=win)
            win.destroy()
            self._show_admissions()

        tk.Button(frm, text="Admit Patient", font=FONT_BUTTON,
                  bg=SUCCESS_COLOR, fg="white", relief="flat", cursor="hand2",
                  pady=10, padx=28, command=submit).pack(pady=(18, 0))
