import pytest

from app import create_app
from database.db import db


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        db.reset()
        yield client
        db.reset()


def test_frontend_dashboard_renders(client):
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Smart Library" in html
    assert "Dashboard Overview" in html
    assert "Book Catalog" in html


def test_healthcheck_endpoint(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data["status"] == "UP"
    assert "Enterprise Smart Library" in json_data["service"]


def test_api_list_books(client):
    response = client.get("/api/books")
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data["count"] >= 2


def test_api_add_and_search_book(client):
    payload = {
        "book_id": "B050",
        "title": "Docker Deep Dive",
        "author": "Nigel Poulton",
        "isbn": "978-1521822807",
        "total_copies": 2,
    }
    res = client.post("/api/books", json=payload)
    assert res.status_code == 201
    assert res.get_json()["message"] == "Book added successfully"

    search_res = client.get("/api/books?q=Docker")
    assert search_res.status_code == 200
    assert search_res.get_json()["count"] == 1


def test_api_users_crud_and_stats(client):
    list_res = client.get("/api/users")
    assert list_res.status_code == 200
    assert list_res.get_json()["count"] >= 2

    create_res = client.post(
        "/api/users",
        json={
            "user_id": "U300",
            "name": "Ada Lovelace",
            "email": "ada@university.edu",
            "role": "Faculty",
        },
    )
    assert create_res.status_code == 201

    get_res = client.get("/api/users/U300")
    assert get_res.status_code == 200
    assert get_res.get_json()["name"] == "Ada Lovelace"

    del_res = client.delete("/api/users/U300")
    assert del_res.status_code == 200

    missing_res = client.get("/api/users/U300")
    assert missing_res.status_code == 404

    stats_res = client.get("/api/stats")
    assert stats_res.status_code == 200
    assert stats_res.get_json()["total_books"] >= 2


def test_api_borrow_endpoint(client):
    payload = {"user_id": "U101", "book_id": "B001"}
    response = client.post("/api/borrow", json=payload)
    assert response.status_code == 200
    assert response.get_json()["message"] == "Book checked out successfully"

    loans_res = client.get("/api/loans?status=ACTIVE")
    assert loans_res.status_code == 200
    assert loans_res.get_json()["count"] == 1

    ret_res = client.post("/api/return", json=payload)
    assert ret_res.status_code == 200
    assert ret_res.get_json()["message"] == "Book returned successfully"
