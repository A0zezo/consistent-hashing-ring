import pytest

from ring import HashRing


def test_lookup_is_deterministic():
    ring = HashRing(["a", "b", "c"], virtual_nodes=50)
    assert ring.get_node("user-1") == ring.get_node("user-1")
    assert ring.get_node("user-1") in {"a", "b", "c"}


def test_single_node_owns_everything():
    ring = HashRing(["only"])
    assert all(ring.get_node(f"k{i}") == "only" for i in range(200))


def test_empty_ring_raises():
    with pytest.raises(ValueError):
        HashRing().get_node("k")


def test_adding_a_node_moves_about_one_third_of_keys():
    keys = [f"key{i}" for i in range(20000)]
    ring = HashRing(["a", "b", "c"], virtual_nodes=200)
    before = {key: ring.get_node(key) for key in keys}
    ring.add_node("d")
    moved = sum(1 for key in keys if ring.get_node(key) != before[key])
    share = moved / len(keys)
    assert 0.15 < share < 0.35          # ideal is 1/4 with four nodes


def test_removing_a_node_only_moves_its_own_keys():
    keys = [f"key{i}" for i in range(20000)]
    ring = HashRing(["a", "b", "c", "d"], virtual_nodes=200)
    before = {key: ring.get_node(key) for key in keys}
    ring.remove_node("c")
    for key in keys:
        if before[key] != "c":
            assert ring.get_node(key) == before[key]
    assert "c" not in ring.nodes


def test_duplicate_add_and_unknown_remove():
    ring = HashRing(["a"])
    ring.add_node("a")
    assert len(ring) == 1
    with pytest.raises(KeyError):
        ring.remove_node("zzz")


def test_more_virtual_nodes_even_out_the_load():
    keys = [f"key{i}" for i in range(20000)]
    spreads = {}
    for virtual_nodes in (1, 100):
        ring = HashRing([f"node{i}" for i in range(5)], virtual_nodes=virtual_nodes)
        load = ring.load(keys)
        spreads[virtual_nodes] = max(load.values()) - min(load.values())
    assert spreads[100] < spreads[1]
    assert spreads[100] < 0.1


def test_distribution_counts_every_key():
    ring = HashRing(["a", "b"], virtual_nodes=50)
    keys = [f"k{i}" for i in range(500)]
    counts = ring.distribution(keys)
    assert sum(counts.values()) == 500
    assert set(counts) == {"a", "b"}


def test_validation():
    with pytest.raises(ValueError):
        HashRing(["a"], virtual_nodes=0)
    with pytest.raises(TypeError):
        HashRing().add_node("")
