def create_category(client, name="Elektronik"):
    return client.post("/api/categories", json={"name": name, "description": "Perangkat"})


def test_category_crud(client):
    created = create_category(client)
    assert created.status_code == 201
    category_id = created.json["data"]["id"]

    assert client.get("/api/categories").json["data"][0]["name"] == "Elektronik"
    assert client.get(f"/api/categories/{category_id}").status_code == 200

    updated = client.put(
        f"/api/categories/{category_id}",
        json={"name": "Gadget", "description": "Perangkat digital"},
    )
    assert updated.status_code == 200
    assert updated.json["data"]["name"] == "Gadget"

    assert client.delete(f"/api/categories/{category_id}").status_code == 204
    assert client.get(f"/api/categories/{category_id}").status_code == 404


def test_product_crud_and_category_relationship(client):
    category_id = create_category(client).json["data"]["id"]
    payload = {
        "name": "Keyboard",
        "sku": "KEY-001",
        "price": 250000,
        "stock": 10,
        "category_id": category_id,
    }
    created = client.post("/api/products", json=payload)
    assert created.status_code == 201
    product_id = created.json["data"]["id"]
    assert created.json["data"]["category"]["name"] == "Elektronik"

    assert len(client.get("/api/products").json["data"]) == 1
    assert client.get(f"/api/products/{product_id}").status_code == 200

    assert client.delete(f"/api/categories/{category_id}").status_code == 409

    payload["price"] = 275000
    updated = client.put(f"/api/products/{product_id}", json=payload)
    assert updated.status_code == 200
    assert updated.json["data"]["price"] == 275000

    assert client.delete(f"/api/products/{product_id}").status_code == 204
    assert client.get(f"/api/products/{product_id}").status_code == 404
    assert client.delete(f"/api/categories/{category_id}").status_code == 204


def test_validation_and_missing_category(client):
    invalid = client.post("/api/categories", json={"name": ""})
    assert invalid.status_code == 400
    assert "details" in invalid.json["error"]

    missing_category = client.post(
        "/api/products",
        json={
            "name": "Mouse",
            "sku": "MOU-001",
            "price": 100000,
            "stock": 1,
            "category_id": 999,
        },
    )
    assert missing_category.status_code == 404
