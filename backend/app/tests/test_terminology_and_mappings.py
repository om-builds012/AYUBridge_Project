from app.core.config import get_settings
from app.tests.conftest import login_as


def test_health_and_terminology_search_and_detail(client):
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["status"] == "healthy"
    assert health.json()["database"]["connected"] is True

    # Search NAMASTE by term
    res = client.get("/api/terminology/search", params={"q": "Jwara", "system": "NAMASTE"})
    assert res.status_code == 200
    body = res.json()
    assert body["total"] == 1
    item = body["items"][0]
    assert item["terminology_code"] == "DEMO-NAM-AYU-001"
    assert item["mapping_status"] == "validated"
    assert item["mapped_code"] == "DEMO-TM2-DIS-101"
    assert item["is_demo_data"] is True

    # Retrieve detail by ID
    detail = client.get(f"/api/terminology/{item['id']}")
    assert detail.status_code == 200
    assert len(detail.json()["mappings"]) >= 1

    # Missing ID returns 404
    missing = client.get("/api/terminology/999999")
    assert missing.status_code == 404


def test_mapping_search_and_transparent_compare(client):
    # Validated mapping compare
    cmp_val = client.post(
        "/api/mappings/compare",
        json={"source_system": "NAMASTE", "target_system": "ICD11-TM2", "query": "Madhumeha"},
    )
    assert cmp_val.status_code == 200
    d1 = cmp_val.json()
    assert d1["mapping_status"] == "validated"
    assert d1["equivalent_found"] is True
    assert d1["standardized_payload"]["mapped_code"] == "DEMO-TM2-DIS-102"

    # Unmapped concept must never invent a mapped code
    cmp_unmapped = client.post(
        "/api/mappings/compare",
        json={"source_system": "NAMASTE", "target_system": "ICD11-TM2", "query": "Ojas Kshaya"},
    )
    assert cmp_unmapped.status_code == 200
    d2 = cmp_unmapped.json()
    assert d2["mapping_status"] == "unmapped"
    assert d2["equivalent_found"] is False
    assert d2["matched_target"] is None
    assert d2["standardized_payload"]["mapped_code"] is None

    # Mapping list filter
    m_list = client.get("/api/mappings/search", params={"status": "partial"})
    assert m_list.status_code == 200
    assert m_list.json()["total"] >= 1
    first_id = m_list.json()["items"][0]["id"]

    m_detail = client.get(f"/api/mappings/{first_id}")
    assert m_detail.status_code == 200
    assert m_detail.json()["mapping_status"] == "partial"

    assert client.get("/api/mappings/999999").status_code == 404


def test_mapping_creation_validation_rules(client):
    settings = get_settings()
    admin_token = login_as(client, settings.DEMO_ADMIN_EMAIL, settings.DEMO_ADMIN_PASSWORD)

    # Invalid: validated without target_record_id
    bad_resp = client.post(
        "/api/mappings",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "source_record_id": 1,
            "target_record_id": None,
            "mapping_status": "validated",
            "relationship_type": "equivalent",
            "explanation": "Should fail because target_record_id is required.",
            "evidence_reference": "Test Validation",
        },
    )
    assert bad_resp.status_code == 400

    # Input validation failure (422) on short explanation
    bad_schema = client.post(
        "/api/mappings",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "source_record_id": 1,
            "target_record_id": None,
            "mapping_status": "unmapped",
            "relationship_type": "no_equivalent",
            "explanation": "short",
            "evidence_reference": "Test",
        },
    )
    assert bad_schema.status_code == 422
