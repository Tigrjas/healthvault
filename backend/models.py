from pydantic import BaseModel
from typing import Optional


# ── Profile ──────────────────────────────────────────────
# Optional fields because the user may not fill everything in at once

class Profile(BaseModel):
    name:      Optional[str] = None
    dob:       Optional[str] = None
    bloodType: Optional[str] = None
    insurance: Optional[str] = None
    ecName:    Optional[str] = None
    ecPhone:   Optional[str] = None


# ── Appointment ───────────────────────────────────────────

class AppointmentIn(BaseModel):
    """Used when creating a new appointment (no id yet)."""
    title:     str
    doctor:    Optional[str] = None
    specialty: Optional[str] = None
    date:      Optional[str] = None
    time:      Optional[str] = None


class Appointment(AppointmentIn):
    """Used when returning an appointment (includes the id)."""
    id: int


# ── Condition ─────────────────────────────────────────────

class ConditionIn(BaseModel):
    name:      str
    diagnosed: Optional[str] = None
    status:    Optional[str] = "Active"


class Condition(ConditionIn):
    id: int


# ── Medication ────────────────────────────────────────────

class MedicationIn(BaseModel):
    name:   str
    detail: Optional[str] = None
    status: Optional[str] = "Active"


class Medication(MedicationIn):
    id: int
