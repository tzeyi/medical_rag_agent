import csv
from datetime import date, datetime, time, timedelta

import psycopg

from carecompass.config import get_settings

SCHEMA = """
    DROP TABLE IF EXISTS clinics, providers, slots, appointments, handoff_tickets;

    CREATE TABLE clinics (
        clinic_id TEXT PRIMARY KEY,
        name TEXT, city TEXT, address TEXT, phone TEXT,
        hours TEXT, parking TEXT, insurance_accepted TEXT
    );

    CREATE TABLE providers (
        provider_id TEXT PRIMARY KEY,
        name TEXT, specialty TEXT,
        clinic_id TEXT REFERENCES clinics,
        languages TEXT,
        accepting_new_patients BOOLEAN,
        telehealth BOOLEAN
    );

    CREATE TABLE slots (
        slot_id SERIAL PRIMARY KEY,
        provider_id TEXT REFERENCES providers,
        start_time TIMESTAMP NOT NULL
    );

    CREATE TABLE appointments (
        appointment_id SERIAL PRIMARY KEY,
        slot_id INT UNIQUE REFERENCES slots, -- one booking per slot: DB blocks double-booking
        patient_name TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'booked',
        idempotency_key TEXT UNIQUE,         -- same request twice: booked once
        created_at TIMESTAMPTZ DEFAULT now()
    );

    CREATE TABLE handoff_tickets (
        ticket_id SERIAL PRIMARY KEY,
        reason TEXT, summary TEXT,
        created_at TIMESTAMPTZ DEFAULT now()
    );  
"""

SLOT_HOURS = [9, 10, 11, 13, 14, 15]  # 6 slots per day


def read_csv(path: str) -> list[dict[str, str]]:
    with open(path) as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":
    clinics = read_csv("data/sample/locations.csv")
    providers = read_csv("data/sample/providers.csv")

    with psycopg.connect(get_settings().postgres_dsn) as conn, conn.cursor() as cur:
        # Create tables
        cur.execute(SCHEMA)

        # Insert sample data
        cur.executemany(
            "INSERT INTO clinics VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            [
                (
                    c["clinic_id"],
                    c["name"],
                    c["city"],
                    c["address"],
                    c["phone"],
                    c["hours"],
                    c["parking"],
                    c["insurance_accepted"],
                )
                for c in clinics
            ],
        )

        cur.executemany(
            "INSERT INTO providers VALUES (%s, %s, %s, %s, %s, %s, %s)",
            [
                (
                    p["provider_id"],
                    p["name"],
                    p["specialty"],
                    p["clinic_id"],
                    p["languages"],
                    p["accepting_new_patients"] == "true",
                    p["telehealth"] == "true",
                )
                for p in providers
            ],
        )

        # Insert 14 days of slots for each provider
        start = date.today() + timedelta(days=1)
        slots = [
            (p["provider_id"], datetime.combine(start + timedelta(days=d), time(h)))
            for p in providers
            for d in range(14)
            for h in SLOT_HOURS
        ]

        cur.executemany("INSERT INTO slots (provider_id, start_time) VALUES (%s, %s)", slots)

        print(f"{len(clinics)} clinics, {len(providers)} providers, {len(slots)} slots")
