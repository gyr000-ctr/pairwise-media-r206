
"""输入构造：按种子生成大偏移小波动样本与缩放副本，验收侧另有未公开构造（hidden）。"""
import math
import random
from fractions import Fraction


def sample(seed=5, n=64, base=1e8, spread=8):
    rnd = random.Random(seed)
    return [base + rnd.randrange(-spread, spread + 1) * 0.25 for _ in range(n)]


def scaled(values, c):
    return [v * c for v in values]


def shape_exact(values):
    fs = [Fraction(v) for v in values]
    n = len(fs)
    mu = sum(fs) / n
    d = [x - mu for x in fs]
    m2 = sum(x * x for x in d) / n
    m3 = sum(x * x * x for x in d) / n
    m4 = sum(x ** 4 for x in d) / n
    f2 = float(m2)
    return (float(mu), math.sqrt(f2), float(m3) / f2 ** 1.5, float(m4) / (f2 * f2))


def hidden(seed=505):
    rnd = random.Random(seed)
    return sample(seed=seed, n=16 + rnd.randrange(0, 80),
                  base=10.0 ** (3 + rnd.randrange(0, 6)),
                  spread=2 + rnd.randrange(0, 14))
