"""User API tests."""


def test_create_list_get_and_update_users(client):
    create_response = client.post(
        "/users",
        json={"name": "Ada Lovelace", "email": "ada@example.com"},
    )

    assert create_response.status_code == 201
    created = create_response.json()
    assert created["name"] == "Ada Lovelace"
    assert created["email"] == "ada@example.com"

    list_response = client.get("/users")
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1

    get_response = client.get(f"/users/{created['id']}")
    assert get_response.status_code == 200
    assert get_response.json()["id"] == created["id"]

    update_response = client.patch(
        f"/users/{created['id']}",
        json={"name": "Ada Byron"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["name"] == "Ada Byron"


def test_user_validation_and_missing_user_errors(client):
    invalid_response = client.post("/users", json={"name": "Only Name"})
    assert invalid_response.status_code == 422
    assert invalid_response.json()["error"] == "validation_error"

    missing_response = client.patch(
        "/users/does-not-exist",
        json={"name": "Nobody"},
    )
    assert missing_response.status_code == 404
    assert missing_response.json()["error"] == "not_found"

