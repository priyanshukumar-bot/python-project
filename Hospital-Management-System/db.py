"""
Database layer — MongoDB CRUD operations.

Responsibilities of this module:
    • Connect to MongoDB
    • Keep the `counters` collection in sync with existing IDs
      (so new inserts never collide with old data)
    • All CRUD and helper queries used by the GUI layer

Intentionally NOT here any more:
    • Default data seeding (admin, receptionist, doctors, beds).
      That now lives in seed_demo_data.py, which is run once before
      the app starts. Keeps this module focused on data access only.
"""

from pymongo import MongoClient, ReturnDocument
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from config import MONGO_URI, DB_NAME
import datetime


client = None
db = None


# ─────────────────────────────────────────────
# CONNECTION
# ─────────────────────────────────────────────

def connect():
    global client, db
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        db = client[DB_NAME]
        print(f"[DB] Connected to MongoDB — database: '{DB_NAME}'")
        # Sync the counters collection with any existing data so new
        # inserts don't collide with old IDs.
        _ensure_counters()
        return True
    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        print(f"[DB ERROR] Could not connect to MongoDB: {e}")
        return False


def get_db():
    return db


def is_seeded():
    """
    Returns True if the database already has the minimum data needed
    for the app to be usable (at least one admin user). Used by main.py
    to show a helpful message if the user forgot to run the seeder.
    """
    try:
        return db["users"].find_one({"role": "Admin"}) is not None
    except Exception:
        return False


# ─────────────────────────────────────────────
# ID GENERATION — atomic via counters collection
# ─────────────────────────────────────────────

def _ensure_counters():
    """
    Make sure the counters collection exists AND is in sync with the
    highest existing ID in each collection. Without this, pre-existing
    data from old runs causes duplicate-ID crashes in the UI.
    """
    # (counter_key, collection_name, id_field, prefix_len)
    sync_map = [
        ("patient",      "patients",      "patient_id",      3),   # "PAT" + digits
        ("doctor",       "doctors",       "doctor_id",       3),   # "DOC" + digits
        ("appointment",  "appointments",  "appointment_id",  3),   # "APT" + digits
        ("admission",    "admissions",    "admission_id",    3),   # "ADM" + digits
        ("bill",         "bills",         "bill_id",         4),   # "BILL" + digits
        ("prescription", "prescriptions", "prescription_id", 2),   # "RX" + digits (len=2)
    ]

    for key, coll, id_field, plen in sync_map:
        highest = 0
        for doc in db[coll].find({}, {id_field: 1}):
            raw = doc.get(id_field) or ""
            digits = raw[plen:]   # strip the prefix
            try:
                n = int(digits)
                if n > highest:
                    highest = n
            except ValueError:
                continue

        # Upsert the counter to at least `highest` so next generate_id
        # returns highest+1.
        existing = db["counters"].find_one({"_id": key})
        if existing is None:
            db["counters"].insert_one({"_id": key, "seq": highest})
        elif existing.get("seq", 0) < highest:
            db["counters"].update_one(
                {"_id": key}, {"$set": {"seq": highest}}
            )


def generate_id(prefix, key):
    """
    Atomic auto-increment ID generator.
    prefix: string used in the returned ID (e.g. "PAT")
    key:    counter key (e.g. "patient")
    """
    doc = db["counters"].find_one_and_update(
        {"_id": key},
        {"$inc": {"seq": 1}},
        upsert=True,
        return_document=ReturnDocument.AFTER,
    )
    return f"{prefix}{str(doc['seq']).zfill(4)}"


# ─────────────────────────────────────────────
# LOGIN
# ─────────────────────────────────────────────

def login_staff(username, password):
    """Login for Admin, Doctor, Receptionist."""
    user = db["users"].find_one({
        "username": username,
        "role": {"$in": ["Admin", "Doctor", "Receptionist"]}
    })
    if user and user.get("password", "") == password:
        return user
    return None


def login_patient(contact, password):
    """Login for Patient — uses contact number + password."""
    user = db["users"].find_one({"contact": contact, "role": "Patient"})
    if user and user.get("password", "") == password:
        return user
    return None


def change_password(user_doc_id, new_password):
    """Update a user's password."""
    db["users"].update_one(
        {"_id": user_doc_id},
        {"$set": {"password": new_password or ""}}
    )


def verify_current_password(user_doc, current_password):
    """Helper used by the Change Password screen."""
    return user_doc.get("password", "") == current_password


# ─────────────────────────────────────────────
# USER HELPERS
# ─────────────────────────────────────────────

def create_user(username, password, role, name, extra=None):
    extra = extra or {}
    if db["users"].find_one({"username": username}):
        return False, "Username already exists."
    user = {
        "username":   username,
        "password":   password or "",
        "role":       role,
        "name":       name,
        "created_at": datetime.datetime.now(),
        **extra,
    }
    db["users"].insert_one(user)
    return True, "User created successfully."


