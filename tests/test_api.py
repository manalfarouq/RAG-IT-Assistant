"""Authentication, protected routes and the question endpoint."""
import pytest

from app.db import database
from app.models import User

from .conftest import PASSWORD


def test_login_rejects_wrong_password(client, login):
    login("user@example.com")
    response = client.post(
        "/auth/login", json={"email": "user@example.com", "password": "wrong"}
    )
    assert response.status_code == 401


def test_register_rejects_duplicate_email(client, login):
    login("user@example.com")
    response = client.post(
        "/auth/register", json={"email": "user@example.com", "password": "other-pass"}
    )
    assert response.status_code == 400


@pytest.mark.parametrize(
    "method, path", [("GET", "/users/"), ("POST", "/admin/reindex"), ("POST", "/query/")]
)
def test_protected_routes_need_a_token(client, method, path):
    response = client.request(method, path, json={"question": "hello"})
    assert response.status_code in (401, 403)


@pytest.mark.parametrize("method, path", [("GET", "/users/"), ("POST", "/admin/reindex")])
def test_admin_routes_refuse_a_normal_user(client, login, method, path):
    headers = login("user@example.com")
    assert client.request(method, path, headers=headers).status_code == 403


def test_admin_lists_users_without_passwords(client, login):
    login("user@example.com")
    response = client.get("/users/", headers=login("admin@example.com"))
    assert response.status_code == 200
    assert {u["email"] for u in response.json()} == {"user@example.com", "admin@example.com"}
    assert "password" not in response.text


def test_reindex_then_query_uses_the_new_documents(client, login, llm_calls, handbook):
    indexed = client.post("/admin/reindex", headers=login("admin@example.com"))
    assert indexed.json()["indexed_chunks"] == 2

    response = client.post(
        "/query/", json={"question": "How to reset a password?"}, headers=login("user@example.com")
    )
    assert response.status_code == 200
    assert response.json()["answer"] == "fake answer"
    assert response.json()["latency_ms"] >= 0
    assert llm_calls[0]["context"].startswith("[Page 1]\nReset a user password")


def test_query_before_indexing(client, login, llm_calls):
    response = client.post(
        "/query/", json={"question": "Hello?"}, headers=login("user@example.com")
    )
    assert "couldn't find" in response.json()["answer"]
    assert llm_calls == []


def test_reindex_without_the_handbook(client, login):
    response = client.post("/admin/reindex", headers=login("admin@example.com"))
    assert response.status_code == 404


def test_disabled_account_loses_access_at_once(client, login):
    headers = login("user@example.com")
    with database.SessionLocal() as db:
        db.query(User).update({"is_active": False})
        db.commit()
    assert client.post("/query/", json={"question": "Hello?"}, headers=headers).status_code == 401
    account = {"email": "user@example.com", "password": PASSWORD}
    assert client.post("/auth/login", json=account).status_code == 403


@pytest.mark.parametrize("password", ["short", "é" * 40])
def test_unsafe_passwords_are_refused(client, password):
    account = {"email": "user@example.com", "password": password}
    assert client.post("/auth/register", json=account).status_code == 422
    assert client.post("/auth/login", json=account).status_code == 401


def test_questions_and_emails_are_not_logged(client, login, handbook, caplog):
    caplog.set_level("INFO")
    client.post(
        "/query/", json={"question": "my secret question"}, headers=login("user@example.com")
    )
    assert "path=/query/" in caplog.text
    assert "secret" not in caplog.text and "user@example.com" not in caplog.text


def test_health(client):
    assert client.get("/health").json() == {"status": "ok", "indexed_chunks": 0}


def test_empty_question_is_refused(client, login):
    response = client.post(
        "/query/", json={"question": "   "}, headers=login("user@example.com")
    )
    assert response.status_code == 400
