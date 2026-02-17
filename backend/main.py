from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from database import get_db, init_db
from models import Profile, AppointmentIn, ConditionIn, MedicationIn

app = FastAPI()

# ── CORS ─────────────────────────────────────────────────
# This allows the browser to make requests to this server.
# During development the frontend might be on a different port,
# so we allow all origins here.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── STARTUP ───────────────────────────────────────────────
@app.on_event("startup")
def startup():
    """Runs once when the server starts. Creates tables if needed."""
    init_db()


# ─────────────────────────────────────────────────────────
#  PROFILE
#  There is always exactly one profile row (id = 1).
# ─────────────────────────────────────────────────────────

@app.get("/api/profile")
def get_profile():
    conn = get_db()
    row = conn.execute("SELECT * FROM profile WHERE id = 1").fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="Profile not found")

    # Convert the row into a plain dictionary to return as JSON
    return {
        "name":      row["name"],
        "dob":       row["dob"],
        "bloodType": row["blood_type"],
        "insurance": row["insurance"],
        "ecName":    row["ec_name"],
        "ecPhone":   row["ec_phone"],
    }


@app.put("/api/profile")
def update_profile(profile: Profile):
    conn = get_db()
    conn.execute(
        """UPDATE profile SET
            name       = ?,
            dob        = ?,
            blood_type = ?,
            insurance  = ?,
            ec_name    = ?,
            ec_phone   = ?
        WHERE id = 1""",
        (
            profile.name,
            profile.dob,
            profile.bloodType,
            profile.insurance,
            profile.ecName,
            profile.ecPhone,
        ),
    )
    conn.commit()
    conn.close()
    return {"message": "Profile updated"}


# ─────────────────────────────────────────────────────────
#  APPOINTMENTS
# ─────────────────────────────────────────────────────────

@app.get("/api/appointments")
def get_appointments():
    conn = get_db()
    rows = conn.execute("SELECT * FROM appointments ORDER BY date ASC").fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.post("/api/appointments", status_code=201)
def add_appointment(appt: AppointmentIn):
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO appointments (title, doctor, specialty, date, time) VALUES (?,?,?,?,?)",
        (appt.title, appt.doctor, appt.specialty, appt.date, appt.time),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return {"id": new_id, **appt.model_dump()}


@app.delete("/api/appointments/{item_id}")
def delete_appointment(item_id: int):
    conn = get_db()
    conn.execute("DELETE FROM appointments WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return {"message": "Deleted"}


# ─────────────────────────────────────────────────────────
#  CONDITIONS
# ─────────────────────────────────────────────────────────

@app.get("/api/conditions")
def get_conditions():
    conn = get_db()
    rows = conn.execute("SELECT * FROM conditions").fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.post("/api/conditions", status_code=201)
def add_condition(condition: ConditionIn):
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO conditions (name, diagnosed, status) VALUES (?,?,?)",
        (condition.name, condition.diagnosed, condition.status),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return {"id": new_id, **condition.model_dump()}


@app.delete("/api/conditions/{item_id}")
def delete_condition(item_id: int):
    conn = get_db()
    conn.execute("DELETE FROM conditions WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return {"message": "Deleted"}


# ─────────────────────────────────────────────────────────
#  MEDICATIONS
# ─────────────────────────────────────────────────────────

@app.get("/api/medications")
def get_medications():
    conn = get_db()
    rows = conn.execute("SELECT * FROM medications").fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.post("/api/medications", status_code=201)
def add_medication(med: MedicationIn):
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO medications (name, detail, status) VALUES (?,?,?)",
        (med.name, med.detail, med.status),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return {"id": new_id, **med.model_dump()}


@app.delete("/api/medications/{item_id}")
def delete_medication(item_id: int):
    conn = get_db()
    conn.execute("DELETE FROM medications WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return {"message": "Deleted"}


# ─────────────────────────────────────────────────────────
#  SERVE FRONTEND
#  This tells the server to also serve all the HTML/CSS/JS
#  files from the frontend folder, so you only need to run
#  one thing (this server) instead of two separate things.
# ─────────────────────────────────────────────────────────
app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")
