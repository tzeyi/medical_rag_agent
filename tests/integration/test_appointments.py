from datetime import date, timedelta

import pytest

from carecompass.services import appointments

pytestmark = pytest.mark.integration  # needs Postgres running + seed_db.py


def test_double_booking_is_blocked() -> None:
    slot = appointments.list_slots("P001", date.today() + timedelta(days=1))[0]
    first = appointments.book(slot.slot_id, "Test A", idempotency_key="test-a")

    try:
        # A different patient can't take the same slot
        with pytest.raises(appointments.SlotUnavailable):
            appointments.book(slot.slot_id, "Test B", idempotency_key="test-b")

        # The same request again returns the same booking (idempotent)
        again = appointments.book(slot.slot_id, "Test A", idempotency_key="test-a")
        assert again.appointment_id == first.appointment_id
    finally:
        appointments.cancel(first.appointment_id)  # clean up, so the test can re-run
