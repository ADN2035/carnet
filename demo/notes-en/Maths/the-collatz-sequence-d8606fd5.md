---
id: d8606fd5
titre: The Collatz sequence
carnet: Maths
tags: maths/curiosity
cree: 2024-02-11T22:10:00Z
modifie: 2024-02-12T08:00:00Z
source: demo
---

Start from a whole number. If it is even, divide it by two; otherwise, multiply it by three and add one. Repeat.

```python
def collatz(n):
    sequence = [n]
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        sequence.append(n)
    return sequence
```

| Start | Steps before 1 |
|---|---|
| 6 | 8 |
| 7 | 16 |
| 27 | 111 |

Nobody has ever proved that the sequence always falls back to 1. Why does such a simple rule resist so much?
