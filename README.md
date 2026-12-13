# consistent-hashing-ring

A consistent hashing ring with virtual nodes. Keys and nodes share one 64-bit circle, a key belongs
to the first node at or after it, and adding or removing a node moves only the arc that node owns.

## Layout

```
ring/hashring.py     HashRing with add/remove, lookup, distribution and load
tests/test_hashring.py 9 tests: determinism, key movement, load balance, validation
demo.py             the runs whose output is below
```

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Real output

`python demo.py`:

```
keys that change owner when a node joins (ideal is 1/(n+1))
  nodes  virtual  ring moved  modulo moved
      3        1      12.7%        74.7%
      3      100      28.0%        74.7%
      5        1      20.5%        83.3%
      5      100      16.3%        83.3%

load spread across five nodes with 50,000 keys
 virtual nodes  min share  max share   spread
             1      0.6%      35.2%    34.6%
            10     13.8%      28.8%    15.0%
           100     18.2%      20.9%     2.8%
           500     18.8%      20.4%     1.7%

removing a node only moves the keys it owned
  moved 12396 keys, exactly the 12396 that were on node2: True
  lookups: 859k per second
```

`python -m pytest -q`:

```
9 passed in 0.16s
```

## What the numbers say

- Adding a fourth node to three moves 12.7 percent of keys with one virtual node per node, and 28.0
  percent with 100, against the ideal 25 percent. Modulo hashing moves 74.7 percent: nearly every key.
- With five nodes the gap is the same shape: 16 to 20 percent moved on the ring against 83 percent
  with modulo.
- Virtual nodes fix the load spread, not the movement: one virtual node per node gives shares from
  0.6 to 35.2 percent across five nodes, 100 virtual nodes narrows that to 18.2 to 20.9 percent, and
  500 to 18.8 to 20.4 percent.
- Removing a node moves exactly the keys it owned: 12,396 of 50,000, the same count the node held.
- Lookups run at about 859k per second, which is a bisect over a list of positions.

## Limits

- In memory and single process. Real use needs the ring shared and the membership changes agreed
  (gossip or a coordination service), which is where the hard parts are.
- No replication factor, no weighted nodes, no bounded loads, no rebalancing protocol.
- The 64-bit blake2b hash is slower than a non-cryptographic hash; the lookup number reflects that.
- Node names are hashed as given, so renaming a node reshuffles its keys.
