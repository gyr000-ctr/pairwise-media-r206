
"""多段梯度累积（现象：按 1/4/16 段累积，三次结果互相对不上）。"""

_STATS = {"adds": 0, "peak": 0}


def reset_stats():
    _STATS["adds"] = 0
    _STATS["peak"] = 0


def stats():
    return dict(_STATS)


def accumulate(micro, group=1):
    """micro: 每段微批的梯度（等长列表）；group: 分段累积的段数。返回合成后的梯度。"""
    raise NotImplementedError
