
"""词频统计（现象：逐个词计数太慢，一次性把词全切出来又吃内存）。"""
import re

_STATS = {"peak_bytes": 0, "uniq": 0, "tokens": 0}
_WORD = re.compile(r"[0-9A-Za-z_]+")


def reset_stats():
    _STATS["peak_bytes"] = 0
    _STATS["uniq"] = 0
    _STATS["tokens"] = 0


def stats():
    return dict(_STATS)


def baseline(text):
    """基准实现（保持原样，语义与要求一致）：对每个不同的词逐个统计出现次数。"""
    toks = _WORD.findall(text)
    freq = {}
    for w in set(toks):
        freq[w] = toks.count(w)
    return freq


def counts(text, k=20):
    """返回按次数降序、次数相同按词升序的前 k 个 (词, 次数)。"""
    raise NotImplementedError
