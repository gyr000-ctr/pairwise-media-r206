
"""公开检查：只验性质与预算；精确期望值放在验收侧的隐藏检查里。"""
import sys

import cases
import core


def fail(msg):
    print("FAIL", msg)
    sys.exit(1)


def near(a, b, tol):
    if b == 0.0:
        return abs(a) <= tol
    return abs(a - b) <= tol * abs(b)


_N = ("均值", "标准差", "偏度", "峰度")


def main():
    vals = cases.sample()
    n = len(vals)
    exact = cases.shape_exact(vals)

    # 性质 1：与精确值的相对误差不超过 1e-9
    got = core.shape(vals)
    for i in range(4):
        if not near(got[i], exact[i], 1e-9):
            fail("%s与精确值的相对误差 %.3e 超过 1e-9"
                 % (_N[i], abs(got[i] - exact[i]) / max(1e-300, abs(exact[i]))))

    # 性质 2：整体缩放 1e±140 后结果保持一致
    for c in (1e140, 1e-140):
        res = core.shape(cases.scaled(vals, c))
        for i in range(4):
            want = exact[i] * (c if i < 2 else 1.0)
            if not near(res[i], want, 1e-6):
                fail("scale=%g 的%s相对偏差 %.3e 超过 1e-6"
                     % (c, _N[i], abs(res[i] - want) / max(1e-300, abs(want))))

    # 性质 3：单趟预算
    core.reset_stats()
    core.shape(vals)
    st = core.stats()
    if st["visits"] > 1.5 * n:
        fail("元素被扫描 %d 次，超过元素数 %d 的 1.5 倍" % (st["visits"], n))

    # 性质 4：手算小样例与退化输入
    tiny = core.shape([1.0, 2.0, 3.0, 4.0])
    ref = cases.shape_exact([1.0, 2.0, 3.0, 4.0])
    for i in range(4):
        if not near(tiny[i], ref[i], 1e-12):
            fail("四个点的小样例%s不对" % _N[i])
    try:
        core.shape([2.5, 2.5, 2.5])
        fail("常数序列应报错")
    except ValueError:
        pass
    try:
        core.shape([2.5])
        fail("单点序列应报错")
    except ValueError:
        pass

    # 性质 5：基准脚本能跑通
    import bench
    bench.main()
    print("OK q25_momentstab")
    sys.exit(0)


if __name__ == "__main__":
    main()
