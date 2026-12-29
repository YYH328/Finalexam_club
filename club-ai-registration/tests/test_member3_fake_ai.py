import config
import db
import service


def test_register_activity_with_fake_ai(tmp_path, monkeypatch):
    db_file = str(tmp_path / "test_m3.db")
    if hasattr(db, "init_db"):
        db.init_db(db_file)

    # 依 ai_client.py 實際函式名調整（常見如 parse_registration / interpret_text）
    def fake_ai(*args, **kwargs):
        return {"club": "吉他社", "people": 2}

    for attr in ("parse_registration", "interpret_registration", "call_ai", "parse_text"):
        if hasattr(service, attr):
            monkeypatch.setattr(service, attr, fake_ai)

    try:
        msg = service.register_activity("王小明", "我想報名吉他社，2 人", db_path=db_file)
    except TypeError:
        msg = service.register_activity("王小明", "我想報名吉他社，2 人")

    assert isinstance(msg, str)
    assert config.CLUBS