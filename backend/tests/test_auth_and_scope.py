import json
import os
import tempfile
from pathlib import Path

import pytest

_temp_dir = tempfile.TemporaryDirectory()
database_path = Path(_temp_dir.name) / "test.db"
os.environ.update(
    {
        "DATABASE_URL": f"sqlite:///{database_path.as_posix()}",
        "JWT_SECRET": "test-secret-that-is-longer-than-thirty-two-characters",
        "ADMIN_PASSWORD": "admin-password-aman",
        "EMPLOYEE_PASSWORD": "employee-password-aman",
        "ALLOWED_HOSTS": "testserver,localhost,127.0.0.1",
    }
)

from fastapi.testclient import TestClient

from app import main as main_module
from app.api.deps import hash_password, verify_password
from app.db import get_engine, get_sessionmaker
from app.models import User


async def _no_warmup():
    return None


main_module._warm_local_ai = _no_warmup


@pytest.fixture(scope="session", autouse=True)
def _dispose_test_database():
    yield
    get_engine().dispose()
    _temp_dir.cleanup()


def _login(client: TestClient, email: str, password: str):
    return client.post("/api/auth/login", json={"email": email, "password": password})


def test_employee_session_and_topic_guardrail():
    with TestClient(main_module.app) as client:
        response = _login(client, "pegawai@bblsdm.local", "employee-password-aman")
        assert response.status_code == 200
        assert response.json()["role"] == "employee"
        assert "digiasisten_session" in response.cookies

        me = client.get("/api/auth/me")
        assert me.status_code == 200
        assert me.json()["display_name"] == "Pegawai BBLSDM"

        forbidden = client.get("/api/users")
        assert forbidden.status_code == 403

        chat = client.post("/api/chat", json={"question": "Apa rumus luas lingkaran?"})
        assert chat.status_code == 200
        events = [
            json.loads(line.removeprefix("data: "))
            for line in chat.text.splitlines()
            if line.startswith("data: ")
        ]
        assert events[-1]["out_of_scope"] is True
        assert events[-1]["conversation_id"]

        own_feedback = client.post(
            "/api/feedback",
            json={"message_id": events[-1]["message_id"], "rating": 1},
        )
        assert own_feedback.status_code == 200

        assert client.post("/api/auth/logout").status_code == 204
        assert _login(client, "admin@bblsdm.local", "admin-password-aman").status_code == 200
        other_user_feedback = client.post(
            "/api/feedback",
            json={"message_id": events[-1]["message_id"], "rating": -1},
        )
        assert other_user_feedback.status_code == 404


def test_admin_can_create_employee():
    with TestClient(main_module.app) as client:
        assert _login(client, "admin@bblsdm.local", "admin-password-aman").status_code == 200
        created = client.post(
            "/api/users",
            json={
                "email": "pegawai.baru@bblsdm.local",
                "display_name": "Pegawai Baru",
                "password": "password-sementara-aman-2026",
            },
        )
        assert created.status_code in {201, 409}
        users = client.get("/api/users")
        assert users.status_code == 200
        assert any(user["email"] == "pegawai.baru@bblsdm.local" for user in users.json())


def test_invitation_registration_and_account_settings():
    with TestClient(main_module.app) as client:
        assert _login(client, "admin@bblsdm.local", "admin-password-aman").status_code == 200
        invite = client.post(
            "/api/users/invitations",
            json={"email": "undangan.pegawai@bblsdm.local"},
        )
        assert invite.status_code == 201
        code = invite.json()["code"]
        assert code.startswith("KOMI-")

        assert client.post("/api/auth/logout").status_code == 204
        wrong_email = client.post(
            "/api/auth/register",
            json={
                "email": "email.lain@bblsdm.local",
                "display_name": "Email Lain",
                "password": "KataSandiPegawai2026",
                "invitation_code": code,
            },
        )
        assert wrong_email.status_code == 400

        registered = client.post(
            "/api/auth/register",
            json={
                "email": "undangan.pegawai@bblsdm.local",
                "display_name": "Pegawai Undangan",
                "password": "KataSandiPegawai2026",
                "invitation_code": code,
            },
        )
        assert registered.status_code == 201
        assert registered.json()["display_name"] == "Pegawai Undangan"
        assert client.get("/api/auth/me").status_code == 200

        profile = client.put(
            "/api/auth/profile", json={"display_name": "Pegawai Diperbarui"}
        )
        assert profile.status_code == 200
        assert profile.json()["display_name"] == "Pegawai Diperbarui"

        wrong_password = client.put(
            "/api/auth/password",
            json={
                "current_password": "salah",
                "new_password": "KataSandiBaru2026",
            },
        )
        assert wrong_password.status_code == 400
        changed = client.put(
            "/api/auth/password",
            json={
                "current_password": "KataSandiPegawai2026",
                "new_password": "KataSandiBaru2026",
            },
        )
        assert changed.status_code == 200

        assert client.post("/api/auth/logout").status_code == 204
        assert (
            _login(client, "undangan.pegawai@bblsdm.local", "KataSandiBaru2026").status_code
            == 200
        )
        reused = client.post(
            "/api/auth/register",
            json={
                "email": "undangan.pegawai@bblsdm.local",
                "display_name": "Duplikat",
                "password": "KataSandiPegawai2026",
                "invitation_code": code,
            },
        )
        assert reused.status_code == 400


