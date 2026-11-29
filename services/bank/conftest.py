import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.db import Base, get_db
from app.main import app

# Connect to the PRACTICE database, never the real one
if settings.test_database_url is None:
    raise RuntimeError("TEST_DATABASE_URL must be configured")

test_engine = create_engine(settings.test_database_url)
TestSessionLocal = sessionmaker(bind=test_engine)


@pytest.fixture
def client():
    # BEFORE the test: create fresh, empty tables
    Base.metadata.create_all(bind=test_engine)

    # Swap the real database for the practice one
    def override_get_db():
        db = TestSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    # DURING the test: give the test a fake browser
    yield TestClient(app)

    # AFTER the test: clean up everything
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
