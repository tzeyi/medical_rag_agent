"""Tools for the care navigator. Thin wrappers: the logic lives in services/."""

from datetime import date
from typing import Any

from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langgraph.types import interrupt

from carecompass.services import appointments, providers


@tool
def find_provider(
    specialty: str, city: str | None = None, language: str | None = None
) -> list[dict[str, Any]]:
    """Find Northwind Health doctors accepting new patients.
    specialty: e.g. 'Dermatology', 'Pediatrics'. city and language are optional filters."""

    return [p.model_dump() for p in providers.find_providers(specialty, city, language)]


@tool
def list_slots(provider_id: str, day: date) -> list[dict[str, Any]]:
    """List free appointment slots for a provider on a day (YYYY-MM-DD)."""

    return [s.model_dump(mode="json") for s in appointments.list_slots(provider_id, day)]


@tool
def book_appointment(slot_id: int, patient_name: str, config: RunnableConfig) -> str:
    """Book a slot for the patient. The patient is asked to confirm first."""

    slot = appointments.get_slot(slot_id)
    if slot is None:
        return f"Slot {slot_id} does not exist."

    # Pause the langgraph's graph and ask the patient. Resumes with True/False. Human-in-the-loop
    approved = interrupt(
        {"action": "book", "summary": f"{slot.provider_name}, {slot.start_time:%a %d %b %H:%M}"}
    )
    if not approved:
        return "Patient declined. Nothing was booked."

    # Use a unique key for idempotency: if the same request is retried, it won't double-book.
    key = f"{config['configurable']['thread_id']}:{slot_id}"
    try:
        appt = appointments.book(slot_id, patient_name, idempotency_key=key)
    except appointments.SlotUnavailable:
        return "Sorry, that slot was just taken. Please pick another time."

    return f"Booked: appointment #{appt.appointment_id} with {slot.provider_name} \
        at {slot.start_time:%a %d %b %H:%M}."


@tool
def cancel_appointment(appointment_id: int) -> str:
    """Cancel an appointment by its number. The patient is asked to confirm first."""

    if not interrupt({"action": "cancel", "summary": f"Cancel appointment #{appointment_id}?"}):
        return "Kept the appointment."

    if appointments.cancel(appointment_id):
        return "Cancelled"
    else:
        return "No such appointment."
