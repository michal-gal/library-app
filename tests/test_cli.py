import library_app


def test_main_runs_api_with_uvicorn(monkeypatch):
    calls = []
    monkeypatch.setattr(library_app.uvicorn, "run", lambda *args, **kwargs: calls.append((args, kwargs)))

    library_app.main()

    assert calls == [
        (
            ("library.api.app:app",),
            {"host": "127.0.0.1", "port": 8000},
        )
    ]
