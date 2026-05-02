"""
One-time database seeder for MediCare.

Populates an empty MongoDB database with:
    1. DEFAULT DATA — needed by the app to be usable at all:
         • 1 Admin     (admin / admin123)
         • 1 Receptionist (reception / reception123)
         • 24 Doctors  (2 per specialization, password: doctor123)
         • 60 Beds     (across General / ICU / Private wards)
    2. DEMO DATA — optional realistic data for marking/viva demos:
         • 12 patients  (varied ages, genders, blood groups)
         • 18 appointments (past/today/future, mixed statuses)
         • 5 admissions (3 active + 2 discharged)
         • 4 prescriptions (linked to completed appointments)
         • Auto-bills for every appointment and admission

USAGE
-----
    python seed_demo_data.py                # seeds defaults + demo data
    python seed_demo_data.py --defaults     # seeds only defaults, no demo

SAFETY
------
    • Idempotent — writes a marker doc to the `_demo_seed` collection
      and bails out if it's already been run.
    • Refuses to populate demo data if the `patients` collection is
      non-empty (so it won't clobber real data). Defaults are still
      topped up idempotently.

RE-RUN FROM SCRATCH
-------------------
    1. Drop the `hospital_db` database in Mongo
    2. Run:  python seed_demo_data.py
    3. Run:  python main.py
"""

import argparse
import datetime
import random
import sys

import db
from config import BED_COUNT


# ══════════════════════════════════════════════════════════════════════
#  1. DEFAULT SEEDERS
#     (admin + receptionist + beds + doctors)
#     Previously lived in db.py; moved here so db.py can stay focused
#     on data access only.
# ══════════════════════════════════════════════════════════════════════

def _seed_default_admin(database):
    if database["users"].find_one({"username": "admin"}) is None:
        database["users"].insert_one({
            "username":   "admin",
            "password":   "admin123",
            "role":       "Admin",
            "name":       "System Administrator",
            "created_at": datetime.datetime.now(),
        })
        print("    + admin         / admin123")
        return True
    return False


def _seed_default_receptionist(database):
    if database["users"].find_one({"username": "reception"}) is None:
        database["users"].insert_one({
            "username":   "reception",
            "password":   "reception123",
            "role":       "Receptionist",
            "name":       "Front Desk",
            "created_at": datetime.datetime.now(),
        })
        print("    + reception     / reception123")
        return True
    return False


def _seed_beds(database):
    if database["beds"].count_documents({}) == 0:
        beds = []
        for ward, total in BED_COUNT.items():
            for i in range(1, total + 1):
                beds.append({
                    "bed_number":  f"{ward[0]}-{str(i).zfill(3)}",
                    "ward":        ward,
                    "status":      "Available",
                    "patient_id":  None,
                    "assigned_at": None,
                })
        database["beds"].insert_many(beds)
        print(f"    + {sum(BED_COUNT.values())} beds across "
              f"{len(BED_COUNT)} wards ({', '.join(BED_COUNT.keys())})")
        return True
    return False


