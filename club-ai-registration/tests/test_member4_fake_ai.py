import db
import service


def test_member4_fake_ai_flow(tmp_path, monkeypatch):
    db_file = str(tmp_path / "test_m4.db")
    if hasattr(db, "init_db"):
        db.init_db(db_file)

    def fake_ai(*args, **kwargs):
        return {"club": "熱舞社", "people": 1}

    for attr in ("parse_registration", "interpret_registration", "call_ai", "parse_text"):
        if hasattr(service, attr):
            monkeypatch.setattr(service, attr, fake_ai)

    try:
        first = service.register_activity("林小美", "報名熱舞社", db_path=db_file)
    except TypeError:
        first = service.register_activity("林小美", "報名熱舞社")

    assert isinstance(first, str)