"""Small developer-tools document search service.

Documents describe build events, releases, and developer diagnostics. Vectors
are kept in memory so the example has one visible business workflow.
"""
from dataclasses import dataclass
import math
import os
from typing import Protocol, Sequence



@dataclass(frozen=True)
class SearchRequest:
    query: str
    limit: int = 3


@dataclass(frozen=True)
class DeveloperDocument:
    document_id: str
    title: str
    text: str
    embedding: tuple[float, ...]


class Embedder(Protocol):
    def embed(self, text: str) -> Sequence[float]: ...


class InfraiEmbedder:
    def __init__(self) -> None:
        from openai import OpenAI

        self.client = OpenAI(
            base_url="https://api.infrai.cc/v1",
            api_key=os.environ["INFRAI_API_KEY"],
        )

    def embed(self, text: str) -> Sequence[float]:
        response = self.client.embeddings.create(model="auto", input=text)
        return response.data[0].embedding


class DeveloperDocsService:
    def __init__(self, embedder: Embedder, documents: Sequence[DeveloperDocument]) -> None:
        self.embedder = embedder
        self.documents = tuple(documents)

    def search(self, request: SearchRequest) -> list[DeveloperDocument]:
        if not request.query.strip():
            raise ValueError("query must not be empty")
        if request.limit < 1:
            raise ValueError("limit must be positive")
        query_vector = tuple(self.embedder.embed(request.query))
        ranked = sorted(self.documents, key=lambda doc: _cosine(query_vector, doc.embedding), reverse=True)
        return ranked[: request.limit]


def _cosine(left: Sequence[float], right: Sequence[float]) -> float:
    if len(left) != len(right):
        raise ValueError("embedding dimensions must match")
    denominator = math.sqrt(sum(value * value for value in left)) * math.sqrt(sum(value * value for value in right))
    return 0.0 if denominator == 0 else sum(a * b for a, b in zip(left, right)) / denominator


def example_documents(embedder: Embedder | None = None) -> tuple[DeveloperDocument, ...]:
    records = (
        ("build-42", "Build event", "Build 42 failed during type checking."),
        ("release-17", "Release operation", "Release 17 is staged for production review."),
        ("diag-9", "Developer diagnostic", "Diagnostic: package cache is stale; refresh before retrying."),
    )
    if embedder is None:
        # Keep the small deterministic fixture useful for local tests.
        vectors = ((1.0, 0.0), (0.0, 1.0), (0.8, 0.2))
    else:
        vectors = tuple(tuple(embedder.embed(text)) for _, _, text in records)
    return tuple(
        DeveloperDocument(document_id, title, text, vector)
        for (document_id, title, text), vector in zip(records, vectors)
    )


def main() -> None:
    embedder = InfraiEmbedder()
    service = DeveloperDocsService(embedder, example_documents(embedder))
    request = SearchRequest(query=os.environ.get("DEVTOOLS_QUERY", "type checking build"), limit=2)
    for document in service.search(request):
        print(f"{document.document_id}: {document.title} - {document.text}")


if __name__ == "__main__":
    main()
