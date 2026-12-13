"""Consistent hashing with virtual nodes.

Keys and nodes are placed on the same 64-bit circle. A key belongs to the first node
at or after it, so adding or removing a node moves only the keys in the arc it owns
instead of reshuffling everything. Virtual nodes even out the arc sizes.
"""
from __future__ import annotations

import bisect
import hashlib


def _hash64(text: str, salt: str = "") -> int:
    digest = hashlib.blake2b(f"{salt}:{text}".encode(), digest_size=8).digest()
    return int.from_bytes(digest, "little")


class HashRing:
    def __init__(self, nodes=(), virtual_nodes: int = 100):
        if virtual_nodes < 1:
            raise ValueError("virtual_nodes must be at least 1")
        self.virtual_nodes = virtual_nodes
        self.nodes: set[str] = set()
        self._ring: list[tuple[int, str]] = []
        self._positions: list[int] = []
        for node in nodes:
            self.add_node(node)

    # ---------- topology ----------
    def add_node(self, node: str) -> "HashRing":
        if not isinstance(node, str) or not node:
            raise TypeError("node names must be non-empty strings")
        if node in self.nodes:
            return self
        self.nodes.add(node)
        for i in range(self.virtual_nodes):
            position = _hash64(node, salt=str(i))
            bisect.insort(self._ring, (position, node))
        self._positions = [position for position, _ in self._ring]
        return self

    def remove_node(self, node: str) -> "HashRing":
        if node not in self.nodes:
            raise KeyError(f"unknown node {node!r}")
        self.nodes.discard(node)
        self._ring = [(position, name) for position, name in self._ring if name != node]
        self._positions = [position for position, _ in self._ring]
        return self

    # ---------- lookup ----------
    def get_node(self, key: str) -> str:
        if not self._ring:
            raise ValueError("the ring is empty")
        position = _hash64(key, salt="key")
        index = bisect.bisect_left(self._positions, position)
        if index == len(self._positions):
            index = 0
        return self._ring[index][1]

    def distribution(self, keys) -> dict[str, int]:
        counts: dict[str, int] = {node: 0 for node in self.nodes}
        for key in keys:
            counts[self.get_node(key)] += 1
        return counts

    def load(self, keys) -> dict[str, float]:
        counts = self.distribution(keys)
        total = sum(counts.values())
        return {node: (count / total if total else 0.0) for node, count in counts.items()}

    def __len__(self):
        return len(self.nodes)

    def __repr__(self):
        return f"HashRing(nodes={sorted(self.nodes)}, virtual_nodes={self.virtual_nodes})"
