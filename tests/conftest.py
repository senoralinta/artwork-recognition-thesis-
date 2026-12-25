"""Shared fixtures for the automated API tests.

The tests never touch the real database or the real secret key: a temporary
SQLite file and a test-only key are set BEFORE the application is imported.
The CLIP model is replaced by a small fake service so that the tests run in
seconds without downloading the model. The real model is covered by
test_real_model.py (run with RUN_REAL_MODEL=1).
"""
import io
import os
import sys
import tempfile
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Always override: never use a developer's .env values in tests.
_tmp = tempfile.mkdtemp(prefix="artwork_tests_")
os.environ["DATABASE_URL"] = "sqlite:///" + str(Path(_tmp) / "test.db")
os.environ["SECRET_KEY"] = "test-only-key-not-a-real-secret-0123456789"

USE_REAL_MODEL = os.getenv("RUN_REAL_MODEL") == "1"

if not USE_REAL_MODEL:
    class FakeService:
        """Returns the matches that the current test has set."""

        def __init__(self):
            self.matches = [(101, 0.90), (102, 0.50), (103, 0.40)]

        def identify(self, image, k=3):
            return self.matches[:k]

    _fake_service = FakeService()
    fake_module = types.ModuleType("backend.app.services.recognizer")
    fake_module.RECOGNITION_THRESHOLD = 0.70
    fake_module.get_service = lambda: _fake_service
    sys.modules["backend.app.services.recognizer"] = fake_module

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from backend.app.database import SessionLocal
from backend.app.main import app
from backend.app.models.artwork import Artwork


def make_image_bytes(fmt="JPEG", size=(64, 48), color=(120, 40, 200)):
    buffer = io.BytesIO()
    Image.new("RGB", size, color).save(buffer, format=fmt)
    return buffer.getvalue()


@pytest.fixture(scope="session")
def client():
    with SessionLocal() as db:
        for object_id, title in [(101, "Test Painting A"), (102, "Test Painting B"), (103, "Test Painting C")]:
            db.add(Artwork(
                met_object_id=object_id, title=title, artist="Test Artist",
                year="1900", type="Oil on canvas", museum="Test Museum",
                image_file=f"{object_id}.jpg", source_url="https://example.org/" + str(object_id),
                description_tr="Test aciklamasi", description_en="Test description",
            ))
        db.commit()
    return TestClient(app)


@pytest.fixture()
def fake_service():
    if USE_REAL_MODEL:
        pytest.skip("fake service is not used with RUN_REAL_MODEL=1")
    _fake_service.matches = [(101, 0.90), (102, 0.50), (103, 0.40)]
    return _fake_service


_counter = {"n": 0}


@pytest.fixture()
def user(client):
    """A new registered user with a valid token (unique e-mail per test)."""
    _counter["n"] += 1
    email = f"user{_counter['n']}@example.com"
    password = "Correct-Horse-1"
    response = client.post("/auth/register", json={"name": "Test User", "email": email, "password": password})
    assert response.status_code == 201
    login = client.post("/auth/login", data={"username": email, "password": password})
    token = login.json()["access_token"]
    return {"email": email, "password": password, "headers": {"Authorization": f"Bearer {token}"}}
