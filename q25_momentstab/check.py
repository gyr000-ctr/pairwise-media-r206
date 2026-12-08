
"""公开检查：只验性质与预算；精确期望值放在验收侧的隐藏检查里。

阈值按「参考实现留 60% 余量」定：参考实现的相对误差在 1e-14 量级、扫描一遍取 n 次、
不留辅助缓冲；这里精度只要 1e-6、缩放一致性 5e-5、扫描上界 2.5n、辅助缓冲上界 0.4n。
"""
import sys

import cases
import core

REL = 1e-6          # 与精确值的相对误差
SCALE_REL = 5e-5    # 整体缩放 1e±20 后的相对偏差
VISIT_FACTOR = 2.5  # 扫描次数 / 元素数
PEAK_FACTOR = 0.4   # 辅助缓冲峰值 / 元素数

_N = ("均值", "标准差", "偏度", "峰度")


def fail(msg):
    print("FAIL %s" % msg)
    sys.exit(1)


def near(a, b, tol):
    if b == 0.0:
        return abs(a) <= tol
    return abs(a - b) <= tol * abs(b)


def check_case(tag, vals):
    exact = cases.shape_exact(vals)
    got = core.shape(vals)
    for i in range(4):
        if not near(got[i], exact[i], REL):
            fail("%s 的%s相对误差 %.3e 超过 1e-6"
                 % (tag, _N[i], abs(got[i] - exact[i]) / max(1e-300, abs(exact[i]))))
    return exact


def main():
    # 性质 1：公开构造 3 个，四个形状指标都要贴精确值
    exact = check_case("offset", cases.sample("offset"))
    check_case("scatter", cases.sample("scatter"))
    check_case("short", cases.sample("short"))

    # 性质 2：隐藏构造 2 个（极小波动、超大偏移）
    check_case("hidden/zoom", cases.hidden("zoom"))
    check_case("hidden/shift", cases.hidden("shift"))

    # 性质 3：整体缩放 1e±20 后结果保持一致
    vals = cases.sample("offset")
    for c in (1e20, 1e-20):
        res = core.shape(cases.scaled(vals, c))
        for i in range(4):
            want = exact[i] * (c if i < 2 else 1.0)
            if not near(res[i], want, SCALE_REL):
                fail("scale=%g 的%s相对偏差 %.3e 超过 5e-5"
                     % (c, _N[i], abs(res[i] - want) / max(1e-300, abs(want))))

    # 性质 4：单遍与辅助缓冲预算
    n = len(vals)
    core.reset_stats()
    core.shape(vals)
    st = core.stats()
    if st["visits"] > VISIT_FACTOR * n:
        fail("元素被扫描 %d 次，超过元素数 %d 的 2.5 倍" % (st["visits"], n))
    if st["peak"] > PEAK_FACTOR * n:
        fail("辅助缓冲峰值 %d 超过元素数 %d 的 0.4 倍" % (st["peak"], n))

    # 性质 5：手算小样例与退化输入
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

    # 性质 6：基准脚本能跑通
    import bench
    bench.main()
    print("OK q25_momentstab")
    sys.exit(0)


if __name__ == "__main__":
    main()
