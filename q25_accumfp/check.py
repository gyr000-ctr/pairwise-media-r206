
"""公开检查：只验性质与预算；精确期望值放在验收侧的隐藏检查里。"""
import sys

import cases
import core


def fail(msg):
    print("FAIL", msg)
    sys.exit(1)


def close(a, b, tol):
    return len(a) == len(b) and all(abs(x - y) <= tol for x, y in zip(a, b))


def main():
    micro = cases.accum()
    n = len(micro)
    L = len(micro[0])
    exact = cases.total_exact(micro)

    # 性质 1：分段数 1 / 4 / 16 的结果都要贴着精确总和
    for group in (1, 4, 16):
        got = core.accumulate(micro, group)
        if not close(got, exact, 1e-9):
            fail("group=%d 与精确总和的最大偏差 %.3e 超过 1e-9"
                 % (group, max(abs(a - b) for a, b in zip(got, exact))))

    # 性质 2：插一段全零微批，结果不变
    padded = [micro[0]] + [[0.0] * L] + micro[1:]
    if not close(core.accumulate(padded, 4), exact, 1e-9):
        fail("插入全零微批后结果发生变化")

    # 性质 3：预算（加法次数、峰值辅助缓冲）
    core.reset_stats()
    core.accumulate(micro, 16)
    st = core.stats()
    if st["adds"] > 2.6 * n * L:
        fail("加法次数 %d 超过元素数 %d 的 2.6 倍" % (st["adds"], n * L))
    if st["peak"] > 3 * L:
        fail("峰值辅助缓冲 %d 超过单条向量长度的 3 倍（%d）" % (st["peak"], 3 * L))

    # 性质 4：异常与边界
    try:
        core.accumulate([[1.0, 2.0], [3.0]], 4)
        fail("批内长度不一致应报错")
    except ValueError:
        pass
    try:
        core.accumulate(micro, 0)
        fail("分段数为 0 应报错")
    except ValueError:
        pass
    if core.accumulate([], 1) != []:
        fail("空批应返回空")

    # 性质 5：基准脚本能跑通
    import bench
    bench.main()
    print("OK q25_accumfp")
    sys.exit(0)


if __name__ == "__main__":
    main()
