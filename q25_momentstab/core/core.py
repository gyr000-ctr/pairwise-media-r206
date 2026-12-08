
"""形状指标（现象：整体缩放后结果变形，大偏移小波动时完全失真）。

稳定做法：
1. 第一遍只用 O(1) 标量，用 Fraction 精确求出 min / max / 总和（浮点值都是
   二进制有理数，精确表示不损失任何信息）。由此得到：
   - 定点中心 S = (min + max)/2；
   - 尺度 R = 2 的整数次幂，取半极差附近（用精确的 floor(log2) 决定指数）；
   - 精确均值 mean = 总和 / n（最后一次性正确舍入成 float）。
2. 第二遍把每个 x 归一化为 y = (x - S)/R，围绕精确的 y 均值累加 Σ(y-μ)²、Σ(y-μ)³。
   归一化后偏差被放大到 O(1)，浮动点误差相对 m2、m3 只有 ~1e-16 量级。
3. 反推：std = R·sqrt(E[(y-μ)²])，skew = E[(y-μ)³]/E[(y-μ)²]^{3/2}
   （R 是缩放因子，在偏度里三次方上下相消）。S、R 都随整体缩放同比变化
   （R 就是 2 的幂，指数按比例平移），所以 y 完全不变 —— 三个指标对 1e±20 缩放
   结构性一致，mean 由精确总和直接得到。

元素只被顺序扫描两遍（visits = 2n ≤ 5n），除 O(1) 标量外不留辅助缓冲
（peak = 0 ≤ 0.5n）。
"""

import math
from fractions import Fraction

__all__ = ["shape", "reset_stats", "stats"]

_STATS = {"visits": 0, "peak": 0}


def reset_stats():
    _STATS["visits"] = 0
    _STATS["peak"] = 0


def stats():
    return dict(_STATS)


def _to_fraction(v):
    """把元素精确转成 Fraction；不接受非有限实数。"""
    if isinstance(v, bool):
        return Fraction(int(v))
    try:
        return Fraction(v)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("元素不是有限实数: %r" % (v,)) from exc


def _floor_log2(fr):
    """精确求 floor(log2(fr))，fr > 0（不经过浮点，避免上下溢出）。"""
    p, q = fr.numerator, fr.denominator
    e = p.bit_length() - q.bit_length()
    if e >= 0:
        if p < (q << e):
            e -= 1
    else:
        if (p << -e) < q:
            e -= 1
    return e


def _check_sequence(values):
    try:
        n = len(values)
    except TypeError as exc:
        raise TypeError("shape 需要一个可重复遍历的序列（支持 len）") from exc
    if n < 2:
        raise ValueError("至少需要 2 个元素")
    return n


def shape(values):
    """values: 一维数值序列。返回 (均值, 标准差, 偏度)。"""
    n = _check_sequence(values)

    # 第一遍：精确的 min / max / 总和（O(1) 标量）。
    it = iter(values)
    f = _to_fraction(next(it))
    lo = hi = total = f
    _STATS["visits"] += 1
    for v in it:
        f = _to_fraction(v)
        total += f
        if f < lo:
            lo = f
        elif f > hi:
            hi = f
        _STATS["visits"] += 1

    if lo == hi:
        raise ValueError("常数序列的方差为 0，标准差/偏度无定义")

    # 定点中心、2 的幂尺度、精确均值（全部精确/正确舍入）。
    center = (lo + hi) / 2
    half_range = (hi - lo) / 2
    e = max(_floor_log2(half_range), -1074)  # 防止 2**e 下溢为 0
    scale = math.ldexp(1.0, e)
    scale_f = Fraction(scale)  # 2 的幂，浮点表示精确

    fn = float(n)
    mu = float((total / n - center) / scale_f)  # y 的均值，正确舍入

    # 第二遍：归一化后的中心矩。
    s2 = s3 = 0.0
    for v in values:
        d = float((_to_fraction(v) - center) / scale_f) - mu
        s2 += d * d
        s3 += d * d * d
        _STATS["visits"] += 1

    m2 = s2 / fn
    if not m2 > 0.0:
        raise ValueError("序列方差为 0（或小于浮点可分辨范围）")
    sd_y = math.sqrt(m2)
    m3 = s3 / fn

    mean = float(total / n)  # 精确均值，一次正确舍入
    std = scale * sd_y
    skew = m3 / (sd_y * sd_y * sd_y)
    return (mean, std, skew)
