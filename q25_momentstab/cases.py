
"""输入构造：公开构造 2 个，验收侧另有 1 个未公开构造（缩放一致性）。"""
import math
import random
from fractions import Fraction

#: 公开构造
PUBLIC = ("offset", "scatter")


def sample(case="offset", seed=5):
    """公开构造：大偏移小波动、量级散开。"""
    rnd = random.Random(seed)
    if case == "offset":
        return [1e8 + rnd.randrange(-8, 9) * 0.25 for _ in range(36)]
    if case == "scatter":
        out = []
        for k in range(30):
            mag = (1e-3, 1.0, 1e3)[k % 3]
            out.append(mag * rnd.uniform(-1.0, 1.0))
        return out
    raise ValueError(case)


def scaled(values, c):
    return [v * c for v in values]


def shape_exact(values):
    fs = [Fraction(v) for v in values]
    n = len(fs)
    mu = sum(fs) / n
    d = [x - mu for x in fs]
    m2 = sum(x * x for x in d) / n
    m3 = sum(x * x * x for x in d) / n
    f2 = float(m2)
    return (float(mu), math.sqrt(f2), float(m3) / f2 ** 1.5)


def hidden(seed=51):
    """未公开构造 1 个：整体缩放到 1e±20 后三个指标仍须一致。"""
    rnd = random.Random(seed)
    return [1e8 + rnd.randrange(-40, 41) * 1e-3 for _ in range(28)]
