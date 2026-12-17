from app.core.config import get_settings
from app.integrations.who_icd11 import who_icd11_client
from app.schemas.integration import WhoSearchItemOut, WhoSearchResponse
from app.tests.conftest import login_as


def test_who_icd11_demo_mode_and_status(client):
    status_resp = client.get("/api/integrations/status")
    assert status_resp.status_code == 200
    assert status_resp.json()["who_icd11"]["configured"] is False
    assert status_resp.json()["who_icd11"]["mode"] == "demo_mode"

    who_resp = client.get("/api/integrations/who-icd11/search", params={"q": "febrile"})
    assert who_resp.status_code == 200
    data = who_resp.json()
    assert data["is_live_api"] is False
    assert data["mode"] == "demo_mode"
    assert len(data["results"]) >= 1
    assert data["results"][0]["is_demo_data"] is True


def test_who_icd11_live_mocked_response(client, monkeypatch):
    async def mock_search(_db, query: str, chapter_filter: str = "26"):
        return WhoSearchResponse(
            query=query,
            mode="live_who_api",
            is_live_api=True,
            cached=False,
            results=[
                WhoSearchItemOut(
                    terminology_name="WHO ICD-11 (Live API)",
                    terminology_code="SA00",
                    medical_term="Mocked Live TM2 Disorder",
                    chapter=chapter_filter,
                    mapping_status="live_unmapped",
                    source="WHO ICD-11 API (2024-01)",
                    is_live_api=True,
                    is_demo_data=False,
                )
            ],
        )

    monkeypatch.setattr(who_icd11_client, "search", mock_search)
    resp = client.get("/api/integrations/who-icd11/search", params={"q": "fever"})
    assert resp.status_code == 200
    assert resp.json()["is_live_api"] is True
    assert resp.json()["results"][0]["is_demo_data"] is False


def test_namaste_csv_import_and_duplicate_prevention(client):
    settings = get_settings()
    admin_token = login_as(client, settings.DEMO_ADMIN_EMAIL, settings.DEMO_ADMIN_PASSWORD)
    user_token = login_as(client, settings.DEMO_USER_EMAIL, settings.DEMO_USER_PASSWORD)

    csv_content = (
        "terminology_code,medical_term,native_term,system_branch,description,synonyms,source_reference,is_demo_data\n"
        "DEMO-NAM-TEST-101,Grahani Pattern,ग्रहणी,Ayurveda,Test bowel pattern,Sprue|Agni,CSV Import Test,true\n"
        "DEMO-NAM-TEST-101,Grahani Pattern,ग्रहणी,Ayurveda,Test bowel pattern,Sprue|Agni,CSV Import Test,true\n"
        ",Missing Code Row,,Ayurveda,Invalid row,,CSV Import Test,true\n"
    )

    # Regular user forbidden
    forbidden = client.post(
        "/api/integrations/namaste/import",
        headers={"Authorization": f"Bearer {user_token}"},
        files={"file": ("test.csv", csv_content, "text/csv")},
    )
    assert forbidden.status_code == 403

    # Admin succeeds with 1 imported, 1 duplicate skipped, 1 invalid row logged
    ok = client.post(
        "/api/integrations/namaste/import",
        headers={"Authorization": f"Bearer {admin_token}"},
        files={"file": ("test.csv", csv_content, "text/csv")},
        data={"source_reference": "Pytest CSV", "mark_as_demo": "true"},
    )
    assert ok.status_code == 200
    res = ok.json()
    assert res["imported_count"] == 1
    assert res["skipped_duplicates"] == 1
    assert len(res["invalid_rows"]) == 1


def test_emr_zero_phi_exchange_simulator(client):
    resp = client.post(
        "/api/integrations/emr/exchange",
        json={
            "emr_system_name": "Sandbox Hospital EMR",
            "encounter_reference": "ENC-2026-999",
            "terminology_code": "DEMO-NAM-AYU-001",
            "include_target_mapping": True,
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["phi_stored"] is False
    assert body["interoperability_payload"]["terminology_code"] == "DEMO-NAM-AYU-001"
    assert body["interoperability_payload"]["mapped_code"] == "DEMO-TM2-DIS-101"
