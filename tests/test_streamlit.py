from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from assistant import Answer, TechMartAssistant
from rag_helpers import KnowledgeBase

APP = str(Path(__file__).parents[1] / "streamlit_app.py")


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(KnowledgeBase, "build", lambda self: None)


def ask(question):
    return AppTest.from_file(APP, default_timeout=30).run().chat_input[0].set_value(question).run()


def test_page_shows_the_answer_and_sources(monkeypatch):
    answer = Answer("14 days", ["employee_handbook.md, Leave"], 0.1, 10, 5)
    monkeypatch.setattr(TechMartAssistant, "ask", lambda self, question: answer)
    page = ask("How many days of leave?")
    assert not page.exception
    assert [m.name for m in page.chat_message] == ["user", "assistant"]
    assert "employee_handbook.md, Leave" in page.expander[0].markdown[0].value


def test_page_hides_error_details(monkeypatch):
    def fail(self, question):
        raise RuntimeError("secret detail")

    monkeypatch.setattr(TechMartAssistant, "ask", fail)
    page = ask("Hello")
    assert not page.exception
    assert "try again" in page.chat_message[1].markdown[0].value
