"""HELD-OUT domain. No example, prompt or hand-written plan uses this schema."""
import random
from datetime import date, timedelta

DDL = """
CREATE TABLE patients (
  patient_id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  birth_date TEXT NOT NULL,            -- ISO date YYYY-MM-DD
  city TEXT NOT NULL
);
CREATE TABLE doctors (
  doctor_id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  specialty TEXT NOT NULL CHECK (specialty IN ('cardiology','dermatology','pediatrics'))
);
CREATE TABLE appointments (
  appt_id INTEGER PRIMARY KEY,
  patient_id INTEGER NOT NULL REFERENCES patients(patient_id),
  doctor_id INTEGER NOT NULL REFERENCES doctors(doctor_id),
  appt_date TEXT NOT NULL,             -- ISO date YYYY-MM-DD
  status TEXT NOT NULL CHECK (status IN ('scheduled','completed','cancelled','no_show')),
  fee INTEGER NOT NULL                 -- whole currency units
);
"""

_PIN = "The reporting date is pinned to 2024-04-20; never use the current date. "
_MARCH = "a.status = 'completed' AND a.appt_date BETWEEN '2024-03-01' AND '2024-03-31'"
_Y23 = "status = 'no_show' AND appt_date BETWEEN '2023-01-01' AND '2023-12-31'"


def build(seed):
    r = random.Random(3000 + seed)
    rows = []
    n_p, n_d = r.randint(8, 12), r.randint(6, 8)
    for i in range(1, n_p + 1):
        rows.append(("INSERT INTO patients VALUES (?,?,?,?)",
                     (i, f"Patient {i}", f"19{r.randint(50, 99)}-{r.randint(1, 12):02d}-{r.randint(1, 28):02d}",
                      r.choice(["Avon", "Brook", "Calder"]))))
    spec = ["cardiology", "cardiology", "cardiology", "dermatology", "pediatrics"]
    for i in range(1, n_d + 1):
        rows.append(("INSERT INTO doctors VALUES (?,?,?)", (i, f"Dr {i}", spec[i - 1] if i <= 5 else r.choice(spec))))
    edges = ["2022-12-31", "2023-01-01", "2023-12-31", "2024-01-01", "2024-02-29", "2024-03-01", "2024-03-31", "2024-04-01"]
    quiet = r.randint(1, 3)  # one cardiologist gets no appointments at all
    for aid in range(1, r.randint(45, 60) + 1):
        d = r.choice(edges) if r.random() < 0.3 else (date(2022, 12, 1) + timedelta(days=r.randint(0, 500))).isoformat()
        doc = r.choice([x for x in range(1, n_d + 1) if x != quiet])
        st = r.choices(["completed", "no_show", "cancelled", "scheduled"], [0.5, 0.25, 0.15, 0.1])[0]
        rows.append(("INSERT INTO appointments VALUES (?,?,?,?,?,?)",
                     (aid, r.randint(1, n_p), doc, d, st, r.choice([40, 60, 80, 120]))))
    return rows


