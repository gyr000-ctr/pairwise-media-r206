
"""流式记录解析（现象：换一种切块方式，解析结果就变）。"""

_STATS = {"touches": 0, "peak": 0}


def reset_stats():
    _STATS["touches"] = 0
    _STATS["peak"] = 0


def stats():
    return dict(_STATS)


def parse(chunks):
    """chunks: 字节块的迭代器，块边界任意。返回解析出的记录列表。"""
    raise NotImplementedError
