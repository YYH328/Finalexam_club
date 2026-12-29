import os
from typing import Callable, Optional
from dotenv import load_dotenv
from groq import Groq
import config

load_dotenv()


def build_system_prompt(clubs: list[str] | None = None) -> str:
    valid_clubs = clubs if clubs is not None else config.CLUBS
    return (
        "你是社團報名助理。請根據使用者的輸入判斷要報名的社團與人數。"
        f"可用社團：{', '.join(valid_clubs)}。"
        "只回覆一行，格式嚴格為：社團|人數（例如：吉他社|2）。"
        "沒有寫人數時，人數為 1。"
        "若無法判斷社團，社團請填 未知；若無法判斷人數，人數請填 0。"
    )


SYSTEM_PROMPT = build_system_prompt()


def parse_ai_reply(reply: str, clubs: list[str] | None = None) -> tuple[Optional[str], Optional[int]]:
    valid_clubs = clubs if clubs is not None else config.CLUBS
    line = (reply or "").strip().splitlines()[0] if (reply or "").strip() else ""
    parts = [p.strip() for p in line.split("|")]
    if len(parts) != 2:
        return None, None

    club_raw, count_raw = parts
    club = club_raw if club_raw in valid_clubs else None

    try:
        count = int(count_raw)
    except ValueError:
        count = None

    return club, count


def call_groq_ai(text: str, clubs: list[str] | None = None) -> tuple[Optional[str], Optional[int]]:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GROQ_API_KEY")

    client = Groq(api_key=api_key)
    prompt = build_system_prompt(clubs)
    completion = client.chat.completions.create(
        model=config.GROQ_MODEL,
        temperature=0,
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": text},
        ],
    )
    content = completion.choices[0].message.content or ""
    return parse_ai_reply(content, clubs)


def make_fake_ai(mapping: dict[str, str], fail: bool = False) -> Callable[[str, list[str]], tuple[Optional[str], Optional[int]]]:
    def _fake_ai(text: str, clubs: list[str]) -> tuple[Optional[str], Optional[int]]:
        if fail:
            raise RuntimeError("Simulated AI failure")
        for key, raw in mapping.items():
            if key in text:
                return parse_ai_reply(raw, clubs)
        return parse_ai_reply("未知|0", clubs)
    return _fake_ai