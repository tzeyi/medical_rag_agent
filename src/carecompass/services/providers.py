"""Provider directory (mock hospital API)."""

import psycopg
from psycopg.rows import class_row
from pydantic import BaseModel

from carecompass.config import get_settings


class Provider(BaseModel):
    provider_id: str
    name: str
    specialty: str
    clinic_name: str
    city: str
    languages: str
    telehealth: bool


def find_providers(
    specialty: str, city: str | None = None, language: str | None = None
) -> list[Provider]:
    # Doctors accepting new patients, filtered by specialty and optionally city/language
    sql = """
        SELECT p.provider_id, p.name, p.specialty, c.name AS clinic_name, c.city,
               p.languages, p.telehealth
        FROM providers p JOIN clinics c USING (clinic_id)
        WHERE p.accepting_new_patients AND p.specialty ILIKE %s
    """

    params = [f"%{specialty}%"]
    if city:
        sql += " AND c.city ILIKE %s"
        params.append(f"%{city}%")
    if language:
        sql += " AND p.languages ILIKE %s"
        params.append(f"%{language}%")

    with psycopg.connect(get_settings().postgres_dsn) as conn:
        # Map returned SQL columns to Provider fields by name (requires matching aliases in SELECT)
        with conn.cursor(row_factory=class_row(Provider)) as cur:
            return cur.execute(sql, params).fetchall()
