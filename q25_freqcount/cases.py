
"""输入构造：按种子生成语料（词表固定、分隔符混杂），验收侧另有未公开构造（hidden）。"""
import random
import re

_STEMS = ["alpha", "beta", "gamma", "delta", "omega", "sigma", "kappa", "lambda",
          "theta", "zeta", "nabla", "tensor", "buffer", "kernel", "stream",
          "parser", "vector", "matrix", "moment", "grad"]
_WORD = re.compile(r"[0-9A-Za-z_]+")


def vocab(size=300):
    return [_STEMS[i % len(_STEMS)] + str(i) for i in range(size)]


def corpus(seed=11, n_words=20000):
    rnd = random.Random(seed)
    words = vocab()
    parts = []
    for _ in range(n_words):
        parts.append(rnd.choice(words))
        r = rnd.random()
        if r < 0.06:
            parts.append("\n")
        elif r < 0.20:
            parts.append(" , ")
        elif r < 0.26:
            parts.append("; ")
        else:
            parts.append(" ")
    return "".join(parts)


def expected(text, k=20):
    freq = {}
    for w in _WORD.findall(text):
        freq[w] = freq.get(w, 0) + 1
    items = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))
    return items[:k]


def hidden(seed=404):
    rnd = random.Random(seed)
    return corpus(seed=seed, n_words=4000 + rnd.randrange(0, 24000))
