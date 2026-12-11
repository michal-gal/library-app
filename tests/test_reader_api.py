from fastapi.testclient import TestClient

from library.models.reader import Reader
from library.models.role import Role


def create_reader(
    client: TestClient,
    admin_headers: dict[str, str],
    first_name: str = "A",
    last_name: str = "B",
    email: str = "a@a.a",
    password: str = "password123",
    role: Role = Role.READER,
):
    """Pomocnicza funkcja do tworzenia czytelnika w testach."""
    return client.post(
        "/readers",
        json={
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
            "password": password,
            "role": role,
        },
        headers=admin_headers,
    )


def test_admin_creates_reader(client: TestClient, admin_headers: dict[str,str]):
    response = create_reader(client, admin_headers)
    body = response.json()
    assert response.status_code == 201
    assert body["id"] is not None
    assert body["first_name"] == "A"
    assert body["role"] == Role.READER
    assert "password" not in body
    assert "password_hash" not in body


def test_librarian_cannot_create_reader(client: TestClient, librarian_headers: dict[str,str]):
    response = create_reader(client, librarian_headers)
    assert response.status_code == 403


def test_reader_cannot_create_reader(client: TestClient, reader_headers: dict[str,str]):
    response = create_reader(client, reader_headers)
    assert response.status_code == 403


def test_admin_cannot_create_reader_with_short_password(client: TestClient, admin_headers: dict[str,str]):
    response = create_reader(client, admin_headers, password="short")
    assert response.status_code == 422


def test_created_reader_can_log_in(client, admin_headers):
    create_reader(client, admin_headers, email="new@a.a", password="password123")

    login = client.post("/auth/login", data={"username": "new@a.a", "password": "password123"})
    assert login.status_code == 200

    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    me = client.get("/me", headers=headers)
    assert me.json()["email"] == "new@a.a"

def test_created_librarian_can_log_in(client, admin_headers):
    create_reader(client, admin_headers, email="new@a.a", password="password123", role=Role.LIBRARIAN)

    login = client.post("/auth/login", data={"username": "new@a.a", "password": "password123"})
    assert login.status_code == 200

    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    me = client.get("/me", headers=headers)
    assert me.json()["email"] == "new@a.a"



def test_admin_cannot_create_reader_with_duplicated_email(
        client: TestClient, 
        admin_headers: dict[str,str], 
        reader: Reader,
        password: str):
    create_reader(client, admin_headers, email=reader.email, password=password)
    
    response = create_reader(client, admin_headers, email=reader.email, password=password)
    assert response.status_code == 409


def test_reader_cannot_see_readers(
        client: TestClient, 
        reader_headers: dict[str, str],
        ):

    response = client.get("/readers", headers=reader_headers)
    assert response.status_code == 403


def test_librarian_cannot_see_readers(
        client: TestClient, 
        librarian_headers: dict[str, str],
        ):

    response = client.get("/readers", headers=librarian_headers)
    assert response.status_code == 403


def test_create_reader_with_invalid_token_returns_401(client: TestClient, password: str):
    response = client.post(
        "/readers",
        json={"first_name": "A", "last_name": "B", "email": "a@a.a", "password": password, "role": Role.READER},
        headers={"Authorization": "Bearer 123"},
    )
    assert response.status_code == 401

def test_create_reader_without_token_returns_401(client: TestClient, password: str):
    response = client.post(
        "/readers",
        json={"first_name": "A", "last_name": "B", "email": "a@a.a", "password": password, "role": Role.READER},
    )
    assert response.status_code == 401

def test_cannot_create_reader_with_invalid_role(client: TestClient, password: str, admin_headers: dict[str,str]):
    response = client.post(
        "/readers",
        json={"first_name": "A", "last_name": "B", "email": "a@a.a", "password": password, "role": "king"},
        headers=admin_headers,
    )
    assert response.status_code == 422

def test_admin_see_reader_by_id(client: TestClient, admin_headers: dict[str,str]):
    created = create_reader(client, admin_headers).json()

    response = client.get(f"/readers/{created['id']}", headers=admin_headers)
    body = response.json()

    assert response.status_code == 200
    assert body["email"] == "a@a.a"
    assert "password_hash" not in body


def test_admin_cannot_see_unknown_reader_by_id(client: TestClient, admin_headers: dict[str,str]):
    response = client.get("/readers/-1", headers=admin_headers)
    assert response.status_code == 404


def test_admin_can_see_all_readers(client: TestClient, admin_headers: dict[str,str]):
    create_reader(client, admin_headers, email="a@a.a")
    create_reader(client, admin_headers, email="b@a.a")

    response = client.get("/readers", headers=admin_headers)
    body = response.json()

    assert response.status_code == 200
    assert len(body) == 3  # admin + 2 nowo utworzonych
    assert all("password_hash" not in item for item in body)
    
def test_list_readers_without_token_returns_401(client: TestClient, admin_headers: dict[str,str]):
    response = client.get("/readers")
    assert response.status_code == 401

def test_admin_cannot_readers_with_invalid_token(client: TestClient, admin_headers: dict[str,str]):
    response = client.get("/readers", headers={"Authorization": "Bearer 123"},)
    assert response.status_code == 401

def test_admin_can_delete_reader(client: TestClient, admin_headers: dict[str,str]):
    created = create_reader(client, admin_headers).json()

    response = client.delete(f"/readers/{created['id']}", headers=admin_headers)
    assert response.status_code == 204

def test_admin_cannot_delete_unknown_reader(client: TestClient, admin_headers: dict[str,str]):

    response = client.delete("/readers/-1", headers=admin_headers)
    assert response.status_code == 404

def test_admin_can_delete_reader_not_found_after_deletion(client: TestClient, admin_headers: dict[str,str]):
    created = create_reader(client, admin_headers).json()

    client.delete(f"/readers/{created['id']}", headers=admin_headers)
    response = client.get(f"/readers/{created['id']}", headers=admin_headers)

    assert response.status_code == 404

def test_token_stops_working_after_reader_is_deleted(client, admin_headers):
    created = create_reader(client, admin_headers, email="new@a.a", password="password123").json()
    login = client.post("/auth/login", data={"username": "new@a.a", "password": "password123"})
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    assert client.get("/me", headers=headers).status_code == 200

    client.delete(f"/readers/{created['id']}", headers=admin_headers)

    assert client.get("/me", headers=headers).status_code == 401


