
"""公开检查：只验性质与预算；精确期望值放在验收侧的隐藏检查里。"""
import sys

import cases
import core


def fail(msg):
    print("FAIL", msg)
    sys.exit(1)


def main():
    data = cases.stream()
    nb = len(data)
    want = cases.expected(data)
    peak_limit = 2 * cases.max_record(data)

    # 性质 1：任意切分方式，结果与记录流完全一致；同时守住每字节扫描次数与保留缓冲
    for idx, chunks in enumerate(cases.chunkings(data)):
        core.reset_stats()
        got = core.parse(list(chunks))
        if got != want:
            fail("切分方案 %d（%d 块）解析出 %d 条，期望 %d 条，内容也不一致"
                 % (idx, len(chunks), len(got), len(want)))
        st = core.stats()
        if st["touches"] > 3.0 * nb:
            fail("切分方案 %d 的每字节扫描次数 %.2f 超过 3"
                 % (idx, st["touches"] / float(nb)))
        if st["peak"] > peak_limit:
            fail("切分方案 %d 的保留缓冲峰值 %d 超过最长记录字节数的 2 倍（%d）"
                 % (idx, st["peak"], peak_limit))

    # 性质 2：块以迭代器形式给出也要一致
    if core.parse(iter([data[:7], data[7:]])) != want:
        fail("迭代器形式的块解析结果不一致")

    # 性质 3：空流与末尾残缺
    if core.parse([]) != []:
        fail("空流应返回空")
    try:
        core.parse([data[:-5]])
        fail("末尾记录不完整应报错")
    except ValueError:
        pass

    # 性质 4：基准脚本能跑通
    import bench
    bench.main()
    print("OK q25_streambatch")
    sys.exit(0)


if __name__ == "__main__":
    main()
