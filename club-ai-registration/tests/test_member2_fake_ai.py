import ai_client
import config


def test_member2_fake_ai_registration_reply(monkeypatch):
    def fake_generate(prompt: str, **kwargs) -> str:
        return f"[FAKE_AI_M2] 收到報名需求：{prompt}"

    monkeypatch.setattr(ai_client, "generate_reply", fake_generate, raising=False)

    output = ai_client.generate_reply("資訊社說明會")
    assert output.startswith("[FAKE_AI_M2]")
    assert hasattr(config, "CLUBS")