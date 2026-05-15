from __future__ import annotations

import hashlib
import math


class CodeEmbedder:
    def __init__(self, dimensions: int = 128) -> None:
        self._dimensions = dimensions

    def embed(self, text: str) -> list[float]:
        digest = hashlib.sha512(text.encode("utf-8")).hexdigest()
        raw = []
        step = len(digest) // self._dimensions
        if step == 0:
            step = 1
        for i in range(self._dimensions):
            chunk = digest[(i * step) % len(digest) : (i * step + 2) % len(digest) + 1]
            raw.append(int(chunk, 16) if chunk else 0)
        magnitude = math.sqrt(sum(v * v for v in raw)) or 1.0
        return [v / magnitude for v in raw]

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        return [self.embed(t) for t in texts]
