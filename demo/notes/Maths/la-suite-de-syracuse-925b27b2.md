---
id: 925b27b2
titre: La suite de Syracuse
carnet: Maths
tags: maths/curiosite
cree: 2024-02-11T22:10:00Z
modifie: 2024-02-12T08:00:00Z
source: demo
---

On part d'un entier. S'il est pair, on le divise par deux ; sinon, on le multiplie par trois et on ajoute un. On recommence.

```python
def syracuse(n):
    suite = [n]
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        suite.append(n)
    return suite
```

| Départ | Étapes avant 1 |
|---|---|
| 6 | 8 |
| 7 | 16 |
| 27 | 111 |

Personne n'a jamais prouvé que la suite retombe toujours sur 1. Pourquoi une règle si simple résiste-t-elle autant ?