def get_user_by_username(username):
    return db["users"].find_one({"username": username})


def contact_registered(contact):
    return db["users"].find_one({"contact": contact, "role": "Patient"}) is not None


# ─────────────────────────────────────────────
# PATIENT REGISTRATION
# ─────────────────────────────────────────────

def register_patient_self(profile_data, password):
    """Patient self-registers. Returns (success, message, patient_id)."""
    contact = profile_data.get("contact", "")
    if contact_registered(contact):
        return False, "This contact number is already registered.\nPlease login instead.", None

    patient_id = generate_id("PAT", "patient")
    patient_doc = {
        **profile_data,
        "patient_id":    patient_id,
        "status":        "OPD",
        "registered_by": "self",
        "registered_at": datetime.datetime.now(),
    }
    db["patients"].insert_one(patient_doc)

    db["users"].insert_one({
        "contact":       contact,
        "password":      password or "",
        "role":          "Patient",
        "name":          profile_data.get("name", ""),
        "patient_id":    patient_id,
        "registered_by": "self",
        "created_at":    datetime.datetime.now(),
    })
    print(f"[DB] Patient self-registered — ID: {patient_id} | Contact: {contact}")
    return True, f"Registration successful!\nYour Patient ID: {patient_id}\n\nLogin using your contact number and password.", patient_id


def register_patient_by_receptionist(profile_data, password, registered_by="Receptionist"):
    contact = profile_data.get("contact", "")
    if contact_registered(contact):
        return False, f"A patient with contact {contact} already exists.", None

    patient_id = generate_id("PAT", "patient")
    patient_doc = {
        **profile_data,
        "patient_id":    patient_id,
        "status":        "OPD",
        "registered_by": registered_by,
        "registered_at": datetime.datetime.now(),
    }
    db["patients"].insert_one(patient_doc)

    db["users"].insert_one({
        "contact":       contact,
        "password":      password or "",
        "role":          "Patient",
        "name":          profile_data.get("name", ""),
        "patient_id":    patient_id,
        "registered_by": registered_by,
        "created_at":    datetime.datetime.now(),
    })
    print(f"[DB] Patient registered by receptionist — ID: {patient_id}")
    return True, f"Patient registered!\nID: {patient_id}\n\nThey can log in with their contact number and given password.", patient_id


# ─────────────────────────────────────────────
# PATIENT CRUD
# ─────────────────────────────────────────────

def get_all_patients():
    return list(db["patients"].find())


def get_patient_by_id(patient_id):
    return db["patients"].find_one({"patient_id": patient_id})


def get_patient_by_contact(contact):
    return db["patients"].find_one({"contact": contact})


def search_patients(query):
    """Simple case-insensitive search across name / id / contact."""
    q = (query or "").strip().lower()
    if not q:
        return list(db["patients"].find())
    results = []
    for p in db["patients"].find():
        name    = str(p.get("name", "")).lower()
        pid     = str(p.get("patient_id", "")).lower()
        contact = str(p.get("contact", "")).lower()
        if q in name or q in pid or q in contact:
            results.append(p)
    return results


def update_patient(patient_id, data):
    db["patients"].update_one({"patient_id": patient_id}, {"$set": data})


def delete_patient(patient_id):
    patient = get_patient_by_id(patient_id)
    if patient:
        db["users"].delete_one({"patient_id": patient_id, "role": "Patient"})
    db["patients"].delete_one({"patient_id": patient_id})


# ─────────────────────────────────────────────
# DOCTOR CRUD
# ─────────────────────────────────────────────

def add_doctor(data):
    data["doctor_id"]  = generate_id("DOC", "doctor")
    data["created_at"] = datetime.datetime.now()
    pwd = data.pop("password", "doctor123")
    username = data["username"]

    db["doctors"].insert_one(data)
    success, msg = create_user(
        username=username,
        password=pwd,
        role="Doctor",
        name=data["name"],
        extra={"doctor_id": data["doctor_id"]},
    )
    return data["doctor_id"], success, msg


def get_all_doctors():
    return list(db["doctors"].find())


def get_doctor_by_id(doctor_id):
    return db["doctors"].find_one({"doctor_id": doctor_id})


def update_doctor(doctor_id, data):
    db["doctors"].update_one({"doctor_id": doctor_id}, {"$set": data})


def delete_doctor(doctor_id):
    doctor = get_doctor_by_id(doctor_id)
    if doctor and doctor.get("username"):
        db["users"].delete_one({"username": doctor["username"]})
    db["doctors"].delete_one({"doctor_id": doctor_id})


