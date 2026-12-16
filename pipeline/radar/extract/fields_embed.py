"""Fallback field classifier, used only when no keyword matched.

The ad title (as an e5 "query") is compared with each top-level field's label
plus its sv/en keywords (as a "passage"), using the small open multilingual
e5 model on CPU. e5 cosines are compressed (~0.80-0.85), so the decision is a
margin over the runner-up, not an absolute threshold."""
from __future__ import annotations

MARGIN = 0.004
TEXT_CHARS = 500


class EmbedClassifier:
    def __init__(self, taxonomy: list[dict], model_name: str = "intfloat/multilingual-e5-small"):
        from sentence_transformers import SentenceTransformer

        self.model = SentenceTransformer(model_name, device="cpu")
        self.tops = [f for f in taxonomy if not f["parent"]]
        self.protos = self.model.encode(
            ["passage: " + f["label"] + ": " + ", ".join(f["keywords"]["sv"] + f["keywords"]["en"])
             for f in self.tops],
            normalize_embeddings=True,
        )

    def classify_many(self, items: list[tuple[str, str]]) -> list[tuple[str, ...]]:
        if not items:
            return []
        texts = ["query: " + t + ("\n" + x[:TEXT_CHARS] if x else "") for t, x in items]
        emb = self.model.encode(texts, normalize_embeddings=True, batch_size=64)
        sims = emb @ self.protos.T
        out = []
        for row in sims:
            first, second = row.argsort()[::-1][:2]
            ok = row[first] - row[second] >= MARGIN
            out.append((self.tops[int(first)]["id"],) if ok else ())
        return out

    def classify(self, title: str, text: str) -> tuple[str, ...]:
        return self.classify_many([(title, text)])[0]
