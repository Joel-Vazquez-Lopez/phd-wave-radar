import struct

import numpy as np

from radar.embed import quantize, read_embeddings, write_embeddings
from tests.test_schema import make


class FakeModel:
    def encode(self, texts, normalize_embeddings=True, batch_size=64):
        v = np.array([[len(t), 1.0, -2.0] for t in texts], dtype=np.float32)
        return v / np.linalg.norm(v, axis=1, keepdims=True)


def test_quantize_keeps_direction():
    rng = np.random.default_rng(0)
    v = rng.normal(size=384).astype(np.float32)
    q, scale = quantize(v)
    back = q.astype(np.float32) * scale
    cos = float(v @ back / (np.linalg.norm(v) * np.linalg.norm(back)))
    assert q.dtype == np.int8 and cos >= 0.99


def test_file_round_trip(tmp_path):
    ps = [make(id="a", title_en="PhD in NLP"), make(id="b", title_en="PhD")]
    path = tmp_path / "e.bin"
    write_embeddings(ps, path, FakeModel())
    n, dim = struct.unpack("<II", path.read_bytes()[:8])
    assert (n, dim) == (2, 3)
    vecs = read_embeddings(path)
    assert vecs.shape == (2, 3)
    assert np.allclose(vecs, FakeModel().encode(["x"] * 0 + ["passage: PhD in NLP\nkort text", "passage: PhD\nkort text"]), atol=0.02)