# ─────────────────────────────────────────────
# APPOINTMENTS
# ─────────────────────────────────────────────

def book_appointment(data):
    data["appointment_id"] = generate_id("APT", "appointment")
    data["status"]         = "Booked"
    data["booked_at"]      = datetime.datetime.now()
    db["appointments"].insert_one(data)
    return data["appointment_id"]


def get_all_appointments():
    return list(db["appointments"].find())


def get_appointments_by_patient(patient_id):
    return list(db["appointments"].find({"patient_id": patient_id}))


def get_appointments_by_doctor(doctor_id):
    return list(db["appointments"].find({"doctor_id": doctor_id}))


def get_todays_appointments():
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    return list(db["appointments"].find({"date": today}))


def update_appointment_status(appointment_id, status):
    db["appointments"].update_one(
        {"appointment_id": appointment_id},
        {"$set": {"status": status}}
    )


def delete_appointment(appointment_id):
    db["appointments"].delete_one({"appointment_id": appointment_id})


def check_slot_available(doctor_id, date, time_slot):
    existing = db["appointments"].find_one({
        "doctor_id": doctor_id,
        "date":      date,
        "time_slot": time_slot,
        "status":    {"$nin": ["Cancelled"]}
    })
    return existing is None


def get_booked_slots(doctor_id, date):
    booked = db["appointments"].find({
        "doctor_id": doctor_id,
        "date":      date,
        "status":    {"$nin": ["Cancelled"]}
    })
    return [a["time_slot"] for a in booked]


# ─────────────────────────────────────────────
# IPD / ADMISSIONS
# ─────────────────────────────────────────────

def admit_patient(data):
    data["admission_id"]   = generate_id("ADM", "admission")
    data["admission_date"] = datetime.datetime.now()
    data["discharge_date"] = None
    data["status"]         = "Admitted"
    db["admissions"].insert_one(data)
    update_patient(data["patient_id"], {"status": "Admitted"})
    assign_bed(data["bed_number"], data["patient_id"])
    return data["admission_id"]


def get_all_admissions():
    return list(db["admissions"].find())


def get_active_admissions():
    return list(db["admissions"].find({"status": "Admitted"}))


def get_admission_by_patient(patient_id):
    return db["admissions"].find_one({"patient_id": patient_id, "status": "Admitted"})


def discharge_patient_ipd(admission_id, patient_id, bed_number):
    """Discharges patient, frees bed, updates status."""
    discharge_time = datetime.datetime.now()
    db["admissions"].update_one(
        {"admission_id": admission_id},
        {"$set": {"discharge_date": discharge_time, "status": "Discharged"}}
    )
    update_patient(patient_id, {"status": "Discharged"})
    release_bed(bed_number)


# ─────────────────────────────────────────────
# BEDS
# ─────────────────────────────────────────────

def get_all_beds():
    return list(db["beds"].find())


def get_available_beds(ward=None):
    query = {"status": "Available"}
    if ward:
        query["ward"] = ward
    return list(db["beds"].find(query))


def assign_bed(bed_number, patient_id):
    db["beds"].update_one(
        {"bed_number": bed_number},
        {"$set": {
            "status":      "Occupied",
            "patient_id":  patient_id,
            "assigned_at": datetime.datetime.now(),
        }}
    )


def release_bed(bed_number):
    db["beds"].update_one(
        {"bed_number": bed_number},
        {"$set": {
            "status":      "Available",
            "patient_id":  None,
            "assigned_at": None,
        }}
    )


# ─────────────────────────────────────────────
# BILLING
# ─────────────────────────────────────────────

def create_bill(data):
    data["bill_id"]        = generate_id("BILL", "bill")
    data["created_at"]     = datetime.datetime.now()
    data.setdefault("payment_status", "Pending")
    db["bills"].insert_one(data)
    return data["bill_id"]


def get_all_bills():
    return list(db["bills"].find())


def update_bill_status(bill_id, status):
    db["bills"].update_one(
        {"bill_id": bill_id},
        {"$set": {"payment_status": status}}
    )


def get_bill_by_id(bill_id):
    return db["bills"].find_one({"bill_id": bill_id})


# ─────────────────────────────────────────────
# PRESCRIPTIONS
# ─────────────────────────────────────────────

def create_prescription(data):
    """
    Create a new prescription.
    Expected fields: patient_id, doctor_id, appointment_id (optional),
                     diagnosis, medicines (list of dicts), notes.
    Each medicine: {name, dosage, frequency, duration}
    """
    data["prescription_id"] = generate_id("RX", "prescription")
    data["created_at"]      = datetime.datetime.now()
    db["prescriptions"].insert_one(data)
    return data["prescription_id"]


def get_all_prescriptions():
    return list(db["prescriptions"].find())