# Compact doctor roster — 2 doctors per specialization (24 total).
# Format: (name, specialization, qualification, experience, fee,
#          contact, available_days, username)
_DOCTOR_ROSTER = [
    ("Rajesh Sharma",    "Cardiology",      "MBBS, MD, DM (Cardiology)",  15, 600, "9810001001", ["Monday","Wednesday","Friday"],    "rsharma"),
    ("Priya Mehta",      "Cardiology",      "MBBS, MD (Cardiology)",      10, 650, "9810001002", ["Tuesday","Thursday","Saturday"],  "pmehta"),
    ("Suresh Gupta",     "Orthopedics",     "MBBS, MS (Orthopaedics)",    14, 500, "9810002001", ["Monday","Wednesday","Friday"],    "sgupta"),
    ("Anita Singh",      "Orthopedics",     "MBBS, MS (Orthopaedics)",     9, 450, "9810002002", ["Tuesday","Thursday","Saturday"],  "asingh"),
    ("Ramesh Nair",      "ENT",             "MBBS, MS (ENT)",             10, 400, "9810003001", ["Monday","Wednesday","Friday"],    "rnair"),
    ("Sunita Pillai",    "ENT",             "MBBS, MS (ENT)",              8, 380, "9810003002", ["Tuesday","Thursday","Saturday"],  "spillai"),
    ("Harish Chandra",   "Neurology",       "MBBS, MD, DM (Neurology)",   16, 700, "9810004001", ["Monday","Wednesday","Friday"],    "hchandra"),
    ("Meena Krishnan",   "Neurology",       "MBBS, MD, DM (Neurology)",   11, 680, "9810004002", ["Tuesday","Thursday","Saturday"],  "mkrishnan"),
    ("Pooja Agarwal",    "Dermatology",     "MBBS, MD (Dermatology)",      7, 450, "9810005001", ["Monday","Wednesday","Friday"],    "pagarwal"),
    ("Kiran Shah",       "Dermatology",     "MBBS, DVD, MD (Dermatology)",10, 420, "9810005002", ["Tuesday","Thursday","Saturday"],  "kshah"),
    ("Sushma Kapoor",    "Gynecology",      "MBBS, MS (Gynecology)",      14, 500, "9810006001", ["Monday","Wednesday","Friday"],    "skapoor"),
    ("Nisha Bhatt",      "Gynecology",      "MBBS, MD (Obs & Gynae)",     10, 480, "9810006002", ["Tuesday","Thursday","Saturday"],  "nbhatt"),
    ("Manoj Bajpai",     "Pediatrics",      "MBBS, MD (Pediatrics)",      10, 400, "9810007001", ["Monday","Wednesday","Friday"],    "mbajpai"),
    ("Smita Dixit",      "Pediatrics",      "MBBS, DCH, MD (Pediatrics)",  8, 380, "9810007002", ["Tuesday","Thursday","Saturday"],  "sdixit"),
    ("Prakash Dubey",    "Ophthalmology",   "MBBS, MS (Ophthalmology)",   12, 500, "9810008001", ["Monday","Wednesday","Friday"],    "pdubey"),
    ("Ananya Bhatia",    "Ophthalmology",   "MBBS, DO, MS (Ophthalmology)", 9, 480, "9810008002", ["Tuesday","Thursday","Saturday"], "abhatia"),
    ("Anil Srivastava",  "General Surgery", "MBBS, MS (General Surgery)", 15, 600, "9810009001", ["Monday","Wednesday","Friday"],    "asrivastava"),
    ("Kaveri Nambiar",   "General Surgery", "MBBS, MS (General Surgery)", 11, 580, "9810009002", ["Tuesday","Thursday","Saturday"],  "knambiar"),
    ("Manish Oberoi",    "Psychiatry",      "MBBS, MD (Psychiatry)",      10, 550, "9810010001", ["Monday","Wednesday","Friday"],    "moberoi"),
    ("Yamini Sethi",     "Psychiatry",      "MBBS, MD (Psychiatry)",       8, 500, "9810010002", ["Tuesday","Thursday","Saturday"],  "ysethi"),
    ("Girija Prasad",    "Urology",         "MBBS, MS, MCh (Urology)",    12, 500, "9810011001", ["Monday","Wednesday","Friday"],    "gprasad"),
    ("Tushar Naik",      "Urology",         "MBBS, MS (Urology)",          9, 480, "9810011002", ["Tuesday","Thursday","Saturday"],  "tnaik"),
    ("Vivek Tandon",     "Oncology",        "MBBS, MD, DM (Oncology)",    15, 750, "9810012001", ["Monday","Wednesday","Friday"],    "vtandon"),
    ("Shikha Sinha",     "Oncology",        "MBBS, MD (Oncology)",        12, 700, "9810012002", ["Tuesday","Thursday","Saturday"],  "ssinha"),
]


