import re
from types import SimpleNamespace as Obj

import pytest

from app import ChatApp
from assistant import UNKNOWN, TechMartAssistant
from config import Settings
from rag_helpers import DocumentLoader, KnowledgeBase


class WordEmbedder:
    SIZE = 512

    def embed(self, texts):
        vectors = []
        for text in texts:
            vector = [0.01] * self.SIZE
            for word in re.findall(r"[a-z]{4,}", text.lower()):
                vector[sum(ord(c) * 31**i for i, c in enumerate(word)) % self.SIZE] += 1
            vectors.append(vector)
        return vectors


class FakeClient:
    def __init__(self, reply="14 days [employee_handbook.md, Leave]", error=None):
        self.reply, self.error, self.request = reply, error, None
        self.chat = Obj(completions=Obj(create=self.create))

    def create(self, **request):
        self.request = request
        if self.error:
            raise self.error
        return Obj(
            choices=[Obj(message=Obj(content=self.reply))],
            usage=Obj(prompt_tokens=100, completion_tokens=10),
        )


def make_app(client):
    knowledge_base = KnowledgeBase(DocumentLoader(Settings().docs_dir), WordEmbedder())
    return ChatApp(TechMartAssistant(client, knowledge_base, "fake-model"))


def test_loader_splits_every_document():
    chunks = DocumentLoader(Settings().docs_dir).load()
    assert {c.source for c in chunks} == {"customer_policies.md", "employee_handbook.md", "product_faq.md"}
    assert len({c.id for c in chunks}) == len(chunks)


def test_empty_folder_is_reported(tmp_path):
    with pytest.raises(FileNotFoundError):
        DocumentLoader(tmp_path).load()


def test_relevant_section_reaches_the_model():
    client = FakeClient()
    reply = make_app(client).respond("How many days of annual leave do employees get?", [])
    assert "14 days of annual leave" in client.request["messages"][1]["content"]
    assert "employee_handbook.md, Leave" in reply.split("**Searched:**")[1]


def test_unknown_answer_shows_no_sources():
    assert make_app(FakeClient(UNKNOWN)).respond("Who is the CEO?", []) == UNKNOWN


def test_errors_stay_friendly():
    reply = make_app(FakeClient(error=RuntimeError("429 secret detail"))).respond("Hi there", [])
    assert "secret detail" not in reply and "try again" in reply


def test_missing_key_is_reported(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        TechMartAssistant.from_settings(Settings())


def test_page_builds():
    assert make_app(FakeClient()).build()
