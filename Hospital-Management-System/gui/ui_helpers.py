"""
Shared UI helpers for consistent, polished look across all screens.

Features:
  - pretty_button()     : consistent button with hover effect
  - make_scrollable()   : wraps any content frame in a scrollable canvas
                          (mouse-enter binding — no global leak)
  - set_appwide_style() : ttk theme + Treeview / scrollbar / combobox polish
"""

import tkinter as tk
from tkinter import ttk
from config import (
    THEME_COLOR, CARD_BG, BORDER_COLOR, TEXT_DARK,
    TEXT_LIGHT, CONTENT_BG, HOVER_COLOR, FONT_BUTTON,
    INPUT_BG, SUCCESS_COLOR, DANGER_COLOR, WARNING_COLOR,
    ACCENT_COLOR,
)


# ─── Color palette for semantic buttons ───────────────────
_BUTTON_COLORS = {
    "primary":   (THEME_COLOR,   HOVER_COLOR,   "white"),
    "success":   (SUCCESS_COLOR, "#15803d",     "white"),
    "danger":    (DANGER_COLOR,  "#b91c1c",     "white"),
    "warning":   (WARNING_COLOR, "#b45309",     "white"),
    "accent":    (ACCENT_COLOR,  "#6d28d9",     "white"),
    "info":      ("#0891b2",     "#0e7490",     "white"),
    "neutral":   ("#e2e8f0",     "#cbd5e1",     TEXT_DARK),
    "ghost":     (CARD_BG,       "#f1f5f9",     TEXT_DARK),
}


def pretty_button(parent, text, command=None, kind="primary",
                  pady=9, padx=18, font=None, width=None, icon=""):
    """
    Returns a polished Button with hover effect and consistent styling.

    kind: 'primary' | 'success' | 'danger' | 'warning' | 'accent'
          | 'info' | 'neutral' | 'ghost'
    """
    bg, hover_bg, fg = _BUTTON_COLORS.get(kind, _BUTTON_COLORS["primary"])
    font = font or FONT_BUTTON
    label = f"{icon}  {text}".strip() if icon else text

    kw = dict(
        text=label, command=command, font=font,
        bg=bg, fg=fg, activebackground=hover_bg, activeforeground=fg,
        relief="flat", cursor="hand2", bd=0,
        pady=pady, padx=padx,
    )
    if width is not None:
        kw["width"] = width

    btn = tk.Button(parent, **kw)

    # Hover effect (Tk Button ignores :hover CSS, so do it manually)
    def on_enter(_):
        try:
            btn.config(bg=hover_bg)
        except tk.TclError:
            pass

    def on_leave(_):
        try:
            btn.config(bg=bg)
        except tk.TclError:
            pass

    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    return btn


def make_scrollable(parent, bg=None):
    """
    Wrap a parent in a vertically-scrollable canvas.
    Returns the inner Frame you should pack your content into.

    Uses mouse-enter binding so scroll only affects THIS canvas
    (no global bind_all leak between screens).
    """
    bg = bg or CONTENT_BG

    # Outer container takes the whole parent
    container = tk.Frame(parent, bg=bg)
    container.pack(fill="both", expand=True)

    canvas = tk.Canvas(container, bg=bg, highlightthickness=0)
    vsb = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=vsb.set)

    vsb.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)

    inner = tk.Frame(canvas, bg=bg)
    window_id = canvas.create_window((0, 0), window=inner, anchor="nw")

    def _on_inner_config(event):
        canvas.configure(scrollregion=canvas.bbox("all"))

    def _on_canvas_config(event):
        # Make the inner frame match canvas width (so content wraps naturally)
        canvas.itemconfig(window_id, width=event.width)

    inner.bind("<Configure>", _on_inner_config)
    canvas.bind("<Configure>", _on_canvas_config)

    # Per-canvas scroll binding — only when mouse is over this canvas
    def _on_mousewheel(event):
        try:
            if event.num == 4:       # Linux up
                canvas.yview_scroll(-1, "units")
            elif event.num == 5:     # Linux down
                canvas.yview_scroll(1, "units")
            else:                    # Windows / Mac
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except tk.TclError:
            pass

    def _bind_wheel(_):
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        canvas.bind_all("<Button-4>",   _on_mousewheel)
        canvas.bind_all("<Button-5>",   _on_mousewheel)

    def _unbind_wheel(_):
        canvas.unbind_all("<MouseWheel>")
        canvas.unbind_all("<Button-4>")
        canvas.unbind_all("<Button-5>")

    canvas.bind("<Enter>", _bind_wheel)
    canvas.bind("<Leave>", _unbind_wheel)

    return inner


def set_appwide_style():
    """
    Set ttk Treeview, Scrollbar, Combobox, Notebook styles.
    Called once from main.py.
    """
    style = ttk.Style()
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    # ── Treeview ──
    style.configure("Treeview",
                    background=CARD_BG,
                    fieldbackground=CARD_BG,
                    foreground=TEXT_DARK,
                    rowheight=32,
                    borderwidth=0,
                    font=("Helvetica", 10))
    style.configure("Treeview.Heading",
                    background="#dbeafe",
                    foreground="#1e40af",
                    font=("Helvetica", 9, "bold"),
                    relief="flat",
                    padding=(10, 8))
    style.map("Treeview",
              background=[("selected", THEME_COLOR)],
              foreground=[("selected", "white")])
    style.map("Treeview.Heading",
              background=[("active", "#bfdbfe")])

    # ── Scrollbars — slim modern style ──
    style.configure("Vertical.TScrollbar",
                    troughcolor=CONTENT_BG,
                    background="#cbd5e1",
                    borderwidth=0,
                    arrowsize=12,
                    arrowcolor=TEXT_LIGHT,
                    gripcount=0)
    style.map("Vertical.TScrollbar",
              background=[("active", "#94a3b8")])

    style.configure("Horizontal.TScrollbar",
                    troughcolor=CONTENT_BG,
                    background="#cbd5e1",
                    borderwidth=0,
                    arrowsize=12,
                    arrowcolor=TEXT_LIGHT)

    # ── Combobox ──
    style.configure("TCombobox",
                    fieldbackground=INPUT_BG,
                    background=CARD_BG,
                    foreground=TEXT_DARK,
                    selectbackground=THEME_COLOR,
                    selectforeground="white",
                    padding=(8, 6),
                    arrowcolor=TEXT_LIGHT,
                    bordercolor=BORDER_COLOR)
    style.map("TCombobox",
              fieldbackground=[("readonly", INPUT_BG)],
              background=[("readonly", CARD_BG)],
              foreground=[("readonly", TEXT_DARK)])

    # ── Notebook ──
    style.configure("TNotebook",
                    background=CONTENT_BG,
                    borderwidth=0,
                    tabmargins=(2, 5, 2, 0))
    style.configure("TNotebook.Tab",
                    padding=(16, 8),
                    background=BORDER_COLOR,
                    foreground=TEXT_LIGHT,
                    font=("Helvetica", 10))
    style.map("TNotebook.Tab",
              background=[("selected", THEME_COLOR)],
              foreground=[("selected", "white")])

    # ── LabelFrame ──
    style.configure("TLabelframe",
                    background=CARD_BG,
                    foreground=THEME_COLOR,
                    borderwidth=1,
                    relief="solid")
    style.configure("TLabelframe.Label",
                    background=CARD_BG,
                    foreground=THEME_COLOR,
                    font=("Helvetica", 9, "bold"))