def _seed_doctors(database):
    if database["doctors"].count_documents({}) > 0:
        return False

    count = 0
    for (name, spec, qual, exp, fee, contact, days, username) in _DOCTOR_ROSTER:
        if database["users"].find_one({"username": username}):
            continue
        doctor_id = db.generate_id("DOC", "doctor")
        database["doctors"].insert_one({
            "doctor_id":        doctor_id,
            "name":             name,
            "specialization":   spec,
            "qualification":    qual,
            "experience":       exp,
            "consultation_fee": fee,
            "contact":          contact,
            "available_days":   days,
            "username":         username,
            "created_at":       datetime.datetime.now(),
        })
        database["users"].insert_one({
            "username":   username,
            "password":   "doctor123",
            "role":       "Doctor",
            "name":       name,
            "doctor_id":  doctor_id,
            "created_at": datetime.datetime.now(),
        })
        count += 1

    if count > 0:
        specs = len(set(d[1] for d in _DOCTOR_ROSTER))
        print(f"    + {count} doctors across {specs} specializations "
              f"(all password: doctor123)")
        return True
    return False


def seed_defaults(database):
    """Seed the four default collections. Idempotent — skips if already present."""
    print("\n▸ Seeding default users, doctors, and beds...")

    any_created = False
    any_created |= _seed_default_admin(database)
    any_created |= _seed_default_receptionist(database)
    any_created |= _seed_beds(database)
    any_created |= _seed_doctors(database)

    if not any_created:
        print("    (everything already present — nothing to do)")
    print("[OK] Defaults ready.")


# ══════════════════════════════════════════════════════════════════════
#  2. DEMO DATA
# ══════════════════════════════════════════════════════════════════════

