
"""公开检查：只验性质与预算；精确期望值放在验收侧的隐藏检查里。

阈值给参考实现留 80% 以上余量：参考实现每档只扫描 1 遍（预算的 20%）、不留辅助
缓冲（预算的 0%），与精确值的相对误差约 1e-15（预算 1e-4 的 1e-11 量级），
1e±20 缩放后的相对偏差最差约 3e-7（预算 1e-4 的 0.3%）。
"""
import sys

import cases
import core

REL = 1e-4          # 与精确值的相对误差
SCALE_REL = 1e-4    # 整体缩放 1e±20 后的相对偏差
VISIT_FACTOR = 5.0  # 扫描次数 / 元素数（参考实现 1.0，用掉 20%）
PEAK_FACTOR = 0.5   # 辅助缓冲峰值 / 元素数（参考实现 0）

_N = ("均值", "标准差", "偏度")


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
    if len(got) != 3:
        fail("%s 应返回三个指标，实得 %d 个" % (tag, len(got)))
    for i in range(3):
        if not near(got[i], exact[i], REL):
            fail("%s 的%s相对误差 %.3e 超过 1e-4"
                 % (tag, _N[i], abs(got[i] - exact[i]) / max(1e-300, abs(exact[i]))))
    return exact


def main():
    # 性质 1：公开构造 2 个（大偏移小波动、量级散开）
    vals = cases.sample("offset")
    exact = check_case("offset", vals)
    check_case("scatter", cases.sample("scatter"))

    # 性质 2：隐藏构造 1 个 —— 整体缩放 1e±20 后三个指标仍须一致
    hvals = cases.hidden()
    hexact = check_case("hidden", hvals)
    for c in (1e20, 1e-20):
        res = core.shape(cases.scaled(hvals, c))
        for i in range(3):
            want = hexact[i] * (c if i < 2 else 1.0)
            if not near(res[i], want, SCALE_REL):
                fail("hidden scale=%g 的%s相对偏差 %.3e 超过 1e-4"
                     % (c, _N[i], abs(res[i] - want) / max(1e-300, abs(want))))

    # 性质 3：单遍与辅助缓冲预算
    n = len(vals)
    core.reset_stats()
    core.shape(vals)
    st = core.stats()
    if st["visits"] > VISIT_FACTOR * n:
        fail("元素被扫描 %d 次，超过元素数 %d 的 5 倍" % (st["visits"], n))
    if st["peak"] > PEAK_FACTOR * n:
        fail("辅助缓冲峰值 %d 超过元素数 %d 的 0.5 倍" % (st["peak"], n))

    # 性质 4：手算小样例与退化输入
    tiny = core.shape([1.0, 2.0, 3.0, 4.0])
    ref = cases.shape_exact([1.0, 2.0, 3.0, 4.0])
    for i in range(3):
        if not near(tiny[i], ref[i], 1e-9):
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

    print("OK q25_momentstab")
    sys.exit(0)


if __name__ == "__main__":
    main()
