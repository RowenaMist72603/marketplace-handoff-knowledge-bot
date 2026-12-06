from typing import Literal

from pydantic import BaseModel

from .infrai_client import InfraiClient


class HandoffRequest(BaseModel):
    order_id: str
    question: str


class HandoffDecision(BaseModel):
    order_id: str
    state: Literal["ready_for_handoff", "needs_review"]
    evidence: list[str]


def decide_handoff(order_id: str, ranked: list[tuple[str, float]]) -> HandoffDecision:
    evidence = [text for text, _ in ranked[:3]]
    best_score = ranked[0][1] if ranked else 0.0
    state = "ready_for_handoff" if best_score >= 0.78 and len(evidence) >= 2 else "needs_review"
    return HandoffDecision(order_id=order_id, state=state, evidence=evidence)


def answer(request: HandoffRequest, client: InfraiClient) -> HandoffDecision:
    collection = f"order-{request.order_id}"
    embedding = client.embed(request.question)
    matches = client.query(collection, embedding)["matches"]
    candidates = [item["metadata"]["text"] for item in matches]
    ranked = client.rerank(request.question, candidates)["results"]
    scored = [(candidates[item["index"]], float(item["relevance_score"])) for item in ranked]
    return decide_handoff(request.order_id, scored)


def index_order(order_id: str, records: list[dict[str, str]], client: InfraiClient) -> None:
    """Create the order collection and publish stable seller/buyer records."""
    vectors = []
    for record in records:
        vectors.append({"id": f"{order_id}:{record['kind']}", "values": client.embed(record["text"]), "metadata": {"kind": record["kind"], "text": record["text"]}})
    dimension = len(vectors[0]["values"]) if vectors else 0
    client.ensure_collection(f"order-{order_id}", dimension)
    if vectors:
        client.upsert(f"order-{order_id}", vectors)


if __name__ == "__main__":
    print(answer(HandoffRequest(order_id="ord-1042", question="Is the buyer address confirmed and is the seller label ready?"), InfraiClient()).model_dump_json())
