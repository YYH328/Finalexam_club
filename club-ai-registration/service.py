from typing import Callable, Optional
import config
import db
from ai_client import call_groq_ai

AIParserFn = Callable[[str, list[str]], tuple[Optional[str], Optional[int]]]


def register_activity(
    name: str,
    text: str,
    db_path: str = config.DB_PATH,
    ai_fn: AIParserFn = call_groq_ai,
) -> str:
    db.init_db(db_path)
    clean_name = (name or "").strip()
    raw_text = text or ""

    if not clean_name:
        return "請填寫姓名。"
    if not raw_text.strip():
        return "請輸入報名內容。"
    if len(raw_text) > config.MAX_TEXT_LENGTH:
        return "內容太長，請在 100 字以內。"

    try:
        club, people_count = ai_fn(raw_text.strip(), config.CLUBS)
    except Exception:
        return "AI 暫時無法回應，請稍後再試。"

    if club not in config.CLUBS:
        return "請說明要報名哪個社團（例如：吉他社、熱舞社）。"

    if (
        people_count is None
        or isinstance(people_count, bool)
        or not (config.MIN_PEOPLE <= people_count <= config.MAX_PEOPLE)
    ):
        return "每次報名 1 到 5 人。"

    if db.has_registered(clean_name, club, db_path):
        return f"{clean_name}已經報名過{club}了。"

    counts = db.get_club_counts(config.CLUBS, db_path)
    remaining = config.CLUB_CAPACITY - counts[club]
    if people_count > remaining:
        return f"{club}只剩 {remaining} 個名額。"

    reg_id = db.insert_registration(clean_name, club, people_count, db_path)
    return f"已報名{club}，共 {people_count} 人，報名編號 {reg_id}。活動前一天會寄提醒信。"


def get_quota_rows(db_path: str = config.DB_PATH) -> list[list]:
    db.init_db(db_path)
    counts = db.get_club_counts(config.CLUBS, db_path)
    rows = []
    for club in config.CLUBS:
        enrolled = counts[club]
        remaining = config.CLUB_CAPACITY - enrolled
        rows.append([club, enrolled, remaining])
    return rows


def cancel_registration(reg_id_raw, db_path: str = config.DB_PATH) -> str:
    db.init_db(db_path)
    try:
        reg_id = int(str(reg_id_raw).strip())
    except (ValueError, TypeError):
        return f"找不到 {reg_id_raw} 號報名。"

    record = db.get_registration(reg_id, db_path)
    if not record:
        return f"找不到 {reg_id} 號報名。"

    db.delete_registration(reg_id, db_path)
    return f"已取消 {reg_id} 號報名，{record['club']}釋出 {record['people_count']} 個名額。"