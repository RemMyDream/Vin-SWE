import os
import secrets
from unittest.mock import patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

with patch.dict(
    os.environ,
    DATABASE_URL="sqlite://",
    REDIS_URL="redis://127.0.0.1:1",
    SECRET_KEY=secrets.token_hex(32),
    GOOGLE_API_KEY="",
    ALGORITHM="HS256",
    ACCESS_TOKEN_EXPIRE_MINUTES="5",
    CHAT_REQUEST_LIMIT="10",
    CHAT_WINDOW_SECONDS="60",
):
    from app.routers import chat


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    with engine.begin() as conn:
        conn.exec_driver_sql(
            "CREATE TABLE chat_messages (chat_id INTEGER PRIMARY KEY, "
            "chat_message TEXT, user_id INTEGER, role TEXT, "
            "time_stamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"
        )
    with Session(engine) as session:
        yield session
    engine.dispose()


@pytest.fixture
def client(db):
    app = FastAPI()
    app.include_router(chat.router, prefix="/chat")
    app.dependency_overrides[chat.get_db] = lambda: db
    with TestClient(app) as client:
        yield client


@pytest.fixture
def model():
    with patch.object(
        chat, "_chat_with_history", return_value="Open Monday at 9."
    ) as call:
        yield call


@pytest.fixture
def quota():
    with patch.object(chat, "retry_after", return_value=0) as call:
        yield call
