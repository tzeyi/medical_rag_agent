"""Scheduling (mock hospital API). Double-booking is prevented by the database."""

from datetime import date, datetime

import psycopg
from psycopg.rows import class_row
from pydantic import BaseModel

from carecompass.config import get_settings


class Slot(BaseModel):
    slot_id: int
    provider_name: str
    start_time: datetime


class Appointment(BaseModel):
    appointment_id: int
    slot_id: int
    patient_name: str
    status: str


class SlotUnavailable(Exception):
    """Raised when someone else already booked the slot."""


def _connect() -> psycopg.Connection:
    return psycopg.connect(get_settings().postgres_dsn)


def list_slots(provider_id: str, day: date) -> list[Slot]:
    # Free slots for one provider on one day
    sql = """
        SELECT s.slot_id, p.name AS provider_name, s.start_time
        FROM slots s
        JOIN providers p ON p.provider_id = s.provider_id
        LEFT JOIN appointments a ON a.slot_id = s.slot_id
        WHERE s.provider_id = %s AND s.start_time::date = %s
          AND a.slot_id IS NULL              -- no appointment = still free
        ORDER BY s.start_time
    """
    with _connect() as conn, conn.cursor(row_factory=class_row(Slot)) as cur:
        return cur.execute(sql, (provider_id, day)).fetchall()


def get_slot(slot_id: int) -> Slot | None:
    sql = """
        SELECT s.slot_id, p.name AS provider_name, s.start_time
        FROM slots s JOIN providers p ON p.provider_id = s.provider_id
        WHERE s.slot_id = %s
    """
    with _connect() as conn, conn.cursor(row_factory=class_row(Slot)) as cur:
        return cur.execute(sql, (slot_id,)).fetchone()


def book(slot_id: int, patient_name: str, idempotency_key: str) -> Appointment:
    with _connect() as conn, conn.cursor(row_factory=class_row(Appointment)) as cur:
        # Same request again (e.g. the LLM retried)? Return the existing booking.
        existing = cur.execute(
            "SELECT appointment_id, slot_id, patient_name, status FROM appointments "
            "WHERE idempotency_key = %s",
            (idempotency_key,),
        ).fetchone()
        if existing:
            return existing

        try:
            row = cur.execute(
                "INSERT INTO appointments (slot_id, patient_name, idempotency_key) "
                "VALUES (%s, %s, %s) RETURNING appointment_id, slot_id, patient_name, status",
                (slot_id, patient_name, idempotency_key),
            ).fetchone()
        except psycopg.errors.UniqueViolation:
            raise SlotUnavailable(f"Slot {slot_id} is already booked") from None

    assert row is not None
    return row


def cancel(appointment_id: int) -> bool:
    # Delete the booking so the slot is free again. True if something was cancelled
    with _connect() as conn:
        cur = conn.execute("DELETE FROM appointments WHERE appointment_id = %s", (appointment_id,))
        return cur.rowcount == 1
