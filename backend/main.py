from fastapi import FastAPI, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from database import get_db, init_db
from models import Profile, AppointmentIn, ConditionIn, MedicationIn
from auth import get_current_user
from routers import auth as auth_router

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)


@app.on_event("startup")
def startup():
    init_db()


# ─────────────────────────────────────────────────────────
#  PROFILE
#  user_id comes from the token — users can only
#  ever see and edit their own profile.
# ─────────────────────────────────────────────────────────

@app.get("/api/profile")
def get_profile(user_id: int = Depends(get_current_user)):
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM profile WHERE user_id = ?", (user_id,)
    ).fetchone()
    conn.close()

    if not row:
        # Return empty profile if none exists yet for this user
        return {"name": None, "dob": None, "bloodType": None,
                "insurance": None, "ecName": None, "ecPhone": None}

    return {
        "name":      row["name"],
        "dob":       row["dob"],
        "bloodType": row["blood_type"],
        "insurance": row["insurance"],
        "ecName":    row["ec_name"],
        "ecPhone":   row["ec_phone"],
    }


@app.put("/api/profile")
def update_profile(profile: Profile, user_id: int = Depends(get_current_user)):
    conn = get_db()

    existing = conn.execute(
        "SELECT id FROM profile WHERE user_id = ?", (user_id,)
    ).fetchone()

    if existing:
        conn.execute(
            """UPDATE profile SET name=?, dob=?, blood_type=?,
               insurance=?, ec_name=?, ec_phone=? WHERE user_id=?""",
            (profile.name, profile.dob, profile.bloodType,
             profile.insurance, profile.ecName, profile.ecPhone, user_id),
        )
    else:
        conn.execute(
            """INSERT INTO profile (user_id, name, dob, blood_type, insurance, ec_name, ec_phone)
               VALUES (?,?,?,?,?,?,?)""",
            (user_id, profile.name, profile.dob, profile.bloodType,
             profile.insurance, profile.ecName, profile.ecPhone),
        )

    conn.commit()
    conn.close()
    return {"message": "Profile updated"}


# ─────────────────────────────────────────────────────────
#  APPOINTMENTS
# ─────────────────────────────────────────────────────────

@app.get("/api/appointments")
def get_appointments(user_id: int = Depends(get_current_user)):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM appointments WHERE user_id=? ORDER BY date ASC", (user_id,)
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.post("/api/appointments", status_code=201)
def add_appointment(appt: AppointmentIn, user_id: int = Depends(get_current_user)):
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO appointments (user_id, title, doctor, specialty, date, time) VALUES (?,?,?,?,?,?)",
        (user_id, appt.title, appt.doctor, appt.specialty, appt.date, appt.time),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return {"id": new_id, **appt.model_dump()}


@app.delete("/api/appointments/{item_id}")
def delete_appointment(item_id: int, user_id: int = Depends(get_current_user)):
    conn = get_db()
    conn.execute(
        "DELETE FROM appointments WHERE id=? AND user_id=?", (item_id, user_id)
    )
    conn.commit()
    conn.close()
    return {"message": "Deleted"}


# ─────────────────────────────────────────────────────────
#  CONDITIONS
# ─────────────────────────────────────────────────────────

@app.get("/api/conditions")
def get_conditions(user_id: int = Depends(get_current_user)):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM conditions WHERE user_id=?", (user_id,)
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.post("/api/conditions", status_code=201)
def add_condition(condition: ConditionIn, user_id: int = Depends(get_current_user)):
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO conditions (user_id, name, diagnosed, status) VALUES (?,?,?,?)",
        (user_id, condition.name, condition.diagnosed, condition.status),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return {"id": new_id, **condition.model_dump()}


@app.delete("/api/conditions/{item_id}")
def delete_condition(item_id: int, user_id: int = Depends(get_current_user)):
    conn = get_db()
    conn.execute(
        "DELETE FROM conditions WHERE id=? AND user_id=?", (item_id, user_id)
    )
    conn.commit()
    conn.close()
    return {"message": "Deleted"}


# ─────────────────────────────────────────────────────────
#  MEDICATIONS
# ─────────────────────────────────────────────────────────

@app.get("/api/medications")
def get_medications(user_id: int = Depends(get_current_user)):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM medications WHERE user_id=?", (user_id,)
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.post("/api/medications", status_code=201)
def add_medication(med: MedicationIn, user_id: int = Depends(get_current_user)):
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO medications (user_id, name, detail, status) VALUES (?,?,?,?)",
        (user_id, med.name, med.detail, med.status),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return {"id": new_id, **med.model_dump()}


@app.delete("/api/medications/{item_id}")
def delete_medication(item_id: int, user_id: int = Depends(get_current_user)):
    conn = get_db()
    conn.execute(
        "DELETE FROM medications WHERE id=? AND user_id=?", (item_id, user_id)
    )
    conn.commit()
    conn.close()
    return {"message": "Deleted"}


app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")
