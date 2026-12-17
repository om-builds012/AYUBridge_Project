from app.core.config import get_settings
from app.tests.conftest import login_as


def test_register_login_and_me_flow(client):
    reg_resp = client.post(
        "/api/auth/register",
        json={
            "email": "newdoc@hospital.org",
            "full_name": "Dr. Meera Joshi",
            "organization": "Pune Ayush Care",
            "password": "StrongPassword123!",
        },
    )
    assert reg_resp.status_code == 201
    reg_data = reg_resp.json()
    assert reg_data["user"]["email"] == "newdoc@hospital.org"
    assert reg_data["user"]["role"] == "user"
    assert "hashed_password" not in reg_data["user"]

    # Duplicate email fails with 409
    dup_resp = client.post(
        "/api/auth/register",
        json={
            "email": "newdoc@hospital.org",
            "full_name": "Dr. Meera Joshi",
            "organization": "Pune Ayush Care",
            "password": "StrongPassword123!",
        },
    )
    assert dup_resp.status_code == 409

    # Login succeeds
    token = login_as(client, "newdoc@hospital.org", "StrongPassword123!")
    me_resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == "newdoc@hospital.org"


def test_invalid_login_and_protected_routes(client):
    # Unauthenticated dashboard fails
    dash_unauth = client.get("/api/dashboard/stats")
    assert dash_unauth.status_code == 401

    # Invalid password fails
    bad_login = client.post(
        "/api/auth/login",
        json={"email": "admin@ayubridge.dev", "password": "WrongPassword!"},
    )
    assert bad_login.status_code == 401


def test_rbac_admin_vs_regular_user(client):
    settings = get_settings()
    user_token = login_as(client, settings.DEMO_USER_EMAIL, settings.DEMO_USER_PASSWORD)
    admin_token = login_as(client, settings.DEMO_ADMIN_EMAIL, settings.DEMO_ADMIN_PASSWORD)

    # Regular user can read dashboard
    dash_user = client.get("/api/dashboard/stats", headers={"Authorization": f"Bearer {user_token}"})
    assert dash_user.status_code == 200
    assert dash_user.json()["total_terminology_records"] >= 19

    # Regular user cannot access admin audit logs
    audit_user = client.get("/api/admin/audit-logs", headers={"Authorization": f"Bearer {user_token}"})
    assert audit_user.status_code == 403

    # Admin can access audit logs
    audit_admin = client.get("/api/admin/audit-logs", headers={"Authorization": f"Bearer {admin_token}"})
    assert audit_admin.status_code == 200
    assert "items" in audit_admin.json()
