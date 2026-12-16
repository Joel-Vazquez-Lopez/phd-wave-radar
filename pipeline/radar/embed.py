"""Meaning vectors for the site's interest matching.

File format (little endian): uint32 n, uint32 dim, n float32 scales, then n*dim int8.
Vector i ≈ int8 row i * scale i. Order = positions.json order.
"""
from __future__ import annotations

import json
import struct
from pathlib import Path

import numpy as np

from radar.schema import Position

MODEL = "intfloat/multilingual-e5-small"


def load_model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL, device="cpu")


def passage(p: Position) -> str:
    return "passage: " + p.title_en + "\n" + p.snippet_en


def quantize(v: np.ndarray) -> tuple[np.ndarray, float]:
    scale = float(np.abs(v).max()) / 127 or 1.0
    return np.round(v / scale).astype(np.int8), scale


def write_embeddings(ps: list[Position], path: Path, model) -> None:
    vecs = model.encode([passage(p) for p in ps], normalize_embeddings=True, batch_size=64) if ps else np.zeros((0, 384))
    n, dim = len(ps), (vecs.shape[1] if len(ps) else 384)
    qs, scales = zip(*(quantize(v) for v in vecs)) if n else ((), ())
    with open(path, "wb") as f:
        f.write(struct.pack("<II", n, dim))
        f.write(np.array(scales, dtype="<f4").tobytes())
        f.write(np.array(qs, dtype=np.int8).tobytes())


def read_embeddings(path: Path) -> np.ndarray:
    b = Path(path).read_bytes()
    n, dim = struct.unpack("<II", b[:8])
    scales = np.frombuffer(b, dtype="<f4", count=n, offset=8)
    q = np.frombuffer(b, dtype=np.int8, count=n * dim, offset=8 + 4 * n).reshape(n, dim)
    return q.astype(np.float32) * scales[:, None]


def write_field_embeddings(taxonomy: list[dict], path: Path, model) -> None:
    texts = ["passage: " + f["label"] + ": " + ", ".join(f["keywords"]["en"]) for f in taxonomy]
    vecs = model.encode(texts, normalize_embeddings=True)
    Path(path).write_text(json.dumps({"dim": int(vecs.shape[1]),
                                      "fields": {f["id"]: [round(float(x), 5) for x in v] for f, v in zip(taxonomy, vecs)}}))
