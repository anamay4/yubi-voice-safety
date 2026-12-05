
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.api.main import app, get_db
from src.database.db import Base


# Create a separate in-memory SQLite database for testing.
TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine,
)


@pytest.fixture
def client():
    # Create fresh database tables for each test.
    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


def test_home_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == "Yubi Voice Safety API is running"


def test_analyze_safe_call(client):
    response = client.post(
        "/analyze",
        json={
            "call_id": "API-SAFE-001",
            "transcript": [
                {"speaker": "customer", "text": "Hello"},
                {"speaker": "agent", "text": "How can I help you?"},
            ],
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "SAFE"
    assert response.json()["violations_found"] == 0


def test_analyze_flagged_call(client):
    response = client.post(
        "/analyze",
        json={
            "call_id": "API-FLAGGED-001",
            "transcript": [
                {"speaker": "agent", "text": "Your OTP is 482913."},
            ],
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "FLAGGED"
    assert response.json()["violations_found"] == 1
    assert "482913" not in str(response.json())


def test_duplicate_call_id(client):
    payload = {
        "call_id": "API-DUPLICATE-001",
        "transcript": [
            {"speaker": "agent", "text": "Hello"},
        ],
    }

    first_response = client.post("/analyze", json=payload)
    second_response = client.post("/analyze", json=payload)

    assert first_response.status_code == 200
    assert second_response.status_code == 409


def test_invalid_request(client):
    response = client.post(
        "/analyze",
        json={
            "call_id": "",
            "transcript": [],
        },
    )

    assert response.status_code == 422


def test_get_audits_endpoint(client):
    response = client.get("/audits")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_saved_audit_appears_in_audits_endpoint(client):
    payload = {
        "call_id": "API-PERSIST-001",
        "transcript": [
            {"speaker": "agent", "text": "Your OTP is 123456."},
        ],
    }

    analyze_response = client.post("/analyze", json=payload)

    assert analyze_response.status_code == 200

    audits_response = client.get("/audits")

    assert audits_response.status_code == 200

    saved_records = audits_response.json()

    matching_records = [
        record
        for record in saved_records
        if record["call_id"] == "API-PERSIST-001"
    ]

    assert len(matching_records) == 1
    assert matching_records[0]["status"] == "FLAGGED"
    assert matching_records[0]["violations_found"] == 1
