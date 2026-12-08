
"""形状指标（现象：整体缩放后结果变形，大偏移小波动时完全失真）。"""

_STATS = {"visits": 0, "peak": 0}


def reset_stats():
    _STATS["visits"] = 0
    _STATS["peak"] = 0


def stats():
    return dict(_STATS)


def shape(values):
    """values: 一维数值序列。返回 (均值, 标准差, 偏度, 峰度)。"""
    raise NotImplementedError
