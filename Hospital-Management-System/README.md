# MediCare — Hospital Management System

A desktop Hospital Management System built in Python using Tkinter
for the GUI, MongoDB for data storage, and pandas / NumPy /
Matplotlib for analytics.

Submitted for **B.Tech CSEG1021 — Python Programming** (Semester 2).

---

## Features

### Role-based access
Four user types, each with their own dashboard:

| Role         | What they can do                                                          |
| ------------ | ------------------------------------------------------------------------- |
| Admin        | Full access — patients, doctors, appointments, IPD, billing, analytics    |
| Doctor       | View today's schedule, all appointments, own patients, edit own profile   |
| Receptionist | Register patients, book appointments, manage IPD admissions, generate bills |
| Patient      | Self-register, view profile, book and view own appointments, view prescriptions |

### Core modules

- **Patient Management** — CRUD with radio-button search (by Name /
  Patient ID / Phone), medical history, status tracking
  (OPD / Admitted / Discharged)
- **Doctor Management** — 24 pre-seeded doctors across 12
  specializations, with radio-button search (by Name / Doctor ID /
  Username), schedules, and consultation fees
- **Appointment Scheduling** — Compact custom date picker,
  real-time slot conflict detection, past-slot filtering, filter
  by date and status
- **IPD & Bed Management** — 60 beds across General / ICU / Private
  wards, active admissions list, admission history, prominent
  discharge flow
- **Billing & Payments** — Auto-generated bills on admission and
  consultation, discounts (percentage or flat), payment status
  tracking (Pending → Paid), CSV export
- **Analytics Dashboard** — Pie charts (Appointment Status, Bills
  Paid vs Pending), bar charts (Appointments by Department, Age
  Histogram), NumPy-powered statistics (mean, median, std,
  percentiles, histograms)
- **Prescriptions** — Doctors write prescriptions with multiple
  medicines; patients and admin can view them

### Data integrity guards

The system blocks invalid operations with clear error messages:

- Cannot delete a patient who is currently admitted or has unpaid
  bills
- Cannot delete a doctor who has upcoming appointments
- Cannot book two appointments with the same doctor on the same day
- Cannot cancel an appointment less than 2 hours before its
  scheduled time
- Cannot mark an appointment Completed if it is in the future
- Contact number must be 10+ digits and follow Indian mobile format
  (starts with 6–9)

---

## Tech Stack

| Requirement       | Used for                                                    |
| ----------------- | ----------------------------------------------------------- |
| Tkinter           | GUI (all screens, the custom date picker widget)            |
| pandas            | CSV exports (patients, appointments, bills)                 |
| NumPy             | Statistics — mean, median, std, percentiles, histograms     |
| Matplotlib        | Pie, bar, histogram charts embedded via `FigureCanvasTkAgg` |
| MongoDB (pymongo) | All CRUD operations — 7 collections                         |

---

## Installation

### 1. Extract the project folder
```
cd Hospital-Management-System
```

### 2. Create a virtual environment (recommended)
```
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux / macOS
```

### 3. Install dependencies
```
pip install -r requirements.txt
```

### 4. Start MongoDB
Make sure MongoDB is running on `mongodb://localhost:27017/`.
If your Mongo URI is different, change `MONGO_URI` in `config.py`.

### 5. Seed the database (one-time)
```
python seed_demo_data.py
```
This creates the default admin, receptionist, 24 doctors, 60 beds,
and a set of demo patients / appointments / admissions /
prescriptions for the demo.

Add `--defaults` if you only want the bare-minimum defaults without
demo data:
```
python seed_demo_data.py --defaults
```
The seeder is safe to re-run — it writes a marker in the
`_demo_seed` collection and will not clobber an existing populated
database.

### 6. Run the app
```
python main.py
```

---

## Default Login Credentials

| Role         | Username / Contact                             | Password       |
| ------------ | ---------------------------------------------- | -------------- |
| Admin        | `admin`                                        | `admin123`     |
| Receptionist | `reception`                                    | `reception123` |
| Doctor       | any doctor username (e.g. `rsharma`, `pmehta`) | `doctor123`    |
| Patient      | Self-register from the login screen            | —              |

---

## Project Structure

```
Hospital-Management-System/
├── main.py                  # Entry point — starts the app and DB
├── seed_demo_data.py        # One-time DB seeder
├── config.py                # Colors, fonts, constants, Mongo URI
├── db.py                    # MongoDB CRUD + ID generator + validation
├── utils.py                 # Pandas CSV export + NumPy statistics + billing helpers
├── requirements.txt
├── README.md
└── gui/
    ├── login.py
    ├── date_picker.py
    ├── dashboard_base.py
    ├── admin_dashboard.py
    ├── doctor_dashboard.py
    ├── patient_dashboard.py
    ├── receptionist_dashboard.py
    ├── patient_management.py
    ├── doctor_management.py
    ├── appointment_scheduling.py
    ├── ipd_management.py
    ├── billing.py
    ├── analytics_dashboard.py
    ├── prescriptions.py
    └── ui_helpers.py
```

---

## NumPy usage

NumPy is used in `utils.py` for real statistics shown on the
Analytics dashboard:

- `np.array`, `np.mean`, `np.median`, `np.std`, `np.min`, `np.max`
- `np.percentile` — 25th / 75th percentiles for age distribution
- `np.histogram` — age-group histogram shown in the Analytics dashboard
- `np.sum` — total revenue calculation
- Boolean mask with `np.mean` — appointment completion rate

These surface in the **Statistical Insights** cards and the
**Patient Age Groups** histogram on the Analytics dashboard.

---

## Author

**Nitin Gupta** — B.Tech CSE Semester 2, UPES Dehradun.
