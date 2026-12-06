import os
import tempfile
from pathlib import Path

import pytest

TEST_DB = Path(tempfile.mkdtemp(prefix="shortener-test-")) / "test.db"
os.environ["SHORTENER_DATABASE_URL"] = f"sqlite:///{TEST_DB}"
os.environ["SHORTENER_BASE_URL"] = "http://localhost:8000/hpgua"
os.environ["SHORTENER_API_KEY"] = ""

from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app


@pytest.fixture
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as test_client:
        yield test_client