def get_prescriptions_by_patient(patient_id):
    return list(db["prescriptions"].find({"patient_id": patient_id}))


def get_prescriptions_by_doctor(doctor_id):
    return list(db["prescriptions"].find({"doctor_id": doctor_id}))


def get_prescription_by_appointment(appointment_id):
    return db["prescriptions"].find_one({"appointment_id": appointment_id})


# ─────────────────────────────────────────────
# VALIDATION / GUARD HELPERS
# Used by the UI to block invalid actions.
# ─────────────────────────────────────────────

def patient_has_appointment_on(patient_id, doctor_id, date):
    """
    Return True if patient already has a non-cancelled appointment with
    this doctor on this date. Prevents double-booking same-day.
    """
    existing = db["appointments"].find_one({
        "patient_id": patient_id,
        "doctor_id":  doctor_id,
        "date":       date,
        "status":     {"$nin": ["Cancelled"]},
    })
    return existing is not None


def patient_can_be_deleted(patient_id):
    """
    A patient can be deleted only if they have no active admission
    and no unpaid bills. Returns (ok, reason).
    """
    adm = db["admissions"].find_one(
        {"patient_id": patient_id, "status": "Admitted"}
    )
    if adm:
        return False, (f"Patient is currently admitted "
                       f"(Admission {adm.get('admission_id')}). "
                       f"Discharge first before deleting.")

    unpaid = db["bills"].count_documents({
        "patient_id":     patient_id,
        "payment_status": "Pending",
    })
    if unpaid:
        return False, (f"Patient has {unpaid} unpaid bill(s). "
                       f"Mark them as Paid first.")

    return True, ""


def doctor_can_be_deleted(doctor_id):
    """
    A doctor can be deleted only if they have no future non-cancelled
    appointments. Returns (ok, reason).
    """
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    future_count = db["appointments"].count_documents({
        "doctor_id": doctor_id,
        "date":      {"$gte": today},
        "status":    {"$nin": ["Cancelled", "Completed"]},
    })
    if future_count:
        return False, (f"Doctor has {future_count} upcoming appointment(s). "
                       f"Cancel or reassign them first.")
    return True, ""


def patient_is_admitted(patient_id):
    """Check if patient has an active admission."""
    return db["admissions"].find_one(
        {"patient_id": patient_id, "status": "Admitted"}
    ) is not None


def appointment_can_be_completed(appointment_id):
    """
    An appointment can only be marked Completed on or after its date.
    Returns (ok, reason).
    """
    apt = db["appointments"].find_one({"appointment_id": appointment_id})
    if not apt:
        return False, "Appointment not found."

    date_str = apt.get("date", "")
    try:
        apt_date = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return True, ""   # malformed date — don't block

    if apt_date > datetime.date.today():
        return False, (f"Appointment is scheduled for {date_str}. "
                       f"You can only mark it complete on or after that date.")
    return True, ""


def appointment_can_be_cancelled(appointment_id, grace_hours=2):
    """
    An appointment can be cancelled only if it's at least `grace_hours`
    in the future. Prevents last-second cancellations.
    Returns (ok, reason).
    """
    apt = db["appointments"].find_one({"appointment_id": appointment_id})
    if not apt:
        return False, "Appointment not found."

    if apt.get("status") in ("Cancelled", "Completed"):
        return False, f"Appointment is already {apt.get('status')}."

    date_str = apt.get("date", "")
    time_str = apt.get("time_slot", "")
    try:
        apt_dt = datetime.datetime.strptime(
            f"{date_str} {time_str}", "%Y-%m-%d %I:%M %p"
        )
    except ValueError:
        return True, ""   # malformed — don't block

    now = datetime.datetime.now()
    delta = apt_dt - now
    if delta.total_seconds() < grace_hours * 3600:
        if delta.total_seconds() < 0:
            return False, ("This appointment is already in the past. "
                           "Ask reception to mark it Completed or No-Show.")
        return False, (f"Appointments can only be cancelled at least "
                       f"{grace_hours} hours in advance.")
    return True, ""


def validate_contact_number(contact):
    """
    Basic contact-number validation.
    Rejects: empty, non-digit, all-same-digit, length < 10, leading 0/1.
    Returns (ok, reason).
    """
    c = (contact or "").replace(" ", "").replace("-", "").replace("+", "")
    if not c.isdigit():
        return False, "Contact must contain only digits (and optional spaces/dashes)."
    if len(c) < 10:
        return False, "Contact must be at least 10 digits long."
    if len(set(c)) == 1:
        return False, "Contact cannot be all the same digit."
    # Indian mobile numbers start with 6-9
    if c[-10] in "012345":
        return False, "Invalid mobile number — Indian mobiles start with 6-9."
    return True, ""

