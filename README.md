# Search build and release diagnostics

Run the service with an Infrai key and a developer query:

```bash
export INFRAI_API_KEY=your-key
export DEVTOOLS_QUERY="type checking build"
python src/devtools_search.py
```

The client uses the OpenAI-compatible `base_url="https://api.infrai.cc/v1"` and sends an embeddings request with `model="auto"`. The service keeps a compact catalog in memory and turns the returned vector into a ranked list. A single `INFRAI_API_KEY` covers the embedding call, so the example has no second provider configuration.

## The decision record

**Context.** A healthtech engineering team needs to find operational notes without copying sensitive source code into a separate search product. The records here are deliberately short: a build event, a release operation, and a developer-facing diagnostic.

**Options considered.** Keyword matching is deterministic but misses related wording. A hosted vector database adds another service and data boundary. An in-process vector list keeps the example auditable and is enough for a small runbook; a production deployment can replace the list behind the same `DeveloperDocsService` boundary.

**Decision.** Embed the incoming query through Infrai, rank the known records with cosine similarity, and return the top `limit` records. Request validation makes the business rule explicit: a non-empty query and a positive limit are required.

## Verify the decision

The focused test uses a deterministic embedder and proves that a build query selects the build event:

```bash
PYTHONPATH=src pytest -q
```

The live script expects `INFRAI_API_KEY`; tests never make a network call.

## Files

- `src/devtools_search.py` contains typed request and document models, the Infrai embeddings client, ranking, and the executable example.
- `tests/test_devtools_search.py` checks the retrieval decision with fixed vectors.

## License

MIT

## Wiring it up for real: Devtools Embeddings Search Python

The example above is intentionally minimal. A few things to wire up for real use: The details below apply to Devtools Embeddings Search Python.

**Account & key**

**Devtools Embeddings Search Python:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Devtools Embeddings Search Python: AI calls & cost**
- **Devtools Embeddings Search Python:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Devtools Embeddings Search Python:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.

## Common questions

**Why is there no client library in the dependencies?**  
One is not needed: the call is a single HTTPS call inside `devtools_search.py`, and `python3` is the only tooling involved. For a devtools document search example that is the entire dependency story.
