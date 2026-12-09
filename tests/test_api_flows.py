"""End-to-end API integration tests for auth, CORS, catalog, bookings, and admin barbers."""

from __future__ import annotations

import datetime
import uuid

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from app.core.config import get_settings
from app.main import app

client = TestClient(app)


def _next_tuesday_date() -> datetime.date:
    today = datetime.date.today()
    days_ahead = (1 - today.weekday()) % 7
    if days_ahead == 0:
        days_ahead = 7
    return today + datetime.timedelta(days=days_ahead)


def test_cors_preflight_allows_lan_origins() -> None:
    for origin in ("http://localhost:5173", "http://192.168.1.168:5173", "http://192.168.1.168:5174"):
        res = client.options(
            "/api/v1/auth/register",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type",
            },
        )
        assert res.status_code == 200
        assert res.headers.get("access-control-allow-origin") == origin


def test_auth_validation_and_login_flow() -> None:
    bad_reg = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "A",
            "email": "not-an-email",
            "phone": "12",
            "password": "123",
        },
    )
    assert bad_reg.status_code == 422
    assert isinstance(bad_reg.json()["detail"], list)

    bad_login = client.post(
        "/api/v1/auth/login",
        json={"identifier": "raj@gmail.com", "password": "wrong-password"},
    )
    assert bad_login.status_code == 401


def test_public_catalog_and_booking_lifecycle() -> None:
    services = client.get("/api/v1/services").json()
    barbers = client.get("/api/v1/barbers").json()
    hairstyles = client.get("/api/v1/hairstyles").json()
    assert len(services) > 0
    assert len(barbers) > 0
    assert len(hairstyles) > 0

    suffix = uuid.uuid4().hex[:8]
    email = f"qa_{suffix}@example.in"
    phone = f"+9199{int(suffix[:8], 16) % 100000000:08d}"

    user_id = None
    booking_id = None
    settings = get_settings()
    engine = create_engine(settings.DATABASE_URL)

    try:
        reg = client.post(
            "/api/v1/auth/register",
            json={
                "full_name": "QA Test Customer",
                "email": email,
                "phone": phone,
                "password": "Password@123",
                "gender": "male",
                "preferred_hair_type": "wavy",
            },
        )
        assert reg.status_code == 201, reg.text
        token = reg.json()["access_token"]
        user_id = reg.json()["user"]["id"]
        headers = {"Authorization": f"Bearer {token}"}

        target_date = _next_tuesday_date()
        slots_res = client.get(
            f"/api/v1/barbers/{barbers[0]['id']}/slots",
            params={"booking_date": target_date.isoformat(), "duration_minutes": services[0]["duration_minutes"]},
        )
        assert slots_res.status_code == 200
        available = [s for s in slots_res.json()["slots"] if s["is_available"]]
        assert len(available) >= 2

        create_res = client.post(
            "/api/v1/bookings",
            headers=headers,
            json={
                "barber_id": barbers[0]["id"],
                "service_ids": [services[0]["id"]],
                "booking_start": available[0]["start_time"],
                "hairstyle_id": hairstyles[0]["id"],
                "payment_mode": "pay_later",
                "customer_notes": "QA integration test",
            },
        )
        assert create_res.status_code == 201, create_res.text
        booking_id = create_res.json()["id"]
        assert create_res.json()["status"] == "confirmed"

        resched_res = client.put(
            f"/api/v1/bookings/{booking_id}/reschedule",
            headers=headers,
            json={"new_booking_start": available[1]["start_time"]},
        )
        assert resched_res.status_code == 200, resched_res.text

        cancel_res = client.post(
            f"/api/v1/bookings/{booking_id}/cancel",
            headers=headers,
            json={"reason": "QA cleanup cancellation"},
        )
        assert cancel_res.status_code == 200
        assert cancel_res.json()["status"] == "cancelled"
    finally:
        with engine.begin() as conn:
            if booking_id:
                conn.execute(text("DELETE FROM bookings WHERE id = :bid"), {"bid": booking_id})
            if user_id:
                conn.execute(text("DELETE FROM users WHERE id = :uid"), {"uid": user_id})


def test_admin_barber_create_edit_and_duplicate_guard() -> None:
    login_res = client.post("/api/v1/auth/login", json={"identifier": "raj@gmail.com", "password": "string@12"})
    assert login_res.status_code == 200, login_res.text
    headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}

    suffix = uuid.uuid4().hex[:6]
    phone = f"+9197{int(suffix, 16) % 100000000:08d}"
    barber_id = None
    settings = get_settings()
    engine = create_engine(settings.DATABASE_URL)

    try:
        create_res = client.post(
            "/api/v1/admin/barbers",
            headers=headers,
            json={
                "full_name": f"QA Barber {suffix}",
                "email": f"qabarber_{suffix}@trimora.in",
                "phone": phone,
                "experience_years": 5,
                "specializations": ["Fade", "Styling"],
                "is_active": True,
            },
        )
        assert create_res.status_code == 201, create_res.text
        barber_id = create_res.json()["id"]

        dup_res = client.post(
            "/api/v1/admin/barbers",
            headers=headers,
            json={"full_name": "Duplicate Phone", "phone": phone, "experience_years": 2},
        )
        assert dup_res.status_code == 409

        edit_res = client.put(
            f"/api/v1/admin/barbers/{barber_id}",
            headers=headers,
            json={"full_name": f"QA Barber Edited {suffix}", "experience_years": 7, "is_active": False},
        )
        assert edit_res.status_code == 200
        assert edit_res.json()["experience_years"] == 7
        assert edit_res.json()["is_active"] is False
    finally:
        if barber_id:
            with engine.begin() as conn:
                conn.execute(text("DELETE FROM barbers WHERE id = :bid"), {"bid": barber_id})
