from devtools_search import DeveloperDocsService, DeveloperDocument, SearchRequest


class FakeEmbedder:
    def embed(self, text: str) -> list[float]:
        return [1.0, 0.0] if "build" in text else [0.0, 1.0]


def test_build_query_prioritizes_build_event() -> None:
    docs = (
        DeveloperDocument("build", "Build event", "type check failed", (1.0, 0.0)),
        DeveloperDocument("release", "Release operation", "staged", (0.0, 1.0)),
    )
    service = DeveloperDocsService(FakeEmbedder(), docs)
    result = service.search(SearchRequest("build diagnostics", limit=1))
    assert [doc.document_id for doc in result] == ["build"]
