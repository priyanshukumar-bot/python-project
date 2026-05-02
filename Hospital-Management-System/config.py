"""
Application configuration — design tokens, constants, and database settings.
"""


# ─────────────────────────────────────────────
# DATABASE
# ─────────────────────────────────────────────

MONGO_URI = "mongodb://localhost:27017/"
DB_NAME   = "hospital_db"


# ─────────────────────────────────────────────
# APP METADATA
# ─────────────────────────────────────────────

APP_TITLE = "MediCare — Hospital Management System"


# ─────────────────────────────────────────────
# COLOR PALETTE  (light, modern, accessible)
# ─────────────────────────────────────────────

SIDEBAR_COLOR = "#1e3a8a"      # deep navy sidebar
TOPBAR_COLOR  = "#1e40af"      # slightly brighter top bar
CONTENT_BG    = "#f8fafc"      # very light content background
CARD_BG       = "#ffffff"      # pure white cards
INPUT_BG      = "#f8fafc"      # subtle grey-blue input bg
BORDER_COLOR  = "#e2e8f0"      # subtle dividers
TEXT_DARK     = "#0f172a"      # near-black text
TEXT_LIGHT    = "#64748b"      # muted secondary text
SIDEBAR_TEXT  = "#e0e7ff"      # light-blue sidebar labels

# Accent colors
THEME_COLOR   = "#2563eb"      # primary blue
SUCCESS_COLOR = "#16a34a"      # green
DANGER_COLOR  = "#dc2626"      # red
WARNING_COLOR = "#d97706"      # amber
ACCENT_COLOR  = "#7c3aed"      # purple
HOVER_COLOR   = "#1d4ed8"      # darker blue on hover


# ─────────────────────────────────────────────
# TYPOGRAPHY
# ─────────────────────────────────────────────

FONT_HEADING    = ("Helvetica", 18, "bold")
FONT_SUBHEADING = ("Helvetica", 12, "bold")
FONT_NORMAL     = ("Helvetica", 10)
FONT_SMALL      = ("Helvetica", 9)
FONT_BUTTON     = ("Helvetica", 10, "bold")


# ─────────────────────────────────────────────
# HOSPITAL DATA CONSTANTS
# ─────────────────────────────────────────────

WARDS     = ["General", "ICU", "Private"]
BED_COUNT = {"General": 30, "ICU": 12, "Private": 18}   # realistic sized hospital

SPECIALIZATIONS = [
    "Cardiology", "Orthopedics", "ENT", "Neurology", "Dermatology",
    "Gynecology", "Pediatrics", "Ophthalmology", "General Surgery",
    "Psychiatry", "Urology", "Oncology",
]

BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
GENDERS      = ["Male", "Female", "Other"]

TIME_SLOTS = [
    "09:00 AM", "09:30 AM", "10:00 AM", "10:30 AM", "11:00 AM",
    "11:30 AM", "12:00 PM", "12:30 PM", "02:00 PM", "02:30 PM",
    "03:00 PM", "03:30 PM", "04:00 PM", "04:30 PM", "05:00 PM",
]

WARD_DAILY_RATES = {"General": 500, "ICU": 3000, "Private": 1500}