# Varied mix: ages 2–74, multiple genders, multiple blood groups,
# realistic Indian names, valid 10-digit Indian mobile numbers (6-9 prefix).
PATIENTS = [
    {"name": "Arjun Verma",      "age": 34, "gender": "Male",   "blood_group": "B+",
     "contact": "9820011001", "emergency_contact": "9820011002",
     "address": "A-12, Rajouri Garden, New Delhi",
     "aadhar": "4321 5678 9012",
     "medical_history": {"allergies": "Penicillin", "past_diseases": "Hypertension", "surgeries": "None"}},

    {"name": "Priya Iyer",       "age": 28, "gender": "Female", "blood_group": "O+",
     "contact": "9820022001", "emergency_contact": "9820022002",
     "address": "Flat 204, Lotus Residency, Pune",
     "aadhar": "5432 6789 0123",
     "medical_history": {"allergies": "None", "past_diseases": "Asthma", "surgeries": "None"}},

    {"name": "Vikram Desai",     "age": 52, "gender": "Male",   "blood_group": "A+",
     "contact": "9820033001", "emergency_contact": "9820033002",
     "address": "B-301, Satellite Road, Ahmedabad",
     "aadhar": "6543 7890 1234",
     "medical_history": {"allergies": "Dust", "past_diseases": "Type-2 Diabetes", "surgeries": "Appendectomy (2015)"}},

    {"name": "Ananya Reddy",     "age": 19, "gender": "Female", "blood_group": "AB+",
     "contact": "9820044001", "emergency_contact": "9820044002",
     "address": "12-4-87, Banjara Hills, Hyderabad",
     "aadhar": "7654 8901 2345",
     "medical_history": {"allergies": "None", "past_diseases": "None", "surgeries": "None"}},

    {"name": "Rohan Kulkarni",   "age": 41, "gender": "Male",   "blood_group": "O-",
     "contact": "9820055001", "emergency_contact": "9820055002",
     "address": "Flat 7B, Sea Breeze Apts, Mumbai",
     "aadhar": "8765 9012 3456",
     "medical_history": {"allergies": "Sulfa drugs", "past_diseases": "Migraine", "surgeries": "None"}},

    {"name": "Lakshmi Menon",    "age": 63, "gender": "Female", "blood_group": "B-",
     "contact": "9820066001", "emergency_contact": "9820066002",
     "address": "Thrikkakara, Kochi, Kerala",
     "aadhar": "9876 0123 4567",
     "medical_history": {"allergies": "None", "past_diseases": "Arthritis, High BP", "surgeries": "Knee replacement (2022)"}},

    {"name": "Karan Malhotra",   "age": 7,  "gender": "Male",   "blood_group": "A-",
     "contact": "9820077001", "emergency_contact": "9820077002",
     "address": "House 45, Sector 15, Chandigarh",
     "aadhar": "1234 5678 9013",
     "medical_history": {"allergies": "Peanuts", "past_diseases": "None", "surgeries": "None"}},

    {"name": "Deepika Nair",     "age": 31, "gender": "Female", "blood_group": "A+",
     "contact": "9820088001", "emergency_contact": "9820088002",
     "address": "Indiranagar 2nd Stage, Bangalore",
     "aadhar": "2345 6789 0124",
     "medical_history": {"allergies": "None", "past_diseases": "PCOS", "surgeries": "None"}},

    {"name": "Siddharth Rao",    "age": 45, "gender": "Male",   "blood_group": "B+",
     "contact": "9820099001", "emergency_contact": "9820099002",
     "address": "T. Nagar, Chennai",
     "aadhar": "3456 7890 1235",
     "medical_history": {"allergies": "Shellfish", "past_diseases": "Cholesterol", "surgeries": "None"}},

    {"name": "Meera Joshi",      "age": 74, "gender": "Female", "blood_group": "O+",
     "contact": "9820110001", "emergency_contact": "9820110002",
     "address": "Civil Lines, Jaipur",
     "aadhar": "4567 8901 2346",
     "medical_history": {"allergies": "None", "past_diseases": "Diabetes, Heart disease", "surgeries": "Cataract (2021)"}},

    {"name": "Aditya Chauhan",   "age": 24, "gender": "Male",   "blood_group": "AB-",
     "contact": "9820121001", "emergency_contact": "9820121002",
     "address": "Gomti Nagar, Lucknow",
     "aadhar": "5678 9012 3457",
     "medical_history": {"allergies": "None", "past_diseases": "None", "surgeries": "Wisdom teeth (2023)"}},

    {"name": "Shruti Bansal",    "age": 2,  "gender": "Female", "blood_group": "O+",
     "contact": "9820132001", "emergency_contact": "9820132002",
     "address": "Model Town, Ludhiana",
     "aadhar": "6789 0123 4568",
     "medical_history": {"allergies": "None", "past_diseases": "None", "surgeries": "None"}},
]


# Time slots known to exist in config.TIME_SLOTS
SAFE_TIME_SLOTS = [
    "09:00 AM", "09:30 AM", "10:00 AM", "10:30 AM", "11:00 AM",
    "11:30 AM", "12:00 PM", "02:00 PM", "02:30 PM", "03:00 PM",
    "03:30 PM", "04:00 PM", "04:30 PM",
]


def _pick_doctor_on_day(doctors, day_name):
    """Return the first doctor whose available_days includes day_name."""
    candidates = [d for d in doctors if day_name in d.get("available_days", [])]
    return random.choice(candidates) if candidates else None


def _date_offset(days):
    """Return (date_str, weekday_name) for today + days."""
    dt = datetime.date.today() + datetime.timedelta(days=days)
    return dt.strftime("%Y-%m-%d"), dt.strftime("%A")


