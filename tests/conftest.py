from typing import Generator

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from fastapi.testclient import TestClient
from app.models import User
from main import app
from app.database import Base
from app.dependency import get_db
from app.models import User, Wallet

TEST_DATABASE_URL = "sqlite:///./test.db"

test_engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

def get_test_db() -> Generator[Session, None, None]:
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = get_test_db


@pytest.fixture()
def client():
    yield TestClient(app)

@pytest.fixture(autouse=True)
def setup_db():
    # Create the database tables before each test
    Base.metadata.create_all(bind=test_engine)
    yield
    # Drop the database tables after each test
    Base.metadata.drop_all(bind=test_engine)

@pytest.fixture(autouse=True)
def db_session() -> Generator[Session, None, None]:
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def user(db_session):
    user = User(login="testuser")
    db_session.add(user)
    db_session.flush()
    return user

@pytest.fixture
def wallet(db_session, user):
    wallet = Wallet(name="Card", user_id=user.id, balance=100.0)
    db_session.add(wallet)
    db_session.commit()
    db_session.refresh(wallet)
    return wallet
