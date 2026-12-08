
"""公开检查：只验性质与预算；精确期望值放在验收侧的隐藏检查里。"""
import sys

import cases
import core


def fail(msg):
    print("FAIL", msg)
    sys.exit(1)


def close(a, b, tol):
    return len(a) == len(b) and all(abs(x - y) <= tol for x, y in zip(a, b))


def worst(a, b):
    return max(abs(x - y) for x, y in zip(a, b))


def main():
    vecs = cases.batch()
    n = len(vecs)
    L = len(vecs[0])
    exact = cases.mean_exact(vecs)
    first = core.pool(vecs)
    if not close(first, exact, 1e-9):
        fail("原始顺序与精确平均的最大偏差 %.3e 超过 1e-9" % worst(first, exact))

    # 性质 1：任意样本顺序，结果必须一致
    for idx, order in enumerate(cases.orders()):
        got = core.pool([vecs[i] for i in order])
        if not close(got, exact, 1e-9):
            fail("order=%d 与精确平均的最大偏差 %.3e 超过 1e-9" % (idx, worst(got, exact)))

    # 性质 2：批里每个样本重复一遍，平均不变
    doubled = vecs + vecs
    if not close(core.pool(doubled), exact, 1e-9):
        fail("样本重复后平均发生变化")

    # 性质 3：预算（单趟访问、加法次数）
    core.reset_stats()
    core.pool(vecs)
    st = core.stats()
    if st["visits"] > 1.5 * n * L:
        fail("元素被访问 %d 次，超过元素数 %d 的 1.5 倍" % (st["visits"], n * L))
    if st["adds"] > 3.0 * n * L:
        fail("加法次数 %d 超过元素数 %d 的 3 倍" % (st["adds"], n * L))

    # 性质 4：异常与边界
    try:
        core.pool([[1.0, 2.0], [3.0]])
        fail("批内长度不一致应报错")
    except ValueError:
        pass
    if core.pool([]) != []:
        fail("空批应返回空")

    # 性质 5：基准脚本能跑通
    import bench
    bench.main()
    print("OK q25_batchorder")
    sys.exit(0)


if __name__ == "__main__":
    main()
