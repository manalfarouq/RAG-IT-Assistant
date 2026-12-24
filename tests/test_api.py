"""Authentication, protected routes and the question endpoint."""
import pytest

from app.scripts.questions import questions_data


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


def test_reindex_then_query_uses_the_new_documents(client, login, llm_calls):
    assert client.post("/admin/reindex", headers=login("admin@example.com")).status_code == 200

    question = questions_data[0]["question"]
    response = client.post(
        "/query/", json={"question": question}, headers=login("user@example.com")
    )
    assert response.status_code == 200
    assert response.json()["answer"] == "fake answer"
    assert response.json()["cluster"] == questions_data[0]["category"]
    assert question in llm_calls[0]["context"]


def test_empty_question_is_refused(client, login):
    response = client.post(
        "/query/", json={"question": "   "}, headers=login("user@example.com")
    )
    assert response.status_code == 400
