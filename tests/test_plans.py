"""Plan API tests."""


def test_create_list_get_update_and_deactivate_plans(client):
    create_response = client.post(
        "/plans",
        json={
            "name": "Starter",
            "price": 2900,
            "currency": "usd",
            "interval": "month",
            "isActive": True,
        },
    )

    assert create_response.status_code == 201
    created = create_response.json()
    assert created["currency"] == "USD"
    assert created["isActive"] is True

    list_response = client.get("/plans")
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1

    get_response = client.get(f"/plans/{created['id']}")
    assert get_response.status_code == 200

    update_response = client.patch(
        f"/plans/{created['id']}",
        json={"price": 3900, "isActive": False},
    )
    assert update_response.status_code == 200
    updated = update_response.json()
    assert updated["price"] == 3900
    assert updated["isActive"] is False


def test_plan_validation_rejects_negative_price(client):
    response = client.post(
        "/plans",
        json={
            "name": "Broken",
            "price": -1,
            "currency": "USD",
            "interval": "month",
        },
    )

    assert response.status_code == 422
    assert response.json()["error"] == "validation_error"

