"""What a node change costs on a ring compared with modulo hashing."""
import hashlib
import time

from ring import HashRing

KEYS = [f"session-{i}" for i in range(50000)]


def modulo_owner(key, nodes):
    digest = hashlib.blake2b(key.encode(), digest_size=8).digest()
    return nodes[int.from_bytes(digest, "little") % len(nodes)]


print("keys that change owner when a node joins (ideal is 1/(n+1))")
print(f"{'nodes':>7}{'virtual':>9}{'ring moved':>12}{'modulo moved':>14}")
for count in (3, 5):
    nodes = [f"node{i}" for i in range(count)]
    for virtual in (1, 100):
        ring = HashRing(nodes, virtual_nodes=virtual)
        before = {key: ring.get_node(key) for key in KEYS}
        ring.add_node(f"node{count}")
        ring_share = sum(1 for key in KEYS if ring.get_node(key) != before[key]) / len(KEYS)

        before_mod = {key: modulo_owner(key, nodes) for key in KEYS}
        after_mod = {key: modulo_owner(key, nodes + [f"node{count}"]) for key in KEYS}
        mod_share = sum(1 for key in KEYS if after_mod[key] != before_mod[key]) / len(KEYS)
        print(f"{count:>7}{virtual:>9}{ring_share:>11.1%}{mod_share:>13.1%}")

print()
print("load spread across five nodes with 50,000 keys")
print(f"{'virtual nodes':>14}{'min share':>11}{'max share':>11}{'spread':>9}")
for virtual in (1, 10, 100, 500):
    ring = HashRing([f"node{i}" for i in range(5)], virtual_nodes=virtual)
    load = ring.load(KEYS)
    print(f"{virtual:>14}{min(load.values()):>10.1%}{max(load.values()):>11.1%}"
          f"{max(load.values()) - min(load.values()):>9.1%}")

print()
print("removing a node only moves the keys it owned")
ring = HashRing([f"node{i}" for i in range(4)], virtual_nodes=200)
before = {key: ring.get_node(key) for key in KEYS}
ring.remove_node("node2")
moved = sum(1 for key in KEYS if ring.get_node(key) != before[key])
stranded = sum(1 for key in KEYS if before[key] == "node2")
print(f"  moved {moved} keys, exactly the {stranded} that were on node2: {moved == stranded}")

t0 = time.perf_counter()
for key in KEYS:
    ring.get_node(key)
print(f"  lookups: {len(KEYS) / (time.perf_counter() - t0) / 1000:.0f}k per second")