TASKS = [
    {"task_id": "clinic_q1", "answer_kind": "sum",
     "question": "What is the total fee revenue from the first quarter of 2024?",
     "definitions": _PIN + "Revenue counts the fee of appointments with status 'completed' only; scheduled, "
                    "cancelled and no_show appointments bring no revenue. The first quarter of 2024 is 2024-01-01 "
                    "through 2024-03-31, inclusive at both ends. If there is no revenue the answer is 0.",
     "reference_sql": "SELECT COALESCE(SUM(fee),0) FROM appointments WHERE status = 'completed' "
                      "AND appt_date >= '2024-01-01' AND appt_date <= '2024-03-31'",
     "correct_variants": ["SELECT COALESCE((SELECT SUM(fee) FROM appointments WHERE status = 'completed' "
                          "AND appt_date BETWEEN '2024-01-01' AND '2024-03-31'), 0)"],
     "mutants": [
         {"id": "no_status", "doc": "Sums the fee of every appointment regardless of status.",
          "sql": "SELECT COALESCE(SUM(fee),0) FROM appointments WHERE appt_date >= '2024-01-01' AND appt_date <= '2024-03-31'"},
         {"id": "boundary", "doc": "Excludes appointments on 2024-03-31.",
          "sql": "SELECT COALESCE(SUM(fee),0) FROM appointments WHERE status = 'completed' AND appt_date >= '2024-01-01' AND appt_date < '2024-03-31'"},
         {"id": "includes_no_show", "doc": "Only excludes cancelled appointments.",
          "sql": "SELECT COALESCE(SUM(fee),0) FROM appointments WHERE status != 'cancelled' AND appt_date >= '2024-01-01' AND appt_date <= '2024-03-31'"},
     ]},
    {"task_id": "clinic_q2", "answer_kind": "count",
     "question": "How many patients had more than one no-show in 2023?",
     "definitions": _PIN + "A no-show is an appointment with status 'no_show'. 2023 is the calendar year "
                    "2023-01-01 through 2023-12-31. 'More than one' means at least two such appointments in that year.",
     "reference_sql": f"SELECT COUNT(*) FROM (SELECT patient_id FROM appointments WHERE {_Y23} GROUP BY patient_id HAVING COUNT(*) > 1)",
     "correct_variants": [f"SELECT COUNT(DISTINCT a.patient_id) FROM appointments a WHERE a.{_Y23.replace('AND appt_date', 'AND a.appt_date')} "
                          f"AND (SELECT COUNT(*) FROM appointments b WHERE b.patient_id = a.patient_id AND b.{_Y23.replace('AND appt_date', 'AND b.appt_date')}) >= 2"],
     "mutants": [
         {"id": "at_least_one", "doc": "Counts patients with one or more no-shows.",
          "sql": f"SELECT COUNT(*) FROM (SELECT patient_id FROM appointments WHERE {_Y23} GROUP BY patient_id HAVING COUNT(*) >= 1)"},
         {"id": "no_year", "doc": "Counts no-shows from every year.",
          "sql": "SELECT COUNT(*) FROM (SELECT patient_id FROM appointments WHERE status = 'no_show' GROUP BY patient_id HAVING COUNT(*) > 1)"},
         {"id": "counts_appointments", "doc": "Counts no-show appointments instead of patients.",
          "sql": f"SELECT COUNT(*) FROM appointments WHERE {_Y23}"},
     ]},
    {"task_id": "clinic_q3", "answer_kind": "rows",
     "question": "Which cardiology doctors had no completed appointment in March 2024?",
     "definitions": _PIN + "March 2024 is 2024-03-01 through 2024-03-31 inclusive. A cardiology doctor is a doctor "
                    "whose specialty is 'cardiology'. Return one row per such doctor with the doctor_id column only.",
     "reference_sql": f"SELECT d.doctor_id FROM doctors d WHERE d.specialty = 'cardiology' AND NOT EXISTS "
                      f"(SELECT 1 FROM appointments a WHERE a.doctor_id = d.doctor_id AND {_MARCH})",
     "correct_variants": ["SELECT doctor_id FROM doctors WHERE specialty = 'cardiology' EXCEPT SELECT doctor_id "
                          "FROM appointments WHERE status = 'completed' AND appt_date BETWEEN '2024-03-01' AND '2024-03-31'"],
     "mutants": [
         {"id": "no_specialty", "doc": "Returns doctors of every specialty.",
          "sql": f"SELECT d.doctor_id FROM doctors d WHERE NOT EXISTS (SELECT 1 FROM appointments a WHERE a.doctor_id = d.doctor_id AND {_MARCH})"},
         {"id": "any_status", "doc": "Treats any March appointment, completed or not, as disqualifying.",
          "sql": "SELECT d.doctor_id FROM doctors d WHERE d.specialty = 'cardiology' AND NOT EXISTS "
                 "(SELECT 1 FROM appointments a WHERE a.doctor_id = d.doctor_id AND a.appt_date BETWEEN '2024-03-01' AND '2024-03-31')"},
         {"id": "no_month", "doc": "Requires no completed appointment at any time.",
          "sql": "SELECT doctor_id FROM doctors WHERE specialty = 'cardiology' AND doctor_id NOT IN "
                 "(SELECT doctor_id FROM appointments WHERE status = 'completed')"},
     ]},
]
