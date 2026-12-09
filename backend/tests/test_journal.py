"""CRUD diario + vincoli + ownership."""
from .conftest import API, assert_error, register_user


def entry_payload(**over):
    payload = {
        "date": "2026-12-08",
        "duration_minutes": 60,
        "feeling": "buono",
        "technique_ids": ["ikkyo", "shihonage"],
        "notes": "Rotazioni più pulite.",
    }
    payload.update(over)
    return payload


def created_entry(client, **over):
    resp = client.post(f"{API}/journal", json=entry_payload(**over))
    assert resp.status_code == 201, resp.text
    return resp.json()


def test_journal_requires_auth(client):
    assert_error(client.get(f"{API}/journal"), 401, "UNAUTHORIZED")
    assert_error(client.post(f"{API}/journal", json=entry_payload()), 401, "UNAUTHORIZED")


def test_journal_create_read(client):
    register_user(client)
    entry = created_entry(client)
    assert set(entry) == {"id", "date", "duration_minutes", "feeling", "technique_ids",
                          "notes", "created_at", "updated_at"}
    listed = client.get(f"{API}/journal").json()
    assert len(listed) == 1 and listed[0]["id"] == entry["id"]


def test_journal_ordering_date_desc(client):
    register_user(client)
    created_entry(client, date="2026-12-01")
    created_entry(client, date="2026-12-09")
    created_entry(client, date="2026-12-05")
    dates = [e["date"] for e in client.get(f"{API}/journal").json()]
    assert dates == ["2026-12-09", "2026-12-05", "2026-12-01"]


def test_journal_update(client):
    register_user(client)
    entry = created_entry(client)
    resp = client.patch(f"{API}/journal/{entry['id']}", json={"feeling": "energico", "notes": "Ok"})
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["feeling"] == "energico"
    assert body["notes"] == "Ok"
    assert body["updated_at"] >= body["created_at"]


def test_journal_delete(client):
    register_user(client)
    entry = created_entry(client)
    assert client.delete(f"{API}/journal/{entry['id']}").status_code == 204
    assert client.get(f"{API}/journal").json() == []
    assert_error(client.delete(f"{API}/journal/{entry['id']}"), 404, "NOT_FOUND")


def test_journal_validation_duration(client):
    register_user(client)
    assert_error(client.post(f"{API}/journal", json=entry_payload(duration_minutes=0)), 422, "VALIDATION_ERROR")
    assert_error(client.post(f"{API}/journal", json=entry_payload(duration_minutes=1441)), 422, "VALIDATION_ERROR")
    assert created_entry(client, duration_minutes=1440)["duration_minutes"] == 1440


def test_journal_validation_feeling(client):
    register_user(client)
    err = assert_error(client.post(f"{API}/journal", json=entry_payload(feeling="ebbro")), 422, "VALIDATION_ERROR")
    assert ("body", "feeling") in [tuple(f["loc"]) for f in err["fields"]]
    for ok in ("energico", "buono", "stanco", "concentrato"):
        assert client.post(f"{API}/journal", json=entry_payload(feeling=ok)).status_code == 201


def test_journal_validation_notes_length(client):
    register_user(client)
    assert_error(client.post(f"{API}/journal", json=entry_payload(notes="x" * 5001)), 422, "VALIDATION_ERROR")


def test_journal_validation_techniques(client):
    register_user(client)
    err = assert_error(client.post(f"{API}/journal", json=entry_payload(technique_ids=["non-c"])) , 422, "VALIDATION_ERROR")
    assert any("Tecnica sconosciuta" in f["message"] for f in err["fields"])
    assert_error(client.post(f"{API}/journal", json=entry_payload(technique_ids=["ikkyo", "ikkyo"])),
                 422, "VALIDATION_ERROR")
    assert_error(client.post(f"{API}/journal", json=entry_payload(technique_ids=["ikkyo"] * 14 +
                 ["nikyo", "sankyo", "yonkyo", "kaitenage", "iriminage", "udegarami", "aiki-ken", "aiki-jo"])),
                 422, "VALIDATION_ERROR")  # 22 > 20


def test_journal_invalid_date(client):
    register_user(client)
    assert_error(client.post(f"{API}/journal", json=entry_payload(date="08/12/2026")), 422, "VALIDATION_ERROR")


def test_journal_patch_empty_or_null(client):
    register_user(client)
    entry = created_entry(client)
    assert_error(client.patch(f"{API}/journal/{entry['id']}", json={}), 422, "VALIDATION_ERROR")
    assert_error(client.patch(f"{API}/journal/{entry['id']}", json={"date": None}), 422, "VALIDATION_ERROR")


def test_journal_unknown_entry_404(client):
    register_user(client)
    assert_error(client.patch(f"{API}/journal/00000000-0000-4000-8000-000000000000", json={"feeling": "buono"}),
                 404, "NOT_FOUND")
