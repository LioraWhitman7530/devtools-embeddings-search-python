"""Import the developer search service from the ``src`` layout.

This repository is exercised directly from its root (without installing the
package), so keep the public module name available to local consumers and
tests while the implementation remains in ``src/devtools_search.py``.
"""

from src.devtools_search import (  # noqa: F401
    DeveloperDocument,
    DeveloperDocsService,
    Embedder,
    InfraiEmbedder,
    SearchRequest,
    example_documents,
    main,
)

__all__ = [
    "DeveloperDocument",
    "DeveloperDocsService",
    "Embedder",
    "InfraiEmbedder",
    "SearchRequest",
    "example_documents",
    "main",
]


if __name__ == "__main__":
    main()