def seed_demo_data(database):
    """Seed realistic demo data on top of the defaults."""
    random.seed(42)   # reproducible seed order

    # Idempotency guard — already seeded?
    marker = database["_demo_seed"].find_one({"_id": "demo_v1"})
    if marker is not None:
        print(f"\n[SKIP] Demo data already seeded on {marker.get('seeded_at')}.")
        print("       To re-seed: drop the database and run again.")
        return

    # Safety guard — refuse to run if real patient data exists
    existing_patients = database["patients"].count_documents({})
    if existing_patients > 0:
        print(f"\n[SKIP] Database already has {existing_patients} patient(s).")
        print("       Demo data is only seeded into an empty patients")
        print("       collection to avoid clobbering real data.")
        return

    doctors = db.get_all_doctors()
    if not doctors:
        print("\n[FATAL] No doctors found. Default seed must run first.")
        sys.exit(1)
    print(f"[OK] Found {len(doctors)} doctors to assign demo appointments to.")

    # ── A. PATIENTS ────────────────────────────────────────────────
    print("\n▸ Seeding patients...")
    patient_ids = []
    for p in PATIENTS:
        profile = dict(p)
        ok, msg, pid = db.register_patient_by_receptionist(
            profile_data=profile,
            password="patient123",
            registered_by="Demo Seeder",
        )
        if ok:
            patient_ids.append(pid)
            print(f"    + {pid}  {p['name']:22s}  ({p['age']}/{p['gender'][0]})")
        else:
            print(f"    ! skipped {p['name']}: {msg}")

    print(f"[OK] {len(patient_ids)} patients created. (All passwords: patient123)")

    # ── B. APPOINTMENTS (past/today/future, mixed statuses) ───────
    print("\n▸ Seeding appointments + auto-bills...")
    appointment_plan = [
        (0,  -14, "Completed"),
        (1,  -10, "Completed"),
        (2,   -7, "Completed"),
        (3,   -5, "Completed"),
        (4,   -3, "Completed"),
        (5,   -2, "Cancelled"),
        (6,    0, "Booked"),        # today
        (7,    0, "Booked"),        # today
        (8,    1, "Booked"),
        (9,    2, "Booked"),
        (10,   3, "Booked"),
        (11,   4, "Booked"),
        (0,    5, "Booked"),
        (2,    7, "Booked"),
        (4,    8, "Booked"),
        (1,  -20, "Completed"),
        (3,   -1, "Cancelled"),
        (8,   10, "Booked"),
    ]

    created_appts = []
    used_slots = set()
    used_patient_day = set()

    for (pidx, offset, status) in appointment_plan:
        if pidx >= len(patient_ids):
            continue
        pid = patient_ids[pidx]
        patient = db.get_patient_by_id(pid)

        date_str, day_name = _date_offset(offset)
        doctor = _pick_doctor_on_day(doctors, day_name)
        if not doctor:
            continue

        slot = None
        for s in random.sample(SAFE_TIME_SLOTS, len(SAFE_TIME_SLOTS)):
            key_slot    = (doctor["doctor_id"], date_str, s)
            key_dup_day = (pid, doctor["doctor_id"], date_str)
            if key_slot not in used_slots and key_dup_day not in used_patient_day:
                slot = s
                used_slots.add(key_slot)
                used_patient_day.add(key_dup_day)
                break
        if slot is None:
            continue

        apt_data = {
            "patient_id":     pid,
            "doctor_id":      doctor["doctor_id"],
            "specialization": doctor["specialization"],
            "date":           date_str,
            "time_slot":      slot,
            "booked_by":      "Demo Seeder",
        }
        apt_id = db.book_appointment(apt_data)

        if status != "Booked":
            db.update_appointment_status(apt_id, status)

        fee = float(doctor.get("consultation_fee", 0))
        bill_id = db.create_bill({
            "patient_id":       pid,
            "patient_name":     patient.get("name", ""),
            "consultation_fee": fee,
            "bed_charges":      0, "misc_charges":  0,
            "discount_type":    "%", "discount_value": 0,
            "discount_amount":  0, "total_amount":   fee,
            "admission_id":     "", "ward": "", "days_stayed": 0,
            "appointment_id":   apt_id,
            "billed_by":        "Auto (Appointment)",
        })
        if status == "Completed":
            db.update_bill_status(bill_id, "Paid")

        created_appts.append((
            {**apt_data, "appointment_id": apt_id, "status": status},
            doctor, patient,
        ))
        print(f"    + {apt_id}  {patient['name']:20s} -> Dr. {doctor['name']:18s}"
              f"  {date_str} {slot}  [{status}]")

    print(f"[OK] {len(created_appts)} appointments created (each with an auto-bill).")

    # ── C. ADMISSIONS (active + discharged) ────────────────────────
    print("\n▸ Seeding admissions (IPD) + bed charges...")
    admission_plan = [
        (2,  "ICU",     None),   # Vikram Desai — currently admitted
        (5,  "General", None),   # Lakshmi Menon — currently admitted
        (9,  "Private", None),   # Meera Joshi — currently admitted
        (0,  "General", 4),      # Arjun Verma — discharged after 4 days
        (8,  "Private", 2),      # Siddharth Rao — discharged after 2 days
    ]

    admissions_created = 0
    for (pidx, ward, discharge_days) in admission_plan:
        if pidx >= len(patient_ids):
            continue
        pid = patient_ids[pidx]
        patient = db.get_patient_by_id(pid)

        if db.patient_is_admitted(pid):
            continue

        available = db.get_available_beds(ward=ward)
        if not available:
            continue
        bed = available[0]

        adm_data = {
            "patient_id":  pid,
            "ward":        ward,
            "bed_number":  bed["bed_number"],
            "notes":       f"Demo admission — {ward} ward",
            "admitted_by": "Demo Seeder",
        }
        adm_id = db.admit_patient(adm_data)

        from config import WARD_DAILY_RATES
        daily_rate = WARD_DAILY_RATES.get(ward, 0)
        days_stayed = 1 if discharge_days is None else discharge_days
        total = float(daily_rate) * days_stayed

        bill_id = db.create_bill({
            "patient_id":       pid,
            "patient_name":     patient.get("name", ""),
            "consultation_fee": 0,
            "bed_charges":      float(daily_rate) * days_stayed,
            "misc_charges":     0,
            "discount_type":    "%", "discount_value": 0,
            "discount_amount":  0, "total_amount":   total,
            "admission_id":     adm_id, "ward": ward, "days_stayed": days_stayed,
            "billed_by":        "Auto (IPD Admission)",
        })

        if discharge_days is not None:
            db.discharge_patient_ipd(adm_id, pid, bed["bed_number"])
            db.update_bill_status(bill_id, "Paid")
            tag = f"discharged ({discharge_days}d)"
        else:
            tag = "ACTIVE"

        admissions_created += 1
        print(f"    + {adm_id}  {patient['name']:20s}  {ward:8s} {bed['bed_number']}  "
              f"[{tag}]")

    print(f"[OK] {admissions_created} admissions created.")

    # ── D. PRESCRIPTIONS (linked to completed appointments) ───────
    print("\n▸ Seeding prescriptions...")
    completed = [x for x in created_appts if x[0]["status"] == "Completed"]

    rx_templates = [
        {"diagnosis": "Seasonal viral fever with body ache",
         "medicines": [
             {"name": "Paracetamol 650mg", "dosage": "1 tab",  "frequency": "TID", "duration": "5 days"},
             {"name": "Cetirizine 10mg",   "dosage": "1 tab",  "frequency": "OD",  "duration": "5 days"},
         ],
         "notes": "Plenty of fluids, rest for 3 days. Return if fever persists beyond 5 days."},

        {"diagnosis": "Hypertension — moderate, newly diagnosed",
         "medicines": [
             {"name": "Amlodipine 5mg", "dosage": "1 tab", "frequency": "OD",  "duration": "30 days"},
             {"name": "Telmisartan 40mg","dosage": "1 tab","frequency": "OD",  "duration": "30 days"},
         ],
         "notes": "Low-salt diet, daily 30-min walk. BP recheck in 2 weeks."},

        {"diagnosis": "Acute gastritis",
         "medicines": [
             {"name": "Pantoprazole 40mg", "dosage": "1 tab", "frequency": "OD (before breakfast)", "duration": "14 days"},
             {"name": "Domperidone 10mg",  "dosage": "1 tab", "frequency": "TID before meals",      "duration": "7 days"},
         ],
         "notes": "Avoid spicy, oily food and caffeine for 2 weeks."},

        {"diagnosis": "Mild asthma exacerbation",
         "medicines": [
             {"name": "Salbutamol inhaler", "dosage": "2 puffs", "frequency": "SOS / QID",   "duration": "As needed"},
             {"name": "Montelukast 10mg",   "dosage": "1 tab",   "frequency": "OD at night",  "duration": "30 days"},
         ],
         "notes": "Avoid cold exposure. Carry inhaler at all times. Review in 4 weeks."},
    ]

    rx_count = 0
    for (apt, doctor, patient), tmpl in zip(completed, rx_templates):
        rx_data = {
            "patient_id":     apt["patient_id"],
            "patient_name":   patient.get("name", ""),
            "doctor_id":      doctor["doctor_id"],
            "doctor_name":    doctor["name"],
            "appointment_id": apt["appointment_id"],
            "specialization": apt["specialization"],
            "diagnosis":      tmpl["diagnosis"],
            "medicines":      tmpl["medicines"],
            "notes":          tmpl["notes"],
        }
        rx_id = db.create_prescription(rx_data)
        rx_count += 1
        print(f"    + {rx_id}  {patient['name']:20s}  ({tmpl['diagnosis'][:35]}...)")

    print(f"[OK] {rx_count} prescriptions created.")

    # ── E. Audit log entry so the activity screen isn't blank ─────

    # ── F. Marker so this never runs twice ────────────────────────
    database["_demo_seed"].insert_one({
        "_id":           "demo_v1",
        "seeded_at":     datetime.datetime.now(),
        "patients":      len(patient_ids),
        "appointments":  len(created_appts),
        "admissions":    admissions_created,
        "prescriptions": rx_count,
    })

    print(f"\n  Demo patients   : {len(patient_ids)}")
    print(f"  Appointments    : {len(created_appts)}  (mixed Completed/Booked/Cancelled)")
    print(f"  Admissions      : {admissions_created}  (3 active + 2 discharged)")
    print(f"  Prescriptions   : {rx_count}")
    print(f"  Bills           : auto-created for each appointment & admission")


# ══════════════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="Seed MediCare database.")
    parser.add_argument(
        "--defaults", action="store_true",
        help="Only seed default users/doctors/beds — skip demo patients/appointments.",
    )
    args = parser.parse_args()

    print("\n" + "═" * 60)
    print("  MediCare — Database Seeder")
    print("═" * 60)

    if not db.connect():
        print("\n[FATAL] Could not connect to MongoDB. Is it running?")
        sys.exit(1)

    database = db.get_db()

    # Step 1 — always seed defaults (idempotent)
    seed_defaults(database)

    # Step 2 — optionally seed demo data
    if not args.defaults:
        seed_demo_data(database)
    else:
        print("\n[SKIP] --defaults flag set, skipping demo data.")

    print("\n" + "═" * 60)
    print("  DONE")
    print("═" * 60)
    print("  Login credentials:")
    print("    Admin         : admin        / admin123")
    print("    Receptionist  : reception    / reception123")
    print("    Doctor        : rsharma      / doctor123   (any from roster)")
    if not args.defaults:
        print("    Patient       : 9820011001   / patient123  (any contact from demo)")
    print("\n  Next step:  python main.py")
    print("═" * 60 + "\n")


if __name__ == "__main__":
    main()
