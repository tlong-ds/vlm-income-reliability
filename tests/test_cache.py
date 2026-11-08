import json

import numpy as np
import pytest

from vlm_probe.cache import EmbeddingCache, encode_cached


def test_cache_persists_across_instances_and_separates_namespaces(tmp_path):
    cache = EmbeddingCache(tmp_path, {"revision": "a"})
    cache.put(["k1", "k2"], np.eye(2, 3))
    again = EmbeddingCache(tmp_path, {"revision": "a"})
    np.testing.assert_array_equal(again.store["k2"], [0, 1, 0])
    assert EmbeddingCache(tmp_path, {"revision": "b"}).store == {}
    assert not list(tmp_path.rglob("*.tmp"))


def test_tampered_namespace_and_dim_mismatch_are_rejected(tmp_path):
    cache = EmbeddingCache(tmp_path, {"revision": "a"})
    cache.put(["k1"], np.ones((1, 3)))
    with pytest.raises(ValueError, match="dim mismatch"):
        cache.put(["k2"], np.ones((1, 4)))
    (cache.dir / "namespace.json").write_text(json.dumps({"revision": "b"}))
    with pytest.raises(ValueError, match="namespace mismatch"):
        EmbeddingCache(tmp_path, {"revision": "a"})


def test_encode_cached_skips_known_and_duplicate_keys(tmp_path):
    cache = EmbeddingCache(tmp_path, {"revision": "a"})
    cache.put(["a"], [[1.0, 0.0]])
    calls = []

    def encode(items):
        calls.append(list(items))
        return np.array([[0.0, float(len(i))] for i in items])

    vectors, stats = encode_cached(["a", "bb", "bb", "ccc"], ["a", "bb", "bb", "ccc"], encode,
                                   cache, chunk=1)
    assert calls == [["bb"], ["ccc"]]
    assert stats == {"hits": 2, "encoded": 2}
    np.testing.assert_array_equal(vectors, [[1, 0], [0, 2], [0, 2], [0, 3]])
