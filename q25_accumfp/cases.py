
"""输入构造：按种子生成极端动态范围的微批梯度，验收侧另有未公开构造（hidden）。"""
import math
import random


def accum(seed=7, n=12, L=48):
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


def total_exact(micro):
    L = len(micro[0])
    return [math.fsum(v[i] for v in micro) for i in range(L)]


def hidden(seed=101):
    rnd = random.Random(seed)
    n = 8 + rnd.randrange(0, 13)
    L = 16 + rnd.randrange(0, 40)
    return accum(seed=seed, n=n, L=L)
