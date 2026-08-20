from app.prompts import build_user_prompt


def test_prompt_separates_logs_and_source() -> None:
    prompt = build_user_prompt("level=ERROR message=timeout", "application")
    assert "Source déclarée : application" in prompt
    assert "level=ERROR message=timeout" in prompt
    assert "FIN DES LOGS" in prompt
