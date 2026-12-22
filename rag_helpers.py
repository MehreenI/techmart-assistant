from dataclasses import dataclass
from pathlib import Path

import chromadb
from openai import OpenAI


@dataclass(frozen=True)
class Chunk:
    source: str
    section: str
    text: str

    @property
    def id(self):
        return f"{self.source}::{self.section}"

    @property
    def label(self):
        return f"{self.source}, {self.section}"


class DocumentLoader:
    def __init__(self, folder: Path):
        self.folder = folder

    def load(self) -> list[Chunk]:
        chunks = [chunk for path in sorted(self.folder.glob("*.md")) for chunk in self._split(path)]
        if not chunks:
            raise FileNotFoundError(f"No Markdown sections found in {self.folder}")
        return chunks

    @staticmethod
    def _split(path: Path) -> list[Chunk]:
        _, *sections = ("\n" + path.read_text(encoding="utf-8")).split("\n## ")
        return [Chunk(path.name, text.splitlines()[0].strip(), text.strip()) for text in sections]


class Embedder:
    def __init__(self, client: OpenAI, model: str):
        self.client = client
        self.model = model

    def embed(self, texts: list[str]) -> list[list[float]]:
        response = self.client.embeddings.create(model=self.model, input=texts)
        return [item.embedding for item in response.data]


class KnowledgeBase:
    def __init__(self, loader: DocumentLoader, embedder: Embedder):
        self.loader = loader
        self.embedder = embedder
        self._chunks: dict[str, Chunk] = {}
        self._collection = None

    def build(self):
        chunks = self.loader.load()
        vectors = self.embedder.embed([chunk.text for chunk in chunks])
        collection = chromadb.EphemeralClient().get_or_create_collection(
            "techmart", metadata={"hnsw:space": "cosine"}
        )
        collection.upsert(
            ids=[chunk.id for chunk in chunks],
            documents=[chunk.text for chunk in chunks],
            embeddings=vectors,
        )
        self._chunks = {chunk.id: chunk for chunk in chunks}
        self._collection = collection

    def search(self, question: str, k: int) -> list[Chunk]:
        if self._collection is None:
            self.build()
        result = self._collection.query(query_embeddings=self.embedder.embed([question]), n_results=k)
        return [self._chunks[chunk_id] for chunk_id in result["ids"][0]]
