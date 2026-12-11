from fastapi.testclient import TestClient


def create_book(client, headers, title="A", isbn="123"):
    return client.post(
        "/books",
        json={"title": title, "author": "X", "isbn": isbn},
        headers=headers,
    )

def test_books_api_librarian_creates_book(client: TestClient, librarian_headers: dict[str,str]):
    response = create_book(client, librarian_headers)
    assert response.status_code == 201
    body = response.json()
    assert body["id"] is not None
    assert body["title"] == "A"
    assert body["is_available"] is True

def test_create_book_with_duplicate_isbn_returns_409(client: TestClient, librarian_headers: dict[str,str]):
    data = {"title": "A", "author": "X", "isbn": "123"}
    client.post("/books", json=data, headers=librarian_headers)

    response = client.post("/books", json=data, headers=librarian_headers)

    assert response.status_code == 409
    assert len(client.get("/books", headers=librarian_headers).json()) == 1

def test_reader_create_book_returns_403(client: TestClient, reader_headers: dict[str,str]):
    response = client.post(
            "/books",
            json = {"title":"A", "author": "X", "isbn":"123"},
            headers = reader_headers,
        )
    assert response.status_code == 403


def test_create_book_without_token_returns_401(client):
    response = client.post("/books", json={"title": "A", "author": "X", "isbn": "123"})
    assert response.status_code == 401


def test_create_book_with_invalid_token_returns_401(client):
    response = client.post(
        "/books",
        json={"title": "A", "author": "X", "isbn": "123"},
        headers={"Authorization": "Bearer 123"},
    )
    assert response.status_code == 401

def test_librarian_create_book_with_empty_title_returns_422(client: TestClient, librarian_headers: dict[str,str]):
    response = client.post(
                "/books",
                json = {"title":"", "author": "X", "isbn":"123"},
                headers = librarian_headers,
            )
    assert response.status_code == 422
    

def test_librarian_create_book_without_isbn_returns_422(client: TestClient, librarian_headers: dict[str,str]):
    response = client.post(
                "/books",
                json = {"title":"A", "author": "X"},
                headers = librarian_headers,
            )
    assert response.status_code == 422

def test_librarian_create_book_with_too_long_isbn_returns_422(client: TestClient, librarian_headers: dict[str,str]):
    response = client.post(
                "/books",
                json = {"title":"X", "author": "X", "isbn":"123456789012345678901"},
                headers = librarian_headers,
            )
    assert response.status_code == 422

def test_reader_sees_book_list(client: TestClient, reader_headers: dict[str,str],librarian_headers: dict[str,str]):
    create_book(client, librarian_headers)
    
    response = client.get(
                "/books",
                headers = reader_headers,
            )
    body = response.json()
    assert response.status_code == 200
    assert len(body) == 1
    assert body[0]["title"] == "A"
    assert body[0]["is_available"] is True

def test_reader_sees_empty_list(client: TestClient, reader_headers: dict[str,str]):
    
    response = client.get(
                    "/books",
                    headers = reader_headers,
                )
    assert response.status_code == 200
    assert response.json() == []

def test_reader_sees_book_with_id(client: TestClient, reader_headers: dict[str,str],librarian_headers: dict[str,str]):
    create_book(client, librarian_headers)
    created = client.post(
            "/books",
            json = {"title":"B", "author": "Y", "isbn":"124"},
            headers = librarian_headers,
        ).json()

    response = client.get(
                f"/books/{created['id']}",
                headers = reader_headers,
            )
    body = response.json()
    assert response.status_code == 200
    assert body["title"] == "B"
    assert body["is_available"] is True

def test_get_unknown_book_returns_404(client: TestClient, reader_headers: dict[str,str]):
    book_id = 999
    response = client.get(
                f"/books/{book_id}",
                headers = reader_headers,
            )
    assert response.status_code == 404

def test_reader_cannot_see_book_without_token_returns_401(client:TestClient):
    response = client.get(
                    "/books",
                )
    assert response.status_code == 401

def test_reader_with_invalid_token_returns_401(client):
    response = client.get(
        "/books",
        headers={"Authorization": "Bearer 123"},
    )
    assert response.status_code == 401



