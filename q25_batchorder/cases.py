
"""输入构造：按种子生成极端动态范围的批与多种顺序，验收侧另有未公开构造（hidden）。"""
import math
import random


def batch(seed=3, n=16, L=24):
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        vec = []
        for _i in range(L):
            r = rnd.random()
            if r < 0.30:
                vec.append(1e16 * rnd.choice((-1.0, 1.0)))
            elif r < 0.72:
                vec.append(rnd.choice((-1.0, 1.0)))
            else:
                vec.append(rnd.choice((-8.0, -4.0, -1.0, 2.0, 5.0, 8.0)))
        out.append(vec)
    return out


def orders(seed=5, n=16):
    rnd = random.Random(seed)
    out = [list(range(n)), list(range(n - 1, -1, -1))]
    for _ in range(3):
        p = list(range(n))
        rnd.shuffle(p)
        out.append(p)
    out.append([i for i in range(0, n, 2)] + [i for i in range(1, n, 2)])
    return out


def mean_exact(vectors):
    L = len(vectors[0])
    n = len(vectors)
    return [math.fsum(v[i] for v in vectors) / n for i in range(L)]


def hidden(seed=202):
    rnd = random.Random(seed)
    return batch(seed=seed, n=8 + rnd.randrange(0, 17), L=8 + rnd.randrange(0, 33))
