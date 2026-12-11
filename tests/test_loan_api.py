from fastapi.testclient import TestClient

from library.models import Role


def login_headers(client: TestClient, email: str, password: str) -> dict[str, str]:
    response = client.post(
        "/auth/login",
        data={"username": email, "password": password},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_reader_borrows_book_and_marks_it_unavailable(
    client: TestClient,
    reader_headers: dict[str, str],
    create_book,
    librarian_headers: dict[str, str],
):
    book = create_book(client, librarian_headers).json()
    response = client.post(
        "/loans",
        json={"book_id": book["id"]},
        headers=reader_headers,
    )

    assert response.status_code == 201
    assert response.json()["book_id"] == book["id"]
    assert response.json()["returned_on"] is None

    book_response = client.get(f"/books/{book['id']}", headers=reader_headers)
    assert book_response.status_code == 200
    assert book_response.json()["is_available"] is False


def test_librarian_and_admin_cannot_borrow(
    client: TestClient,
    librarian_headers: dict[str, str],
    admin_headers: dict[str, str],
    create_book,
):
    book = create_book(client, librarian_headers).json()

    librarian_response = client.post(
        "/loans",
        json={"book_id": book["id"]},
        headers=librarian_headers,
    )
    admin_response = client.post(
        "/loans",
        json={"book_id": book["id"]},
        headers=admin_headers,
    )

    assert librarian_response.status_code == 403
    assert admin_response.status_code == 403


def test_borrow_without_token_returns_401(client: TestClient):
    response = client.post("/loans", json={"book_id": 1})
    assert response.status_code == 401


def test_borrow_unknown_book_and_same_book_twice(
    client: TestClient,
    reader_headers: dict[str, str],
    create_book,
    librarian_headers: dict[str, str],
):
    unknown = client.post(
        "/loans",
        json={"book_id": -1},
        headers=reader_headers,
    )
    assert unknown.status_code == 404

    book = create_book(client, librarian_headers).json()
    first = client.post(
        "/loans",
        json={"book_id": book["id"]},
        headers=reader_headers,
    )
    second = client.post(
        "/loans",
        json={"book_id": book["id"]},
        headers=reader_headers,
    )

    assert first.status_code == 201
    assert second.status_code == 409


def test_return_own_loan_and_make_book_available(
    client: TestClient,
    reader_headers: dict[str, str],
    create_book,
    librarian_headers: dict[str, str],
):
    book = create_book(client, librarian_headers).json()
    loan = client.post(
        "/loans",
        json={"book_id": book["id"]},
        headers=reader_headers,
    ).json()

    response = client.post(
        f"/loans/{loan['id']}/return",
        headers=reader_headers,
    )

    assert response.status_code == 200
    assert response.json()["returned_on"] is not None

    book_response = client.get(f"/books/{book['id']}", headers=reader_headers)
    assert book_response.status_code == 200
    assert book_response.json()["is_available"] is True


def test_reader_cannot_return_another_readers_loan(
    client: TestClient,
    reader_headers: dict[str, str],
    admin_headers: dict[str, str],
    create_book,
    create_reader,
    librarian_headers: dict[str, str],
):
    book = create_book(client, librarian_headers).json()
    loan = client.post(
        "/loans",
        json={"book_id": book["id"]},
        headers=reader_headers,
    ).json()

    create_reader(
        client,
        admin_headers,
        first_name="B",
        last_name="Reader",
        email="reader-b@example.com",
        password="password123",
        role=Role.READER,
    )
    reader_b_headers = login_headers(
        client,
        "reader-b@example.com",
        "password123",
    )

    response = client.post(
        f"/loans/{loan['id']}/return",
        headers=reader_b_headers,
    )

    assert response.status_code == 403


def test_double_return_and_unknown_loan(
    client: TestClient,
    reader_headers: dict[str, str],
    create_book,
    librarian_headers: dict[str, str],
):
    book = create_book(client, librarian_headers).json()
    loan = client.post(
        "/loans",
        json={"book_id": book["id"]},
        headers=reader_headers,
    ).json()

    first = client.post(
        f"/loans/{loan['id']}/return",
        headers=reader_headers,
    )
    second = client.post(
        f"/loans/{loan['id']}/return",
        headers=reader_headers,
    )
    unknown = client.post(
        "/loans/-1/return",
        headers=reader_headers,
    )

    assert first.status_code == 200
    assert second.status_code == 409
    assert unknown.status_code == 404


def test_me_returns_only_current_readers_loans(
    client: TestClient,
    admin_headers: dict[str, str],
    create_book,
    create_reader,
    librarian_headers: dict[str, str],
):
    create_reader(
        client,
        admin_headers,
        first_name="A",
        last_name="Reader",
        email="reader-a@example.com",
        password="password123",
        role=Role.READER,
    )
    create_reader(
        client,
        admin_headers,
        first_name="B",
        last_name="Reader",
        email="reader-b@example.com",
        password="password123",
        role=Role.READER,
    )
    headers_a = login_headers(client, "reader-a@example.com", "password123")
    headers_b = login_headers(client, "reader-b@example.com", "password123")

    book_a = create_book(client, librarian_headers, title="Book A", isbn="A001").json()
    book_b = create_book(client, librarian_headers, title="Book B", isbn="B001").json()
    loan_a = client.post(
        "/loans",
        json={"book_id": book_a["id"]},
        headers=headers_a,
    ).json()
    loan_b = client.post(
        "/loans",
        json={"book_id": book_b["id"]},
        headers=headers_b,
    ).json()

    loans_a = client.get("/loans/me", headers=headers_a)
    loans_b = client.get("/loans/me", headers=headers_b)

    assert loans_a.status_code == 200
    assert loans_b.status_code == 200
    assert [loan["id"] for loan in loans_a.json()] == [loan_a["id"]]
    assert [loan["id"] for loan in loans_b.json()] == [loan_b["id"]]


def test_list_all_loans_permissions(
    client: TestClient,
    reader_headers: dict[str, str],
    librarian_headers: dict[str, str],
    admin_headers: dict[str, str],
    create_book,
):
    book = create_book(client, librarian_headers).json()
    loan = client.post(
        "/loans",
        json={"book_id": book["id"]},
        headers=reader_headers,
    ).json()

    reader_response = client.get("/loans", headers=reader_headers)
    librarian_response = client.get("/loans", headers=librarian_headers)
    admin_response = client.get("/loans", headers=admin_headers)

    assert reader_response.status_code == 403
    assert librarian_response.status_code == 200
    assert admin_response.status_code == 200
    assert loan["id"] in [item["id"] for item in librarian_response.json()]
    assert loan["id"] in [item["id"] for item in admin_response.json()]