def test_password_change_and_logout_all_revoke_old_sessions():
    email = "uji.sesi@bblsdm.local"
    first_password = "KataSandiSesi2026"
    second_password = "KataSandiSesiBaru2026"
    with TestClient(main_module.app) as client:
        assert _login(client, "admin@bblsdm.local", "admin-password-aman").status_code == 200
        invitation = client.post("/api/users/invitations", json={"email": email})
        assert invitation.status_code == 201
        client.post("/api/auth/logout")

        registered = client.post(
            "/api/auth/register",
            json={
                "email": email,
                "display_name": "Penguji Sesi",
                "password": first_password,
                "invitation_code": invitation.json()["code"],
            },
        )
        assert registered.status_code == 201
        old_token = registered.cookies.get("digiasisten_session")
        assert old_token

        changed = client.put(
            "/api/auth/password",
            json={
                "current_password": first_password,
                "new_password": second_password,
            },
        )
        assert changed.status_code == 200
        new_token = changed.cookies.get("digiasisten_session")
        assert new_token and new_token != old_token
        assert client.get("/api/auth/me").status_code == 200
        with TestClient(main_module.app) as stale_client:
            assert stale_client.get(
                "/api/auth/me", headers={"Authorization": f"Bearer {old_token}"}
            ).status_code == 401

        revoked = client.post("/api/auth/logout-all")
        assert revoked.status_code == 204
        assert client.get("/api/auth/me").status_code == 401
        with TestClient(main_module.app) as revoked_client:
            assert revoked_client.get(
                "/api/auth/me", headers={"Authorization": f"Bearer {new_token}"}
            ).status_code == 401


def test_admin_audit_log_and_security_headers():
    with TestClient(main_module.app) as client:
        blocked = client.post(
            "/api/auth/login",
            headers={"Origin": "https://evil.example"},
            json={"email": "admin@bblsdm.local", "password": "admin-password-aman"},
        )
        assert blocked.status_code == 403
        assert blocked.json()["detail"] == "Origin tidak diizinkan"

        failed = _login(client, "audit.gagal@bblsdm.local", "bukan-password")
        assert failed.status_code == 401
        assert _login(client, "admin@bblsdm.local", "admin-password-aman").status_code == 200

        response = client.get("/api/admin/audit-logs?limit=50")
        assert response.status_code == 200
        actions = {event["action"] for event in response.json()}
        assert "auth.login_failed" in actions
        assert "auth.login_succeeded" in actions
        serialized = json.dumps(response.json()).lower()
        assert "admin-password-aman" not in serialized

        health = client.get("/api/health")
        assert health.headers["x-content-type-options"] == "nosniff"
        assert health.headers["x-frame-options"] == "DENY"
        assert "default-src 'self'" in health.headers["content-security-policy"]
        assert health.headers["cross-origin-opener-policy"] == "same-origin"
        assert health.headers["cache-control"] == "no-store"


def test_seed_account_does_not_overwrite_user_changes_on_restart():
    email = "seed.persist@bblsdm.local"
    db = get_sessionmaker()()
    try:
        main_module._upsert_seed_user(
            db,
            email=email,
            display_name="Nama Awal",
            password="KataSandiAwal2026",
            role="employee",
        )
        db.commit()
        user = db.query(User).filter(User.email == email).one()
        user.display_name = "Nama Pilihan Pegawai"
        user.password_hash = hash_password("KataSandiPilihan2026")
        db.commit()

        main_module._upsert_seed_user(
            db,
            email=email,
            display_name="Nama Awal",
            password="KataSandiAwal2026",
            role="employee",
        )
        db.commit()
        db.refresh(user)
        assert user.display_name == "Nama Pilihan Pegawai"
        assert verify_password("KataSandiPilihan2026", user.password_hash)
    finally:
        db.close()
