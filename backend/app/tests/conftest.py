import os
from pathlib import Path
import tempfile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Configure test environment before importing app modules
_tmp_db_file = Path(tempfile.gettempdir()) / "ayubridge_pytest.db"
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp_db_file.as_posix()}"
os.environ["SECRET_KEY"] = "test-secret-key-at-least-32-characters-long"
os.environ["WHO_ICD11_CLIENT_ID"] = ""
os.environ["WHO_ICD11_CLIENT_SECRET"] = ""
os.environ["RATE_LIMIT_PER_MINUTE"] = "1000"

from app.core.database import Base, get_db  # noqa: E402
from app.core.seed import seed_database  # noqa: E402
from app.main import app  # noqa: E402

test_engine = create_engine(
    os.environ["DATABASE_URL"],
    connect_args={"check_same_thread": False},
    future=True,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine, future=True)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def db_session():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    db = TestingSessionLocal()
    seed_database(db)
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def client(db_session):
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def login_as(client: TestClient, email: str, password: str) -> str:
    resp = client.post("/api/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]
