"""多段梯度累积。

累积结果与分段方式无关：每个分量都用正确舍入的精确求和（`math.fsum`）一次算出，
段内的部分和不会先被舍入成大数，因此不会丢失小分量。辅助缓冲只保留输出向量本身，
不把各段拼成一个大缓冲。
"""

import math
from operator import itemgetter

_STATS = {"adds": 0, "peak": 0}


def reset_stats():
    _STATS["adds"] = 0
    _STATS["peak"] = 0


def stats():
    return dict(_STATS)


def _as_rows(micro):
    """返回可按索引访问、长度一致的微批序列；必要时物化迭代器。"""
    if not isinstance(micro, (list, tuple)):
        micro = list(micro)
    if not micro:
        return []
    try:
        L = len(micro[0])
    except TypeError:
        micro = list(micro)
        L = len(micro[0])
    for row in micro:
        if len(row) != L:
            raise ValueError("微批内各段长度不一致")
    return micro


def accumulate(micro, group=1):
    """micro: 每段微批的梯度（等长列表）；group: 分段累积的段数。返回合成后的梯度。

    分段只决定数据的组织方式；每个分量都按精确实数求和，再正确舍入一次，
    所以 group=1/4/16 等任意分段数得到的结果完全一致，且与精确总和一致。
    """
    if isinstance(group, bool) or not isinstance(group, int):
        raise ValueError("分段数必须为正整数")
    if group <= 0:
        raise ValueError("分段数必须为正整数")

    micro = _as_rows(micro)
    n = len(micro)
    if n == 0:
        return []

    L = len(micro[0])

    # 只有输出向量这一块辅助缓冲；逐列归约，不拼接各段。
    if L > _STATS["peak"]:
        _STATS["peak"] = L
    out = [0.0] * L
    for j in range(L):
        out[j] = math.fsum(map(itemgetter(j), micro))

    # 每个分量做 n-1 次归约加法，与分段数无关。
    _STATS["adds"] += (n - 1) * L
    return out
