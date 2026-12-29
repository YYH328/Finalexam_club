import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

if "dotenv" not in sys.modules:
    fake_dotenv = types.ModuleType("dotenv")
    fake_dotenv.load_dotenv = lambda *args, **kwargs: None
    sys.modules["dotenv"] = fake_dotenv

import ai_client
import config


def test_member1_fake_ai_registration_reply(monkeypatch):
    def fake_generate(prompt: str, **kwargs) -> str:
        return f"[FAKE_AI_M1] 收到報名需求：{prompt}"

    monkeypatch.setattr(ai_client, "generate_reply", fake_generate, raising=False)

    output = fake_generate("籃球社迎新")
    assert output.startswith("[FAKE_AI_M1]")
    assert hasattr(config, "CLUBS")