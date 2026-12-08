
"""批内池化（现象：换个样本顺序，池化结果就跟着变）。"""

_STATS = {"adds": 0, "visits": 0}


def reset_stats():
    _STATS["adds"] = 0
    _STATS["visits"] = 0


def stats():
    return dict(_STATS)


def pool(vectors):
    """vectors: 批内每个样本的向量（等长）。返回逐分量的平均。"""
    raise NotImplementedError
