
"""输入构造：按种子生成变长记录流与多套切分方案，验收侧另有未公开构造（hidden）。"""
import random

_ALPHA = "abcdefghijklmnopqrstuvwxyz"


def records(seed=13, n=64):
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        name = "".join(rnd.choice(_ALPHA) for _ in range(rnd.randrange(1, 9)))
        out.append((name, rnd.randrange(-1000, 1000)))
    return out


def encode(recs):
    return b"".join(("%s,%d\n" % (name, val)).encode("ascii") for name, val in recs)


def stream(seed=13, n=64):
    return encode(records(seed, n))


def expected(data):
    out = []
    for line in data.split(b"\n"):
        if not line:
            continue
        name, _, val = line.partition(b",")
        out.append((name.decode("ascii"), int(val)))
    return out


def chunkings(data, sizes=(1, 3, 7, 64)):
    out = []
    for size in sizes:
        out.append([data[i:i + size] for i in range(0, len(data), size)])
    out.append([data])
    rnd = random.Random(29)
    ragged = []
    i = 0
    while i < len(data):
        k = rnd.randrange(1, 40)
        ragged.append(data[i:i + k])
        i += k
    out.append(ragged)
    return out


def max_record(data):
    return max(len(x) for x in data.split(b"\n") if x) + 1


def hidden(seed=303):
    rnd = random.Random(seed)
    return stream(seed=seed, n=16 + rnd.randrange(0, 120))
