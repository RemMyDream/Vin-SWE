"""Tools the local agent can call. Each tool is one call to the clinic backend API.

Read-only tools run directly. book_appointment changes data, so agent.py asks the
person at the keyboard to confirm before it runs.
"""

from __future__ import annotations

import getpass
import os
from datetime import date, datetime, timedelta

import httpx

# Doctors' majors are stored in English in the database (seed data).
# The model often passes the Vietnamese word, so translate the common ones.
SPECIALTY_VI_EN = {
    "tim mạch": "Cardiology",
    "nhi": "Pediatrics",
    "nhi khoa": "Pediatrics",
    "da liễu": "Dermatology",
    "thần kinh": "Neurology",
    "tai mũi họng": "ENT",
    "mắt": "Ophthalmology",
    "nội tổng quát": "General Medicine",
    "đa khoa": "General Medicine",
    "tổng quát": "General Medicine",
    "sản": "Obstetrics",
    "răng hàm mặt": "Dentistry",
}

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "list_doctors",
            "description": "List the clinic's doctors (name, specialty, doctor_id). "
                           "Can filter by specialty.",
            "parameters": {
                "type": "object",
                "properties": {
                    "specialty": {"type": "string",
                                  "description": "Specialty, e.g. 'Cardiology' or 'tim mạch'. Leave empty for all doctors."}
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_hospitals",
            "description": "List the clinic locations (name, address).",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "find_free_slots",
            "description": "Find free time slots, and the doctors free at each one, for one day or a range of days.",
            "parameters": {
                "type": "object",
                "properties": {
                    "start_date": {"type": "string", "description": "First day, YYYY-MM-DD"},
                    "end_date": {"type": "string", "description": "Last day, YYYY-MM-DD (leave empty for a single day)"},
                },
                "required": ["start_date"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "my_appointments",
            "description": "Appointments of the logged-in patient.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "book_appointment",
            "description": "Book an appointment for the logged-in patient. Only call it when the patient has "
                           "chosen a doctor, a day and a time taken from find_free_slots.",
            "parameters": {
                "type": "object",
                "properties": {
                    "doctor_id": {"type": "integer"},
                    "day": {"type": "string", "description": "YYYY-MM-DD"},
                    "time": {"type": "string", "description": "HH:MM, e.g. 09:30"},
                    "service": {"type": "string", "description": "Service name. Default 'Khám tổng quát' (general check-up)"},
                    "reason": {"type": "string", "description": "Reason for the visit, short"},
                },
                "required": ["doctor_id", "day", "time"],
            },
        },
    },
]

# Tools that change data. agent.py asks for a y/N confirmation before running them.
WRITE_TOOLS = {"book_appointment"}


class ClinicAPI:
    def __init__(self, base_url: str):
        self.http = httpx.Client(base_url=base_url.rstrip("/"), timeout=15)
        self.token: str | None = None
        self.me: dict | None = None

    # --- login (only when a tool needs it) ---
    def _login(self) -> None:
        if self.token:
            return
        email = os.environ.get("CLINIC_EMAIL") or input("Patient email: ").strip()
        password = os.environ.get("CLINIC_PASSWORD") or getpass.getpass("Password: ")
        r = self.http.post("/auth/token", data={"username": email, "password": password})
        r.raise_for_status()
        self.token = r.json()["access_token"]
        self.me = self._get("/users/me", auth=True)

    def _get(self, path: str, auth: bool = False, **params):
        headers = {"Authorization": f"Bearer {self.token}"} if auth else {}
        r = self.http.get(path, params={k: v for k, v in params.items() if v}, headers=headers)
        r.raise_for_status()
        return r.json()

    # --- tools ---
    def list_doctors(self, specialty: str | None = None):
        if specialty:
            specialty = SPECIALTY_VI_EN.get(specialty.strip().lower(), specialty)
        doctors = self._get("/doctors/", specialty=specialty)
        return [{"doctor_id": d["doctor_id"], "name": d["doctor_name"], "specialty": d["major"]}
                for d in doctors]

    def list_hospitals(self):
        return [{"name": h["hospital_name"], "address": h["address"]} for h in self._get("/hospitals/")]

    def find_free_slots(self, start_date: str, end_date: str | None = None):
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date) if end_date else start
        if (end - start) > timedelta(days=6):  # keep the answer short for a small model
            end = start + timedelta(days=6)
        slots = self._get("/appointments/available-range",
                          start_date=start.isoformat(), end_date=end.isoformat())
        # Group by day and morning/afternoon: a small model reads this more reliably
        # than a flat list of datetimes.
        days: dict[str, dict[str, list[str]]] = {}
        for s in slots:
            t = datetime.fromisoformat(s["datetime"])
            session = "morning" if t.hour < 12 else "afternoon"
            doctors = ", ".join(f'{d["doctor_name"]} (id {d["doctor_id"]})' for d in s["available_doctors"])
            day = days.setdefault(t.date().isoformat(), {"morning": [], "afternoon": []})
            day[session].append(f'{t.strftime("%H:%M")}: {doctors}')
        return days or {"note": "No free time slots in these days."}

    def my_appointments(self):
        self._login()
        appts = self._get("/appointments/me", auth=True)
        return [{"id": a["appointment_id"], "day": a["appointment_day"], "time": a["appointment_time"][:5],
                 "doctor_id": a["doctor_id"], "service": a["service"], "status": a["status"]}
                for a in appts]

    def book_appointment(self, doctor_id: int, day: str, time: str,
                         service: str | None = None, reason: str | None = None):
        self._login()
        body = {
            "patient_id": self.me.get("patient_id") or self.me.get("user_id"),
            "doctor_id": int(doctor_id),
            "appointment_day": day,
            "appointment_time": time if len(time) > 5 else time + ":00",
            "service": service or "Khám tổng quát",
            "reason": reason,
        }
        r = self.http.post("/appointments/book", json=body,
                           headers={"Authorization": f"Bearer {self.token}"})
        if r.status_code >= 400:
            return {"ok": False, "status": r.status_code, "detail": r.json().get("detail")}
        a = r.json()
        return {"ok": True, "appointment_id": a["appointment_id"], "status": a["status"],
                "day": a["appointment_day"], "time": a["appointment_time"][:5]}

    def call(self, name: str, args: dict):
        fn = getattr(self, name, None)
        if name not in {t["function"]["name"] for t in TOOLS} or fn is None:
            return {"error": f"unknown tool {name}"}
        try:
            return fn(**args)
        except httpx.HTTPStatusError as e:
            return {"error": f"HTTP {e.response.status_code}", "detail": e.response.text[:300]}
        except httpx.ConnectError:
            return {"error": "Cannot reach the clinic backend. Is it running?"}
        except EOFError:  # login prompt with no keyboard (e.g. -q in a script)
            return {"error": "Login needed, but no email/password was entered. "
                             "Set CLINIC_EMAIL and CLINIC_PASSWORD, or use the interactive chat."}
        except (TypeError, ValueError) as e:
            return {"error": f"bad arguments: {e}"}
