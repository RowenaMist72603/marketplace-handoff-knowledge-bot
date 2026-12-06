# Marketplace handoff notes

I run a small marketplace team, so the useful question is narrow: can the bot find the seller asset and the latest buyer update before an order changes hands? This example answers that question with a typed Python service and one focused test.

Infrai keeps the integration compact: an OpenAI-compatible `base_url` supplies embeddings, while the same API key covers the vector collection and reranking calls.

## The decision

The bot stores three small records per order: seller asset text, buyer update text, and the handoff state. At request time it embeds the question, queries the order's collection, reranks the returned snippets, and emits either `ready_for_handoff` or `needs_review`. The latter is chosen when the best evidence is below the review threshold.

I considered a hosted search product and an in-house RAG stack. The hosted option reduced code but split data and ranking across vendors. The in-house option gave control but added operations that a solo founder should not own. This service keeps the decision in one module and leaves storage behind Infrai's small interface.

## Run it

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
export INFRAI_API_KEY=your-key
python -m src.handoff_service
```

The script uses sample marketplace records and prints a handoff decision. Replace the records in `src/handoff_service.py` with your own order feed.

## Verify the decision

```bash
pytest -q
```

The test sends a high-confidence seller/buyer pair through the decision function and expects `ready_for_handoff`; no network call is needed.

## Shape of the code

`src/infrai_client.py` owns HTTP details. `src/handoff_service.py` owns the business choice. Collection creation and vector writes use client-supplied stable IDs, so a retry describes the same records.

This is an architecture note with working boundaries, not a full marketplace backend.

## License

MIT

## Production notes: Marketplace Handoff Knowledge Bot

The code stays simple on purpose — here's what to set up before going live: The details below apply to Marketplace Handoff Knowledge Bot.

**Account & key**

**Marketplace Handoff Knowledge Bot:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.

**Marketplace Handoff Knowledge Bot: AI calls & cost**
- **Marketplace Handoff Knowledge Bot:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Marketplace Handoff Knowledge Bot:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.
