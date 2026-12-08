
"""批内池化（现象：换个样本顺序，池化结果就跟着变）。

做法：把每个有限 float 精确放大成整数（所有 float 都是 2^-1074 的整数倍），
在整数定点累加器上逐分量累加。整数加法精确且无结合律误差，因此
- 结果与样本顺序完全无关（逐位一致）；
- 单趟遍历，每个元素只读一次；
- 每个元素只往累加器上做一次加法；
- 累加完只需一次舍入即可得到正确舍入的精确和（与 math.fsum 逐位相同），
  再除以 n 即得各分量的平均。
"""

import math

_UNIT = 1 << 1074  # 所有有限 float 都是 2^-1074 = 1/_UNIT 的整数倍
_STATS = {"adds": 0, "visits": 0}


def reset_stats():
    _STATS["adds"] = 0
    _STATS["visits"] = 0


def stats():
    return dict(_STATS)


def _scaled(x):
    """把数值 x 精确写成 num * 2^-1074 的整数 num。"""
    num, den = x.as_integer_ratio()
    # den 必为 2 的幂，(den.bit_length() - 1) 即 log2(den)
    return num << (1074 - (den.bit_length() - 1))


def pool(vectors):
    """vectors: 批内每个样本的向量（等长）。返回逐分量的平均。

    每个元素恰好被读取一次、恰好向累加器做一次加法；累加器为精确整数，
    所以任意样本顺序都得到同一个（正确舍入的）结果。
    """
    rows = list(vectors)
    if not rows:
        return []
    n = len(rows)
    L = len(rows[0])
    for row in rows:
        if len(row) != L:
            raise ValueError("批内向量长度不一致")

    acc = [0] * L
    visits = 0
    adds = 0
    for row in rows:               # 单趟：行优先，逐元素只访问一次
        for i in range(L):
            acc[i] += _scaled(row[i])
            visits += 1
            adds += 1

    _STATS["visits"] += visits
    _STATS["adds"] += adds

    # 每个分量：整数和 -> 一次舍入得到正确舍入的和 -> 除以 n
    return [acc[i] / _UNIT / n for i in range(L)]
