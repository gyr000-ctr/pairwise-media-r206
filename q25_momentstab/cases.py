
"""输入构造：公开构造 3 个，验收侧另有 2 个未公开构造。"""
import math
import random
from fractions import Fraction

#: 公开构造
PUBLIC = ("offset", "scatter", "short")


def sample(case="offset", seed=5):
    """公开构造：大偏移小波动、量级散开、少量样本。"""
    rnd = random.Random(seed)
    if case == "offset":
        return [1e8 + rnd.randrange(-8, 9) * 0.25 for _ in range(36)]
    if case == "scatter":
        return [rnd.uniform(-500.0, 500.0) for _ in range(30)]
    if case == "short":
        return [2.5, 2.75, 3.5, 1.25, 4.0, 0.5, 3.25, 2.0, 5.5]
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
    m4 = sum(x ** 4 for x in d) / n
    f2 = float(m2)
    return (float(mu), math.sqrt(f2), float(m3) / f2 ** 1.5, float(m4) / (f2 * f2))


def hidden(case="zoom", seed=51):
    """未公开构造 2 个：极小波动、超大偏移。"""
    rnd = random.Random(seed)
    if case == "zoom":
        return [1e8 + rnd.randrange(-40, 41) * 1e-6 for _ in range(28)]
    if case == "shift":
        return [1e11 + rnd.randrange(-9, 10) * 1e4 for _ in range(24)]
    raise ValueError(case)
