"""流式记录解析：任意切块下结果一致。

记录格式：``name,value\\n``（变长，ASCII）。

不变量：
- ``buf`` 只保存最近一个换行符之后的残余字节（一条不完整记录的前缀），
  因此保留缓冲峰值 < 最长记录字节数，天然满足 2 倍上限。
- 每字节扫描次数：每个块只做一次换行符查找（+1），记录凑齐后做一次字段
  切分（+1），合计每字节最多 2 次，低于 3 次上限。
- 流结束时 ``buf`` 非空即末尾记录不完整，报错而不是静默丢弃。
"""

_STATS = {"touches": 0, "peak": 0}


def reset_stats():
    _STATS["touches"] = 0
    _STATS["peak"] = 0


def stats():
    return dict(_STATS)


def _parse_record(rec):
    name, _, val = rec.partition(b",")
    return (name.decode("ascii"), int(val))


def parse(chunks):
    """chunks: 字节块的迭代器，块边界任意。返回解析出的记录列表。"""
    out = []
    buf = bytearray()  # 保证不含 b"\n"：只保留最后一个换行符之后的部分
    for chunk in chunks:
        data = bytes(chunk)
        if not data:
            continue
        _STATS["touches"] += len(data)  # 本块的换行符扫描
        start = 0
        while True:
            i = data.find(b"\n", start)
            if i < 0:
                break
            if buf:
                rec = bytes(buf) + data[start:i]
                del buf[:]
            else:
                rec = data[start:i]
            _STATS["touches"] += len(rec)  # 字段切分扫描
            out.append(_parse_record(rec))
            start = i + 1
        if start < len(data):
            buf += data[start:]
            if len(buf) > _STATS["peak"]:
                _STATS["peak"] = len(buf)
    if buf:
        raise ValueError("流末尾记录不完整：残余 %d 字节" % len(buf))
    return out
