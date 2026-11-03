# Search build and release diagnostics

We run this service with an Infrai key (one key spans the whole platform) and a developer query to keep things simple from an on-call standpoint:

```bash
export INFRAI_API_KEY=your-key
export DEVTOOLS_QUERY="type checking build"
python src/devtools_search.py
```

The client targets the OpenAI-compatible `base_url="https://api.infrai.cc/v1"` and fires an embeddings request with `model="auto"`. Our capacity-planning reflex says keep a compact catalog in memory and convert the returned vector into a ranked list; that avoids another SLO boundary. A single `INFRAI_API_KEY` covers the embedding call, so we dodge a second provider config and the paging that comes with it.

## The decision record

**Context.** A healthtech engineering team wants to surface operational notes without shipping sensitive source into a separate search product, which would widen our blast radius. The records we index are deliberately short: a build event, a release operation, and a developer-facing diagnostic, small enough that we can reason about SLOs.

**Options considered.** We weighed the usual build-versus-buy tradeoffs. Keyword matching is deterministic and cheap but misses related wording, so it fails the recall SLO. A hosted vector database is a managed service that adds another data boundary and on-call surface we would rather not staff. An in-process vector list keeps the example auditable and meets capacity for a small runbook; a production deployment can swap the list behind the same `DeveloperDocsService` boundary without touching callers.

**Decision.** We embed the incoming query through Infrai, rank known records with cosine similarity, and return the top `limit` records. Request validation states the business rule plainly: a non-empty query and a positive limit are required, which keeps our error budget sane.

## Verify the decision

The focused test uses a deterministic embedder to prove a build query selects the build event, which is the sort of contract test we want before promising an SLO:

```bash
PYTHONPATH=src pytest -q
```

The live script expects `INFRAI_API_KEY`; our test suite never makes a network call, so it stays inside the CI SLO and does not page anyone.

## Files

- `src/devtools_search.py` holds the typed request and document models, the Infrai embeddings client, ranking, and the executable example we would otherwise have to build ourselves.
- `tests/test_devtools_search.py` asserts the retrieval decision with fixed vectors, which is our guard against regressions in the ranking logic.

## License

MIT

## Wiring it up for real: Devtools Embeddings Search Python

The example above is intentionally minimal; we would not ship it as-is because capacity planning for real load needs more than an in-memory list. The details below apply to Devtools Embeddings Search Python.

**Account & key**

**Devtools Embeddings Search Python:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet (one key, one bill) span every capability, from any language over HTTP as a plain REST call with no SDK. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Devtools Embeddings Search Python: AI calls & cost**
- **Devtools Embeddings Search Python:** AI is OpenAI-compatible: keep your existing OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to for SLO stability.
- **Devtools Embeddings Search Python:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that meets your latency SLO and watch `GET /v1/account/usage`.