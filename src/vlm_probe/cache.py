"""Content-addressed embedding cache shared across runs.

Layout: <root>/<namespace digest>/namespace.json + shard-<uuid>.npz files.
The namespace holds everything that can change an embedding (resolved checkpoint revision,
preprocessing, device type, library versions, cache format). Anything that differs gets a
new directory, so stale vectors are never reused. Keys are content hashes: image file SHA-256
or prompt-text SHA-256. Shards are written atomically after each chunk, so an interrupted run
resumes from the last completed chunk.
"""
import hashlib
import io
import json
import os
import uuid
from pathlib import Path

import numpy as np

FORMAT = 1  # bump whenever encoding code changes in a way the namespace does not capture


def canonical(obj):
    return json.loads(json.dumps(obj, sort_keys=True, default=str))


def digest(obj):
    return hashlib.sha256(json.dumps(canonical(obj), sort_keys=True).encode()).hexdigest()


def text_key(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class EmbeddingCache:
    def __init__(self, root, namespace):
        self.namespace = canonical({"format": FORMAT, **namespace})
        self.key = digest(self.namespace)
        self.dir = Path(root) / self.key
        self.dir.mkdir(parents=True, exist_ok=True)
        meta = self.dir / "namespace.json"
        if meta.exists():
            if json.loads(meta.read_text(encoding="utf-8")) != self.namespace:
                raise ValueError(f"Cache namespace mismatch in {self.dir}")
        else:
            _atomic_write(meta, json.dumps(self.namespace, ensure_ascii=False, indent=2,
                                           sort_keys=True).encode("utf-8"))
        self.store = {}
        for shard in sorted(self.dir.glob("shard-*.npz")):
            with np.load(shard) as data:
                keys, vectors = data["keys"].tolist(), data["vectors"]
            if len(keys) != len(vectors) or vectors.ndim != 2:
                raise ValueError(f"Corrupt cache shard: {shard}")
            self._check_dim(vectors, shard)
            self.store.update(zip(keys, vectors))

    def _check_dim(self, vectors, where):
        if self.store and vectors.shape[1] != len(next(iter(self.store.values()))):
            raise ValueError(f"Embedding dim mismatch in {where}")

    def put(self, keys, vectors):
        vectors = np.asarray(vectors, dtype=np.float32)
        if len(keys) != len(vectors):
            raise ValueError("keys and vectors differ in length")
        self._check_dim(vectors, self.dir)
        buffer = io.BytesIO()  # file object: np.savez must not append its own suffix
        np.savez(buffer, keys=np.array(keys), vectors=vectors)
        _atomic_write(self.dir / f"shard-{uuid.uuid4().hex}.npz", buffer.getvalue())
        self.store.update(zip(keys, vectors))


def _atomic_write(path, content):
    tmp = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    with open(tmp, "wb") as f:
        f.write(content)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def encode_cached(keys, items, encode, cache, chunk):
    """Return vectors in `keys` order, encoding only keys the cache lacks, chunk by chunk."""
    if cache is None:
        return encode(items), {"hits": 0, "encoded": len(items)}
    todo, seen = [], set()
    for i, key in enumerate(keys):
        if key not in cache.store and key not in seen:
            seen.add(key)
            todo.append(i)
    print(f"Cache {cache.key[:12]}: {len(keys) - len(todo)} hits, {len(todo)} to encode",
          flush=True)
    for start in range(0, len(todo), chunk):
        part = todo[start:start + chunk]
        cache.put([keys[i] for i in part], encode([items[i] for i in part]))
    vectors = np.stack([cache.store[k] for k in keys]) if keys else np.zeros((0, 0), np.float32)
    return vectors, {"hits": len(keys) - len(todo), "encoded": len(todo)}
