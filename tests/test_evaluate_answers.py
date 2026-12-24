"""Checks applied to Gemini's answers."""
import pytest

from app.scripts import evaluate_answers
from app.scripts.init_vector_store import main as index
from app.services.llm import UNAVAILABLE


@pytest.mark.parametrize(
    ("answer", "pages"),
    [
        ("Use Steps Recorder (pages 186, 188).", {186, 188}),
        ("See page 12 and p. 14-16.", {12, 14, 15, 16}),
        ("Windows 10 has 3 tools.", set()),
    ],
)
def test_cited_pages(answer, pages):
    assert evaluate_answers.cited_pages(answer) == pages


@pytest.fixture
def evaluate(handbook, monkeypatch):
    index()
    monkeypatch.setattr(evaluate_answers.time, "sleep", lambda seconds: None)

    def run(answer):
        monkeypatch.setattr(evaluate_answers, "generate_answer", lambda question, context: answer)
        return evaluate_answers.main(limit=3)

    return run


def test_only_pages_that_were_given_count_as_real(evaluate):
    assert evaluate("Do this (page 1).")["only_real_pages"] == 3
    invented = evaluate("Do this (page 99).")
    assert (invented["cites_a_page"], invented["only_real_pages"]) == (3, 0)


def test_refusals_are_counted(evaluate):
    assert evaluate("The context does not contain this.")["out_of_scope_refused"] == "5/5"
    assert evaluate("Canberra.")["out_of_scope_refused"] == "0/5"


def test_failed_requests_are_not_answers(evaluate):
    result = evaluate(f"{UNAVAILABLE} Not available")
    assert (result["answered"], result["out_of_scope_refused"]) == (0, "0/5")
