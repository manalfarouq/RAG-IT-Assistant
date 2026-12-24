"""What is sent to Gemini, and what happens when it fails."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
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


def test_a_short_outage_of_gemini_is_retried(monkeypatch):
    """A local server plays Gemini: one 503, then an answer."""
    statuses = []

    class FakeGemini(BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers["Content-Length"]))
            statuses.append(200 if statuses else 503)
            answer = {"candidates": [{"content": {"parts": [{"text": "Steps Recorder"}]}}]}
            body = json.dumps(answer if statuses[-1] == 200 else {}).encode()
            self.send_response(statuses[-1])
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), FakeGemini)
    Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setenv("GOOGLE_GEMINI_BASE_URL", f"http://127.0.0.1:{server.server_port}")
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    llm._client.cache_clear()
    try:
        assert llm.generate_answer("Which tool?", "[Page 188]") == "Steps Recorder"
    finally:
        llm._client.cache_clear()
        server.shutdown()
        server.server_close()
    assert statuses == [503, 200]
