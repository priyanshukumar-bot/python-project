import tkinter as tk
from tkinter import messagebox
import datetime
from config import (
    THEME_COLOR, SIDEBAR_COLOR, SIDEBAR_TEXT, CONTENT_BG,
    CARD_BG, BORDER_COLOR, TEXT_DARK, TEXT_LIGHT,
    TOPBAR_COLOR, INPUT_BG, FONT_HEADING, FONT_NORMAL,
    FONT_BUTTON, FONT_SMALL, DANGER_COLOR, SUCCESS_COLOR,
    WARNING_COLOR, ACCENT_COLOR,
)

_SB_ACTIVE = "#1e40af"
_SB_HOVER  = "#1e3a8a"


class BaseDashboard:
    NAV_ITEMS = []

    def __init__(self, root, user):
        self.root = root
        self.user = user
        self._nav_buttons = {}
        self._clock_job   = None
        self._active_nav_cmd = None
        self._clear_root()
        self._build_layout()

    def _clear_root(self):
        if self._clock_job:
            try:
                self.root.after_cancel(self._clock_job)
            except Exception:
                pass
        for w in self.root.winfo_children():
            w.destroy()

    def _build_layout(self):
        self._build_topbar()
        main = tk.Frame(self.root, bg=CONTENT_BG)
        main.pack(side="top", fill="both", expand=True)

        self.sidebar = tk.Frame(main, bg=SIDEBAR_COLOR, width=224)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.content = tk.Frame(main, bg=CONTENT_BG)
        self.content.pack(side="left", fill="both", expand=True)

        self._build_sidebar()
        self._on_first_nav()

    def _build_topbar(self):
        bar = tk.Frame(self.root, bg=TOPBAR_COLOR, height=52)
        bar.pack(side="top", fill="x")
        bar.pack_propagate(False)
        tk.Frame(self.root, bg="#bfdbfe", height=2).pack(side="top", fill="x")

        role = self.user.get("role", "")
        name = self.user.get("name", "")

        role_colors = {
            "Admin": ACCENT_COLOR, "Doctor": SUCCESS_COLOR,
            "Receptionist": WARNING_COLOR, "Patient": "#0891b2",
        }
        rc = role_colors.get(role, THEME_COLOR)

        badge = tk.Frame(bar, bg=rc, padx=10, pady=6)
        badge.pack(side="left", padx=(14, 0), pady=10)
        tk.Label(badge, text="✚  MediCare", font=("Helvetica", 10, "bold"),
                 bg=rc, fg="white").pack()

        tk.Label(bar, text="Hospital Management System",
                 font=("Helvetica", 12, "bold"), bg=TOPBAR_COLOR, fg="white"
                 ).pack(side="left", padx=(12, 0))

        tk.Label(bar, text=f"{role}: {name}",
                 font=FONT_NORMAL, bg=TOPBAR_COLOR, fg="#bfdbfe"
                 ).pack(side="left", padx=(20, 0))

        self._clock_label = tk.Label(bar, text="",
                                     font=FONT_SMALL, bg=TOPBAR_COLOR, fg="#bfdbfe")
        self._clock_label.pack(side="right", padx=16)
        self._tick_clock()

    def _tick_clock(self):
        try:
            now = datetime.datetime.now().strftime("%a, %d %b %Y  %I:%M %p")
            self._clock_label.config(text=now)
            self._clock_job = self.root.after(30000, self._tick_clock)
        except Exception:
            pass

    def _build_sidebar(self):
        role = self.user.get("role", "")
        name = self.user.get("name", "User")

        brand = tk.Frame(self.sidebar, bg=SIDEBAR_COLOR, pady=18)
        brand.pack(fill="x")

        av_colors = {
            "Admin": ACCENT_COLOR, "Doctor": SUCCESS_COLOR,
            "Receptionist": WARNING_COLOR, "Patient": "#0891b2",
        }
        av_bg = av_colors.get(role, THEME_COLOR)

        circle = tk.Frame(brand, bg=av_bg, width=50, height=50)
        circle.pack()
        circle.pack_propagate(False)
        tk.Label(circle, text=name[:1].upper(), font=("Helvetica", 22, "bold"),
                 bg=av_bg, fg="white").place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(self.sidebar, text=name[:22], font=("Helvetica", 10, "bold"),
                 bg=SIDEBAR_COLOR, fg=SIDEBAR_TEXT, wraplength=200).pack(pady=(8, 0))
        tk.Label(self.sidebar, text=role, font=FONT_SMALL,
                 bg=SIDEBAR_COLOR, fg="#93c5fd").pack()

        if role == "Doctor":
            spec = self.user.get("specialization", "")
            if not spec:
                import db as _db
                doc = _db.get_doctor_by_id(self.user.get("doctor_id", ""))
                if doc:
                    spec = doc.get("specialization", "")
            if spec:
                tk.Label(self.sidebar, text=spec, font=("Helvetica", 8),
                         bg=SIDEBAR_COLOR, fg="#93c5fd").pack()

        tk.Frame(self.sidebar, bg="#3b82f6", height=1).pack(fill="x", padx=14, pady=12)

        nav = tk.Frame(self.sidebar, bg=SIDEBAR_COLOR)
        nav.pack(fill="x", padx=6)

        # Nav item icons (simple, readable unicode)
        ICONS = {
            "show_overview":           "📊",
            "show_patients":           "👥",
            "show_patient_list":       "👥",
            "show_register_patient":   "➕",
            "show_doctors":            "🩺",
            "show_appointments":       "📅",
            "show_book_appointment":   "📅",
            "show_all_appointments":   "📅",
            "show_today_appointments": "📅",
            "show_my_patients":        "👥",
            "show_profile":            "👤",
            "show_my_profile":         "👤",
            "show_edit_profile":       "✏️",
            "show_ipd":                "🏨",
            "show_billing":            "💳",
            "show_prescriptions":      "💊",
            "show_activity_log":       "📋",
            "show_analytics":          "📈",
            "show_change_password":    "🔒",
            "show_logout":             "🚪",
        }

        for item in self.NAV_ITEMS:
            if item[0] == "---":
                tk.Frame(nav, bg="#3b82f6", height=1).pack(fill="x", padx=8, pady=6)
                continue
            label, _icon, cmd = item
            icon = ICONS.get(cmd, "•")
            btn = tk.Button(
                nav, text=f"  {icon}   {label}",
                font=FONT_NORMAL, bg=SIDEBAR_COLOR, fg=SIDEBAR_TEXT,
                activebackground=_SB_ACTIVE, activeforeground="white",
                relief="flat", anchor="w", cursor="hand2",
                pady=10, padx=14, bd=0,
                command=lambda c=cmd: self._nav_click(c),
            )
            btn.pack(fill="x", pady=1)

            # Hover effect — only when not the active button
            def make_hover(b=btn, c=cmd):
                def on_enter(_):
                    if self._active_nav_cmd != c:
                        try: b.config(bg=_SB_HOVER)
                        except tk.TclError: pass
                def on_leave(_):
                    if self._active_nav_cmd != c:
                        try: b.config(bg=SIDEBAR_COLOR)
                        except tk.TclError: pass
                return on_enter, on_leave

            en, lv = make_hover()
            btn.bind("<Enter>", en)
            btn.bind("<Leave>", lv)
            self._nav_buttons[cmd] = btn

    def _nav_click(self, cmd):
        self._active_nav_cmd = cmd
        for c, btn in self._nav_buttons.items():
            btn.config(bg=SIDEBAR_COLOR, fg=SIDEBAR_TEXT, font=FONT_NORMAL)
        if cmd in self._nav_buttons:
            self._nav_buttons[cmd].config(bg=_SB_ACTIVE, fg="white",
                                          font=("Helvetica", 10, "bold"))
        method = getattr(self, cmd, None)
        if method:
            method()

    def _on_first_nav(self):
        for item in self.NAV_ITEMS:
            if item[0] != "---":
                self._nav_click(item[2])
                break

    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def _page_header(self, title, subtitle=""):
        hdr = tk.Frame(self.content, bg=CONTENT_BG)
        hdr.pack(fill="x", padx=24, pady=(16, 0))
        tk.Label(hdr, text=title, font=FONT_HEADING,
                 bg=CONTENT_BG, fg=TEXT_DARK).pack(anchor="w")
        if subtitle:
            tk.Label(hdr, text=subtitle, font=FONT_NORMAL,
                     bg=CONTENT_BG, fg=TEXT_LIGHT).pack(anchor="w", pady=(2, 0))
        tk.Frame(self.content, bg=BORDER_COLOR, height=1
                 ).pack(fill="x", padx=24, pady=(8, 0))

    def _stat_card(self, parent, title, value, color, icon, row, col):
        f = tk.Frame(parent, bg=CARD_BG, padx=16, pady=14,
                     highlightthickness=1, highlightbackground=BORDER_COLOR)
        f.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
        accent = tk.Frame(f, bg=color, width=4)
        accent.pack(side="left", fill="y", padx=(0, 12))
        info = tk.Frame(f, bg=CARD_BG)
        info.pack(side="left", fill="both", expand=True)
        tk.Label(info, text=str(value), font=("Helvetica", 22, "bold"),
                 bg=CARD_BG, fg=color).pack(anchor="w")
        tk.Label(info, text=title, font=FONT_SMALL,
                 bg=CARD_BG, fg=TEXT_LIGHT).pack(anchor="w")

    def show_logout(self):
        if messagebox.askyesno("Logout",
                               f"Logout from {self.user.get('name', 'this account')}?"):
            if self._clock_job:
                try:
                    self.root.after_cancel(self._clock_job)
                except Exception:
                    pass
            from gui.login import LoginWindow
            self._clear_root()
            LoginWindow(self.root)

    # ── Change Password — rendered INLINE in content area ──────
    def show_change_password(self):
        self._clear_content()
        self._page_header("Change Password", "Update your login password")

        outer = tk.Frame(self.content, bg=CONTENT_BG)
        outer.pack(expand=True, fill="both", padx=60, pady=30)

        card = tk.Frame(outer, bg=CARD_BG, padx=40, pady=0,
                        highlightthickness=1, highlightbackground=BORDER_COLOR)
        card.pack(expand=True, fill="none")

        # Coloured header strip
        hdr = tk.Frame(card, bg=THEME_COLOR, pady=18)
        hdr.pack(fill="x", pady=(0, 24))
        tk.Label(hdr, text="Change Password", font=FONT_HEADING,
                 bg=THEME_COLOR, fg="white").pack()
        tk.Label(hdr, text="Enter your current password, then choose a new one",
                 font=FONT_SMALL, bg=THEME_COLOR, fg="#bfdbfe").pack(pady=(4, 0))

        frm = tk.Frame(card, bg=CARD_BG)
        frm.pack(padx=10, pady=10)

        def lbl(text):
            tk.Label(frm, text=text, font=("Helvetica", 9, "bold"),
                     bg=CARD_BG, fg=TEXT_DARK, anchor="w"
                     ).pack(fill="x", pady=(12, 3))

        cur_var  = tk.StringVar()
        new_var  = tk.StringVar()
        conf_var = tk.StringVar()

        lbl("Current Password")
        tk.Entry(frm, textvariable=cur_var, font=FONT_NORMAL, width=36,
                 show="*", bg=INPUT_BG, fg=TEXT_DARK, relief="solid", bd=1
                 ).pack(fill="x", ipady=8)

        lbl("New Password  (min. 6 characters)")
        tk.Entry(frm, textvariable=new_var, font=FONT_NORMAL, width=36,
                 show="*", bg=INPUT_BG, fg=TEXT_DARK, relief="solid", bd=1
                 ).pack(fill="x", ipady=8)

        lbl("Confirm New Password")
        tk.Entry(frm, textvariable=conf_var, font=FONT_NORMAL, width=36,
                 show="*", bg=INPUT_BG, fg=TEXT_DARK, relief="solid", bd=1
                 ).pack(fill="x", ipady=8)

        msg_var = tk.StringVar()
        msg_lbl = tk.Label(frm, textvariable=msg_var, font=FONT_SMALL,
                           bg=CARD_BG, fg=DANGER_COLOR)
        msg_lbl.pack(anchor="w", pady=(8, 0))

        def save():
            import db
            cur  = cur_var.get().strip()
            new  = new_var.get().strip()
            conf = conf_var.get().strip()

            if not cur or not new or not conf:
                msg_var.set("All fields are required.")
                msg_lbl.config(fg=DANGER_COLOR)
                return
            if len(new) < 6:
                msg_var.set("New password must be at least 6 characters.")
                msg_lbl.config(fg=DANGER_COLOR)
                return
            if new != conf:
                msg_var.set("New passwords do not match.")
                msg_lbl.config(fg=DANGER_COLOR)
                return

            role = self.user.get("role", "")
            if role == "Patient":
                user_doc = db.get_db()["users"].find_one(
                    {"patient_id": self.user.get("patient_id"), "role": "Patient"})
            else:
                user_doc = db.get_user_by_username(self.user.get("username", ""))

            if not user_doc or not db.verify_current_password(user_doc, cur):
                msg_var.set("Current password is incorrect.")
                msg_lbl.config(fg=DANGER_COLOR)
                return

            db.change_password(user_doc["_id"], new)

            msg_var.set("Password updated successfully!")
            msg_lbl.config(fg=SUCCESS_COLOR)
            cur_var.set("")
            new_var.set("")
            conf_var.set("")

        btn_row = tk.Frame(frm, bg=CARD_BG)
        btn_row.pack(fill="x", pady=(20, 20))

        tk.Button(btn_row, text="<  Back", font=FONT_NORMAL,
                  bg=BORDER_COLOR, fg=TEXT_DARK, relief="flat", cursor="hand2",
                  padx=14, pady=9, command=self._on_first_nav
                  ).pack(side="left", padx=(0, 10))

        tk.Button(btn_row, text="Update Password", font=FONT_BUTTON,
                  bg=SUCCESS_COLOR, fg="white", relief="flat", cursor="hand2",
                  padx=20, pady=9, command=save).pack(side="left")
