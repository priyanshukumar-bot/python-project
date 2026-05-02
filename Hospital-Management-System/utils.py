"""
Utility module — pandas for exports, NumPy for statistics,
plus small helpers used by the billing module.
"""

import os
import datetime
import numpy as np
import pandas as pd


# ─────────────────────────────────────────────
# FILE / PATH HELPERS
# ─────────────────────────────────────────────

def ensure_export_dir():
    os.makedirs("data/exports", exist_ok=True)


# ─────────────────────────────────────────────
# BILLING HELPERS  (used by gui/billing.py)
# ─────────────────────────────────────────────

def calculate_bill_total(consultation_fee, bed_charges, misc_charges):
    """Sum the three bill components. Returns 0 if any input is invalid."""
    try:
        return round(float(consultation_fee) + float(bed_charges) + float(misc_charges), 2)
    except (TypeError, ValueError):
        return 0.0


def calculate_bed_charges(daily_rate, days):
    """Daily rate × number of days (minimum 1 day)."""
    try:
        d = max(int(days), 1)
        return round(float(daily_rate) * d, 2)
    except (TypeError, ValueError):
        return 0.0


def apply_discount(subtotal, discount_type, discount_value):
    """
    Apply a percentage or flat discount to a subtotal.
    discount_type: "%" or anything else (flat).
    Returns (discount_amount, final_total).
    """
    try:
        subtotal = float(subtotal)
        value    = float(discount_value or 0)
    except (TypeError, ValueError):
        return 0.0, float(subtotal or 0)

    if value <= 0:
        return 0.0, round(subtotal, 2)

    if discount_type == "%":
        value = min(value, 100)   # cap at 100%
        disc  = subtotal * value / 100
    else:
        disc  = min(value, subtotal)   # flat discount, cannot exceed subtotal

    return round(disc, 2), round(subtotal - disc, 2)


def format_currency(amount):
    """Indian-rupee-formatted string, e.g. ₹12,340."""
    try:
        return f"₹{float(amount):,.0f}"
    except (TypeError, ValueError):
        return "₹0"


# ─────────────────────────────────────────────
# ANALYTICS — uses NumPy for real statistics
# ─────────────────────────────────────────────

def _ages_array(patients):
    """Return a NumPy array of valid patient ages."""
    ages = []
    for p in patients:
        a = p.get("age")
        try:
            ai = int(a)
            if 0 < ai <= 120:
                ages.append(ai)
        except (TypeError, ValueError):
            continue
    return np.array(ages, dtype=float) if ages else np.array([], dtype=float)


def _amounts_array(bills):
    """Return a NumPy array of valid bill total amounts."""
    vals = []
    for b in bills:
        try:
            v = float(b.get("total_amount", 0))
            if v >= 0:
                vals.append(v)
        except (TypeError, ValueError):
            continue
    return np.array(vals, dtype=float) if vals else np.array([], dtype=float)


def calculate_average_age(patients):
    arr = _ages_array(patients)
    return round(float(np.mean(arr)), 1) if arr.size else 0.0


def age_statistics(patients):
    """
    Returns a dict: count, mean, median, std, min, max, p25, p75.
    Demonstrates NumPy usage in the analytics dashboard.
    """
    arr = _ages_array(patients)
    if not arr.size:
        return {"count": 0, "mean": 0, "median": 0, "std": 0,
                "min": 0, "max": 0, "p25": 0, "p75": 0}
    return {
        "count":  int(arr.size),
        "mean":   round(float(np.mean(arr)), 1),
        "median": round(float(np.median(arr)), 1),
        "std":    round(float(np.std(arr)), 1),
        "min":    int(np.min(arr)),
        "max":    int(np.max(arr)),
        "p25":    round(float(np.percentile(arr, 25)), 1),
        "p75":    round(float(np.percentile(arr, 75)), 1),
    }


def age_histogram(patients, bins=None):
    """
    Build an age histogram using np.histogram.
    Returns (bin_labels, counts) — suitable for matplotlib bar charts.
    """
    arr = _ages_array(patients)
    if bins is None:
        bins = [0, 12, 18, 30, 45, 60, 75, 120]
    if not arr.size:
        labels = ["0-12", "13-17", "18-29", "30-44", "45-59", "60-74", "75+"]
        return labels, [0] * len(labels)

    counts, edges = np.histogram(arr, bins=bins)
    labels = []
    for i in range(len(edges) - 1):
        lo, hi = int(edges[i]), int(edges[i + 1])
        if i == len(edges) - 2:
            labels.append(f"{lo}+")
        else:
            labels.append(f"{lo}-{hi - 1}")
    return labels, counts.tolist()


def calculate_average_bill(bills):
    arr = _amounts_array(bills)
    return round(float(np.mean(arr)), 2) if arr.size else 0.0


def bill_statistics(bills):
    """NumPy-powered revenue statistics."""
    arr = _amounts_array(bills)
    if not arr.size:
        return {"count": 0, "total": 0, "mean": 0, "median": 0,
                "std": 0, "min": 0, "max": 0}
    return {
        "count":  int(arr.size),
        "total":  round(float(np.sum(arr)), 2),
        "mean":   round(float(np.mean(arr)), 2),
        "median": round(float(np.median(arr)), 2),
        "std":    round(float(np.std(arr)), 2),
        "min":    round(float(np.min(arr)), 2),
        "max":    round(float(np.max(arr)), 2),
    }


def calculate_appointment_completion_rate(appointments):
    if not appointments:
        return 0.0
    statuses = np.array([a.get("status", "Booked") for a in appointments])
    completion = float(np.mean(statuses == "Completed")) * 100
    return round(completion, 1)


def get_department_counts(appointments):
    counts = {}
    for a in appointments:
        dept = a.get("specialization", "Unknown")
        counts[dept] = counts.get(dept, 0) + 1
    return counts


def get_status_counts(appointments):
    counts = {}
    for a in appointments:
        s = a.get("status", "Booked")
        counts[s] = counts.get(s, 0) + 1
    return counts


def get_payment_status_counts(bills):
    """Count bills by payment status (Paid, Pending).  Used by the pie chart."""
    counts = {}
    for b in bills:
        s = b.get("payment_status", "Pending")
        counts[s] = counts.get(s, 0) + 1
    return counts


def get_bed_occupancy(beds):
    total    = len(beds)
    occupied = sum(1 for b in beds if b.get("status") == "Occupied")
    return {"total": total, "occupied": occupied, "available": total - occupied}


# ─────────────────────────────────────────────
# CSV EXPORT  (pandas-backed)
# ─────────────────────────────────────────────

def _export_to_csv(records, entity, filepath=None):
    """Single internal helper for all CSV exports."""
    ensure_export_dir()
    if not filepath:
        ts       = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = f"data/exports/{entity}_{ts}.csv"
    df = pd.DataFrame(records or [])
    df = df.drop(columns=["_id"], errors="ignore")
    df.to_csv(filepath, index=False)
    return filepath


def export_patients_to_csv(patients, filepath=None):
    return _export_to_csv(patients, "patients", filepath)


def export_appointments_to_csv(appointments, filepath=None):
    return _export_to_csv(appointments, "appointments", filepath)


def export_bills_to_csv(bills, filepath=None):
    return _export_to_csv(bills, "bills", filepath)
