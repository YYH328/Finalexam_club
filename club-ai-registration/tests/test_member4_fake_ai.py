import repository
import service
from ai_parser import make_fake_ai


def test_duplicate_and_cancel_with_fake_ai(tmp_path):
    db_file = str(tmp_path / "test_m4.db")
    repository.init_db(db_file)

    fake_ai = make_fake_ai({"熱舞社": "熱舞社|1"})
    first = service.register_club("林小美", "報名熱舞社", ai_func=fake_ai, db_path=db_file)
    assert "已報名熱舞社" in first

    dup = service.register_club("林小美", "再報一次熱舞社", ai_func=fake_ai, db_path=db_file)
    assert "林小美已經報名過熱舞社了。" in dup

    cancel_msg = service.cancel_registration(1, db_path=db_file)
    assert "已取消 1 號報名" in cancel_msg