import tkinter as tk
from tkinter import ttk, messagebox
import db
import datetime
from config import (
    THEME_COLOR,
    CONTENT_BG,
    SUCCESS_COLOR,
    DANGER_COLOR,
    WARNING_COLOR,
    TEXT_DARK,
    TEXT_LIGHT,
    FONT_HEADING,
    FONT_NORMAL,
    FONT_BUTTON,
    FONT_SMALL,
    SIDEBAR_COLOR,
    WARD_DAILY_RATES,
)
from utils import calculate_bill_total, calculate_bed_charges, apply_discount, format_currency


class Billing:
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

        toolbar = tk.Frame(self.parent, bg=CONTENT_BG)
        toolbar.pack(fill="x", padx=30, pady=(20, 0))

        tk.Label(
            toolbar,
            text="Billing & Payments",
            font=FONT_HEADING,
            bg=CONTENT_BG,
            fg=TEXT_DARK,
        ).pack(side="left")

        btn_frame = tk.Frame(toolbar, bg=CONTENT_BG)
        btn_frame.pack(side="right")

        tk.Button(
            btn_frame,
            text="+ Generate New Bill",
            font=FONT_BUTTON,
            bg=SUCCESS_COLOR,
            fg="white",
            relief="flat",
            cursor="hand2",
            pady=7,
            padx=14,
            command=self._open_generate_bill,
        ).pack(side="left", padx=(0, 6))

        tk.Button(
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
        ).pack(side="left")

        # ── Filter ──
        filter_frame = tk.Frame(self.parent, bg=CONTENT_BG)
        filter_frame.pack(fill="x", padx=30, pady=(14, 0))

        tk.Label(filter_frame, text="Status:", font=FONT_NORMAL, bg=CONTENT_BG, fg=TEXT_DARK).pack(side="left", padx=(0, 6))
        self.filter_status_var = tk.StringVar(value="All")
        ttk.Combobox(filter_frame, textvariable=self.filter_status_var,
                     values=["All", "Pending", "Paid"],
                     font=FONT_NORMAL, width=12, state="readonly").pack(side="left", padx=(0, 10))

        tk.Label(filter_frame, text="Search:", font=FONT_NORMAL, bg=CONTENT_BG, fg=TEXT_DARK).pack(side="left", padx=(0, 6))
        self.search_var = tk.StringVar()
        tk.Entry(filter_frame, textvariable=self.search_var, font=FONT_NORMAL, width=22,
                 relief="solid", bd=1).pack(side="left", ipady=4, padx=(0, 8))

        tk.Button(filter_frame, text="Apply", font=FONT_NORMAL, bg="#d5d5d5", fg="#333333",
                  relief="flat", cursor="hand2", padx=12, pady=4,
                  command=self._apply_filter).pack(side="left", padx=(0, 6))
        tk.Button(filter_frame, text="Show All", font=FONT_NORMAL, bg="#d5d5d5", fg="#333333",
                  relief="flat", cursor="hand2", padx=12, pady=4,
                  command=self._load_all).pack(side="left")

        # ── Summary cards ──
        self.summary_frame = tk.Frame(self.parent, bg=CONTENT_BG)
        self.summary_frame.pack(fill="x", padx=30, pady=(12, 0))

        tk.Frame(self.parent, bg="#dde3ea", height=1).pack(fill="x", padx=30, pady=(8, 0))

        # ── Table ──
        table_frame = tk.Frame(self.parent, bg=CONTENT_BG)
        table_frame.pack(fill="both", expand=True, padx=30, pady=10)

        cols = ("bill_id", "patient_id", "patient_name", "consultation_fee",
                "bed_charges", "misc_charges", "discount", "total", "payment_status", "created_at")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings", selectmode="browse")

        col_cfg = [
            ("bill_id",          "Bill ID",       110),
            ("patient_id",       "Patient ID",     95),
            ("patient_name",     "Patient",        150),
            ("consultation_fee", "Consult. (₹)",   100),
            ("bed_charges",      "Bed (₹)",         80),
            ("misc_charges",     "Misc. (₹)",       80),
            ("discount",         "Discount (₹)",    90),
            ("total",            "Total (₹)",      100),
            ("payment_status",   "Status",          90),
            ("created_at",       "Date",           110),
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

        self.tree.bind("<Double-1>", lambda e: self._view_bill())

        # ── Actions ──
        action_bar = tk.Frame(self.parent, bg=CONTENT_BG)
        action_bar.pack(fill="x", padx=30, pady=(0, 14))

        for label, color, status in [
            ("Mark Paid",   SUCCESS_COLOR, "Paid"),
        ]:
            tk.Button(
                action_bar,
                text=label,
                font=FONT_NORMAL,
                bg=color,
                fg="white",
                relief="flat",
                cursor="hand2",
                pady=7,
                padx=12,
                command=lambda s=status: self._update_status(s),
            ).pack(side="left", padx=(0, 6))

        tk.Button(
            action_bar,
            text="View Details",
            font=FONT_NORMAL,
            bg="#d5d5d5",
            fg="#333333",
            relief="flat",
            cursor="hand2",
            pady=7,
            padx=12,
            command=self._view_bill,
        ).pack(side="left", padx=(0, 6))

        self._load_all()

    # ─────────────────────────────────────────────
    # DATA
    # ─────────────────────────────────────────────

    def _load_all(self):
        self.filter_status_var.set("All")
        self.search_var.set("")
        bills = db.get_all_bills()
        self._refresh_summary(bills)
        self._populate_table(bills)

    def _apply_filter(self):
        bills = db.get_all_bills()
        status_f = self.filter_status_var.get()
        search_f = self.search_var.get().strip().lower()

        if status_f and status_f != "All":
            bills = [b for b in bills if b.get("payment_status") == status_f]
        if search_f:
            filtered = []
            for b in bills:
                pat = db.get_patient_by_id(b.get("patient_id", ""))
                pat_name = pat.get("name", "").lower() if pat else ""
                if (search_f in b.get("bill_id", "").lower()
                        or search_f in b.get("patient_id", "").lower()
                        or search_f in pat_name):
                    filtered.append(b)
            bills = filtered

        self._refresh_summary(bills)
        self._populate_table(bills)

    def _refresh_summary(self, bills):
        for w in self.summary_frame.winfo_children():
            w.destroy()

        total_bills   = len(bills)
        paid_bills    = [b for b in bills if b.get("payment_status") == "Paid"]
        pending_bills = [b for b in bills if b.get("payment_status") == "Pending"]
        total_revenue = sum(b.get("total_amount", 0) for b in paid_bills)
        total_pending = sum(b.get("total_amount", 0) for b in pending_bills)

        summaries = [
            ("Total Bills",      total_bills,              THEME_COLOR),
            ("Paid",             len(paid_bills),          SUCCESS_COLOR),
            ("Pending",          len(pending_bills),       WARNING_COLOR),
            ("Total Revenue",    format_currency(total_revenue), SUCCESS_COLOR),
            ("Pending Amount",   format_currency(total_pending), DANGER_COLOR),
        ]
        for col, (title, val, color) in enumerate(summaries):
            self.summary_frame.columnconfigure(col, weight=1)
            card = tk.Frame(self.summary_frame, bg="white", padx=14, pady=10,
                            highlightthickness=1, highlightbackground="#dde3ea")
            card.grid(row=0, column=col, padx=6, pady=6, sticky="nsew")
            tk.Label(card, text=str(val), font=("Helvetica", 15, "bold"), bg="white", fg=color).pack(anchor="w")
            tk.Label(card, text=title, font=FONT_SMALL, bg="white", fg=TEXT_LIGHT).pack(anchor="w")

    def _populate_table(self, bills):
        self.tree.delete(*self.tree.get_children())
        seen = set()
        for b in sorted(bills, key=lambda x: x.get("created_at", datetime.datetime.min), reverse=True):
            bill_id = b.get("bill_id", "")
            if not bill_id or bill_id in seen:
                continue
            seen.add(bill_id)

            pat = db.get_patient_by_id(b.get("patient_id", ""))
            pat_name = pat.get("name", "—") if pat else "—"
            created = b.get("created_at")
            created_str = created.strftime("%d %b %Y") if created else "—"
            disc_amt = b.get("discount_amount", 0)
            try:
                self.tree.insert("", "end", iid=bill_id, values=(
                    bill_id,
                    b.get("patient_id", ""),
                    pat_name,
                    f"{b.get('consultation_fee', 0):.0f}",
                    f"{b.get('bed_charges', 0):.0f}",
                    f"{b.get('misc_charges', 0):.0f}",
                    f"{disc_amt:.0f}" if disc_amt else "—",
                    f"{b.get('total_amount', 0):.0f}",
                    b.get("payment_status", "Pending"),
                    created_str,
                ))
            except tk.TclError:
                continue

    def _selected_bill_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Please select a bill.")
            return None
        return sel[0]

    def _update_status(self, status):
        bill_id = self._selected_bill_id()
        if not bill_id:
            return

        bill = db.get_bill_by_id(bill_id)
        if not bill:
            messagebox.showerror("Not Found", "Bill not found.")
            return

        current = bill.get("payment_status", "Pending")

        # Same-status no-op
        if current == status:
            messagebox.showinfo(
                "No Change",
                f"This bill is already marked as {status}."
            )
            return

        # A Paid bill cannot be reverted to Pending. "Paid" is a final state.
        if current == "Paid" and status == "Pending":
            messagebox.showwarning(
                "Invalid Transition",
                "This bill is already marked Paid.\n\n"
                "A paid bill cannot be reverted to Pending."
            )
            return

        # Valid transition: Pending -> Paid
        db.update_bill_status(bill_id, status)
        messagebox.showinfo("Updated", f"Bill marked as {status}.")
        self._load_all()

    # ─────────────────────────────────────────────
    # VIEW BILL DETAILS
    # ─────────────────────────────────────────────

    def _view_bill(self):
        bill_id = self._selected_bill_id()
        if not bill_id:
            return
        bill = db.get_bill_by_id(bill_id)
        if not bill:
            messagebox.showerror("Error", "Bill not found.")
            return

        pat = db.get_patient_by_id(bill.get("patient_id", ""))
        pat_name = pat.get("name", "—") if pat else "—"

        win = tk.Toplevel(self.parent)
        win.title(f"Bill Details — {bill_id}")
        win.geometry("500x560")
        win.configure(bg="white")
        win.resizable(False, False)
        win.grab_set()

        frm = tk.Frame(win, bg="white", padx=36, pady=24)
        frm.pack(fill="both", expand=True)

        tk.Label(frm, text="🧾", font=("Helvetica", 34), bg="white").pack()
        tk.Label(frm, text="Bill Receipt", font=("Helvetica", 16, "bold"), bg="white", fg=SIDEBAR_COLOR).pack()
        tk.Label(frm, text=f"Bill ID: {bill_id}", font=FONT_NORMAL, bg="white", fg=TEXT_LIGHT).pack(pady=(2, 16))

        receipt = tk.Frame(frm, bg="#f8f9fa", padx=20, pady=16,
                           highlightthickness=1, highlightbackground="#dde3ea")
        receipt.pack(fill="x")

        def row(label, value, bold=False, color=TEXT_DARK):
            f = tk.Frame(receipt, bg="#f8f9fa")
            f.pack(fill="x", pady=3)
            font = ("Helvetica", 11, "bold") if bold else FONT_NORMAL
            tk.Label(f, text=label, font=font, bg="#f8f9fa", fg=TEXT_LIGHT, width=22, anchor="w").pack(side="left")
            tk.Label(f, text=str(value), font=font, bg="#f8f9fa", fg=color, anchor="w").pack(side="left")

        row("Patient",         pat_name)
        row("Patient ID",      bill.get("patient_id", "—"))
        if bill.get("admission_id"):
            row("Admission ID",    bill.get("admission_id", "—"))
            row("Ward",            bill.get("ward", "—"))
            row("Days Stayed",     bill.get("days_stayed", 0))

        tk.Frame(receipt, bg="#dde3ea", height=1).pack(fill="x", pady=8)

        row("Consultation Fee",  format_currency(bill.get("consultation_fee", 0)))
        row("Bed Charges",       format_currency(bill.get("bed_charges", 0)))
        row("Misc. Charges",     format_currency(bill.get("misc_charges", 0)))

        subtotal = (bill.get("consultation_fee", 0) +
                    bill.get("bed_charges", 0) +
                    bill.get("misc_charges", 0))
        disc_amt  = bill.get("discount_amount", 0)
        disc_type = bill.get("discount_type", "")
        disc_val  = bill.get("discount_value", 0)
        if disc_amt:
            disc_label = f"{disc_val}{'%' if disc_type == '%' else ' ₹'} off"
            row("Subtotal",      format_currency(subtotal))
            row(f"Discount ({disc_label})", f"- {format_currency(disc_amt)}", color=SUCCESS_COLOR)

        tk.Frame(receipt, bg="#dde3ea", height=1).pack(fill="x", pady=8)

        status = bill.get("payment_status", "Pending")
        status_color = SUCCESS_COLOR if status == "Paid" else WARNING_COLOR
        row("TOTAL AMOUNT",  format_currency(bill.get("total_amount", 0)), bold=True, color=DANGER_COLOR)
        row("Payment Status", status, bold=True, color=status_color)

        created = bill.get("created_at")
        row("Bill Date",  created.strftime("%d %b %Y, %I:%M %p") if created else "—")
        row("Billed By",  bill.get("billed_by", "—"))

        btn_row = tk.Frame(frm, bg="white")
        btn_row.pack(pady=(18, 0))

        def mark(s):
            db.update_bill_status(bill_id, s)
            win.destroy()
            self._load_all()

        # Only valid transition: Pending -> Paid.
        # Paid is a final state — it cannot be reverted.
        if status == "Pending":
            tk.Button(btn_row, text="✅ Mark Paid", font=FONT_BUTTON, bg=SUCCESS_COLOR, fg="white",
                      relief="flat", cursor="hand2", pady=7, padx=14,
                      command=lambda: mark("Paid")).pack(side="left", padx=(0, 8))

        tk.Button(btn_row, text="Close", font=FONT_NORMAL, bg="#d5d5d5", fg="#333333",
                  relief="flat", cursor="hand2", pady=7, padx=14,
                  command=win.destroy).pack(side="left")

    # ─────────────────────────────────────────────
    # GENERATE BILL FORM
    # ─────────────────────────────────────────────

    def _open_generate_bill(self):
        win = tk.Toplevel(self.parent)
        win.title("Generate New Bill")
        win.geometry("580x660")
        win.configure(bg="white")
        win.resizable(False, False)
        win.grab_set()

        canvas = tk.Canvas(win, bg="white", highlightthickness=0)
        vsb = tk.Scrollbar(win, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        frm = tk.Frame(canvas, bg="white", padx=36, pady=20)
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
            lambda: (canvas.unbind_all("<MouseWheel>"), canvas.unbind_all("<Button-4>"),
                     canvas.unbind_all("<Button-5>"), win.destroy()),
        )

        tk.Label(frm, text="🧾", font=("Helvetica", 30), bg="white").pack()
        tk.Label(frm, text="Generate New Bill", font=FONT_HEADING, bg="white", fg=SIDEBAR_COLOR).pack(pady=(4, 18))

        patient_id_var    = tk.StringVar()
        consult_fee_var   = tk.StringVar(value="0")
        bed_charges_var   = tk.StringVar(value="0")
        misc_charges_var  = tk.StringVar(value="0")
        discount_type_var = tk.StringVar(value="%")
        discount_val_var  = tk.StringVar(value="0")
        total_var         = tk.StringVar(value="₹ 0.00")
        admission_id_var  = tk.StringVar(value="")
        ward_var          = tk.StringVar(value="")
        days_var          = tk.StringVar(value="0")

        found_admission = [None]

        def lbl(text):
            tk.Label(frm, text=text, font=("Helvetica", 10, "bold"), bg="white",
                     fg=TEXT_DARK, anchor="w").pack(fill="x", pady=(10, 2))

        lbl("Patient ID *")
        pat_row = tk.Frame(frm, bg="white")
        pat_row.pack(fill="x")
        pat_entry = tk.Entry(pat_row, textvariable=patient_id_var, font=FONT_NORMAL,
                             width=22, relief="solid", bd=1)
        pat_entry.pack(side="left", ipady=6, padx=(0, 10))
        pat_info_lbl = tk.Label(pat_row, text="—", font=FONT_NORMAL, bg="white", fg=TEXT_LIGHT)
        pat_info_lbl.pack(side="left")

        ipd_info_frame = tk.Frame(frm, bg="#f0f4f8", padx=12, pady=8)
        ipd_info_lbl = tk.Label(ipd_info_frame, text="", font=FONT_SMALL, bg="#f0f4f8", fg=TEXT_DARK)
        ipd_info_lbl.pack(anchor="w")

        def on_patient_tab(e=None):
            pid = patient_id_var.get().strip()
            p = db.get_patient_by_id(pid)
            if not p:
                pat_info_lbl.config(text="Not found", fg=DANGER_COLOR)
                ipd_info_frame.pack_forget()
                found_admission[0] = None
                return
            pat_info_lbl.config(text=p.get("name", ""), fg=SUCCESS_COLOR)

            adm = db.get_admission_by_patient(pid)
            if adm:
                found_admission[0] = adm
                adm_date = adm.get("admission_date")
                days = (datetime.datetime.now() - adm_date).days if adm_date else 0
                days = max(days, 1)
                ward = adm.get("ward", "")
                rate = WARD_DAILY_RATES.get(ward, 0)
                bed_cost = calculate_bed_charges(rate, days)

                admission_id_var.set(adm.get("admission_id", ""))
                ward_var.set(ward)
                days_var.set(str(days))
                bed_charges_var.set(str(bed_cost))

                ipd_info_lbl.config(
                    text=f"IPD: Admission {adm.get('admission_id')} | Ward: {ward} | "
                         f"Bed: {adm.get('bed_number')} | Days: {days} | "
                         f"Bed Charges: ₹{bed_cost}"
                )
                ipd_info_frame.pack(fill="x", pady=(4, 0))

                doc = None
                apts = db.get_appointments_by_patient(pid)
                if apts:
                    latest = sorted(apts, key=lambda a: a.get("date", ""), reverse=True)[0]
                    doc = db.get_doctor_by_id(latest.get("doctor_id", ""))
                if doc:
                    consult_fee_var.set(str(doc.get("consultation_fee", 0)))
                recalc()
            else:
                found_admission[0] = None
                ipd_info_frame.pack_forget()
                doc = None
                apts = db.get_appointments_by_patient(pid)
                if apts:
                    latest = sorted(apts, key=lambda a: a.get("date", ""), reverse=True)[0]
                    doc = db.get_doctor_by_id(latest.get("doctor_id", ""))
                if doc:
                    consult_fee_var.set(str(doc.get("consultation_fee", 0)))
                recalc()

        pat_entry.bind("<FocusOut>", on_patient_tab)
        pat_entry.bind("<Return>", on_patient_tab)

        lbl("Consultation Fee (₹)")
        tk.Entry(frm, textvariable=consult_fee_var, font=FONT_NORMAL, width=18,
                 relief="solid", bd=1).pack(anchor="w", ipady=6)

        lbl("Bed / Ward Charges (₹)  — auto-calculated for IPD patients")
        tk.Entry(frm, textvariable=bed_charges_var, font=FONT_NORMAL, width=18,
                 relief="solid", bd=1).pack(anchor="w", ipady=6)

        lbl("Miscellaneous Charges (₹)  (medicines, tests, etc.)")
        tk.Entry(frm, textvariable=misc_charges_var, font=FONT_NORMAL, width=18,
                 relief="solid", bd=1).pack(anchor="w", ipady=6)

        lbl("Discount")
        disc_row = tk.Frame(frm, bg="white")
        disc_row.pack(anchor="w", pady=(0, 4))
        tk.Radiobutton(disc_row, text="% Percentage", variable=discount_type_var, value="%",
                       font=FONT_NORMAL, bg="white", fg=TEXT_DARK,
                       activebackground="white", cursor="hand2").pack(side="left", padx=(0, 12))
        tk.Radiobutton(disc_row, text="₹ Flat Amount", variable=discount_type_var, value="₹",
                       font=FONT_NORMAL, bg="white", fg=TEXT_DARK,
                       activebackground="white", cursor="hand2").pack(side="left")
        disc_entry_row = tk.Frame(frm, bg="white")
        disc_entry_row.pack(anchor="w")
        tk.Entry(disc_entry_row, textvariable=discount_val_var, font=FONT_NORMAL,
                 width=12, relief="solid", bd=1).pack(side="left", ipady=6, padx=(0, 8))
        disc_preview = tk.Label(disc_entry_row, text="", font=FONT_SMALL, bg="white", fg=SUCCESS_COLOR)
        disc_preview.pack(side="left")

        tk.Frame(frm, bg="#dde3ea", height=1).pack(fill="x", pady=(14, 8))

        total_row = tk.Frame(frm, bg="white")
        total_row.pack(fill="x")
        tk.Label(total_row, text="TOTAL AMOUNT:", font=("Helvetica", 13, "bold"),
                 bg="white", fg=TEXT_DARK).pack(side="left")
        total_display = tk.Label(total_row, textvariable=total_var, font=("Helvetica", 16, "bold"),
                                 bg="white", fg=DANGER_COLOR)
        total_display.pack(side="left", padx=(14, 0))

        calc_btn = tk.Button(frm, text="Calculate Total", font=FONT_NORMAL, bg="#d5d5d5", fg="#333333",
                             relief="flat", cursor="hand2", pady=5, padx=12, command=lambda: recalc())
        calc_btn.pack(anchor="w", pady=(8, 0))

        def recalc():
            try:
                c = float(consult_fee_var.get() or 0)
                b = float(bed_charges_var.get() or 0)
                m = float(misc_charges_var.get() or 0)
                subtotal = calculate_bill_total(c, b, m)
                dv = float(discount_val_var.get() or 0)
                dt = discount_type_var.get()
                disc_amount, final_total = apply_discount(subtotal, dt, dv)
                if disc_amount:
                    disc_preview.config(text=f"Saving {format_currency(disc_amount)}")
                else:
                    disc_preview.config(text="")
                total_var.set(format_currency(final_total))
            except ValueError:
                total_var.set("— invalid input —")

        for var in (consult_fee_var, bed_charges_var, misc_charges_var,
                    discount_val_var, discount_type_var):
            var.trace_add("write", lambda *_: recalc())

        def submit():
            pid = patient_id_var.get().strip()
            if not pid:
                messagebox.showwarning("Missing", "Enter Patient ID.", parent=win)
                return
            patient = db.get_patient_by_id(pid)
            if not patient:
                messagebox.showerror("Not Found", f"No patient with ID: {pid}", parent=win)
                return

            try:
                c = float(consult_fee_var.get() or 0)
                b = float(bed_charges_var.get() or 0)
                m = float(misc_charges_var.get() or 0)
                dv = float(discount_val_var.get() or 0)
            except ValueError:
                messagebox.showwarning("Invalid", "Enter valid numbers for charges.", parent=win)
                return

            subtotal = calculate_bill_total(c, b, m)
            dt = discount_type_var.get()
            disc_amount, final_total = apply_discount(subtotal, dt, dv)
            adm = found_admission[0]

            bill_data = {
                "patient_id":       pid,
                "patient_name":     patient.get("name", ""),
                "consultation_fee": c,
                "bed_charges":      b,
                "misc_charges":     m,
                "discount_type":    dt,
                "discount_value":   dv,
                "discount_amount":  disc_amount,
                "total_amount":     final_total,
                "admission_id":     adm.get("admission_id", "") if adm else "",
                "ward":             adm.get("ward", "") if adm else "",
                "days_stayed":      int(days_var.get() or 0) if adm else 0,
                "billed_by":        self.user.get("name", ""),
            }
            bill_id = db.create_bill(bill_data)
            disc_info = f"\nDiscount: {format_currency(disc_amount)}" if disc_amount else ""
            messagebox.showinfo(
                "Bill Generated",
                f"Bill created successfully!\n\n"
                f"Bill ID: {bill_id}\n"
                f"Patient: {patient.get('name')}\n"
                f"Subtotal: {format_currency(subtotal)}"
                f"{disc_info}\n"
                f"Total Amount: {format_currency(final_total)}\n"
                f"Status: Pending",
                parent=win,
            )
            canvas.unbind_all("<MouseWheel>")
            canvas.unbind_all("<Button-4>")
            canvas.unbind_all("<Button-5>")
            win.destroy()
            self._load_all()

        tk.Button(
            frm,
            text="Generate Bill",
            font=FONT_BUTTON,
            bg=SUCCESS_COLOR,
            fg="white",
            relief="flat",
            cursor="hand2",
            pady=9,
            padx=24,
            command=submit,
        ).pack(pady=(14, 0))

    # ─────────────────────────────────────────────
    # EXPORT
    # ─────────────────────────────────────────────

    def _export_csv(self):
        import os
        from utils import export_bills_to_csv, ensure_export_dir
        ensure_export_dir()
        bills = db.get_all_bills()
        if not bills:
            messagebox.showinfo("No Data", "No bills to export.")
            return
        filepath = export_bills_to_csv(bills)
        messagebox.showinfo("Exported", f"Bills exported to:\n{os.path.abspath(filepath)}")
