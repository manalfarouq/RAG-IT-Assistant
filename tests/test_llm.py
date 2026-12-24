"""What is sent to Gemini, and what happens when it fails."""
from types import SimpleNamespace

import pytest

from app.services import llm


@pytest.fixture
def gemini(monkeypatch):
    def install(generate):
        client = SimpleNamespace(models=SimpleNamespace(generate_content=generate))
        monkeypatch.setattr(llm, "_client", lambda: client)

    return install


def test_prompt_holds_the_question_and_the_passages(gemini):
    prompts = []

    def generate(**kwargs):
        prompts.append(kwargs["contents"])
        return SimpleNamespace(text=" Use Steps Recorder. ")

    gemini(generate)
    assert llm.generate_answer("Which tool?", "[Page 188]\nSteps Recorder") == "Use Steps Recorder."
    assert "Which tool?" in prompts[0] and "[Page 188]" in prompts[0]


def test_failure_returns_the_passages_and_logs_no_content(gemini, caplog):
    def generate(**kwargs):
        raise RuntimeError("quota exceeded for: Which tool?")

    gemini(generate)
    assert "Steps Recorder" in llm.generate_answer("Which tool?", "Steps Recorder")
    assert "Which tool?" not in caplog.text


def test_empty_answer_returns_the_passages(gemini):
    gemini(lambda **kwargs: SimpleNamespace(text=None))
    assert llm.UNAVAILABLE in llm.generate_answer("Which tool?", "Steps Recorder")
