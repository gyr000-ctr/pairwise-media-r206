
"""公开检查：只验性质与预算（加速比、峰值额外内存）；隐藏检查在验收侧。"""
import sys
import time

import cases
import core


def fail(msg):
    print("FAIL", msg)
    sys.exit(1)


def best(fn, *a, **kw):
    reps = kw.pop("reps", 3)
    bt = None
    for _ in range(reps):
        t0 = time.perf_counter()
        fn(*a)
        dt = time.perf_counter() - t0
        if bt is None or dt < bt:
            bt = dt
    return bt


def main():
    text = cases.corpus()
    nb = len(text)

    # 性质 1：前 k 个词与次数必须与语料一致
    want = cases.expected(text, 20)
    got = core.counts(text, 20)
    if got != want:
        fail("前 20 个高频词与语料不一致")

    # 性质 2：k 变小、k 超过词表、空输入
    if core.counts(text, 5) != want[:5]:
        fail("k=5 的结果与 k=20 的前 5 个不一致")
    if len(core.counts(text, 5000)) != len(cases.expected(text, 5000)):
        fail("k 超过不同词数量时应返回全部词")
    if core.counts("") != []:
        fail("空输入应返回空")

    # 性质 3：相对逐词计数的基准，加速比不得低于 8 倍
    t_old = best(core.baseline, text, reps=2)
    t_new = best(core.counts, text, reps=3)
    if t_old / t_new < 8.0:
        fail("加速比 %.2fx 低于要求的 8x" % (t_old / t_new))

    # 性质 4：峰值额外内存不得超过输入字节数的 1/16
    core.reset_stats()
    core.counts(text, 20)
    st = core.stats()
    if st["peak_bytes"] > nb // 16:
        fail("峰值额外内存 %d 超过输入字节数 1/16（%d）" % (st["peak_bytes"], nb // 16))

    # 性质 5：小语料语义与并列次序
    if core.counts("a b a c a b", 2) != [("a", 3), ("b", 2)]:
        fail("小语料的前 2 个词不对")
    if core.counts("a b a c a b", 1) != [("a", 3)]:
        fail("k=1 不对")

    # 性质 6：基准脚本能跑通
    import bench
    bench.main()
    print("OK q25_freqcount")
    sys.exit(0)


if __name__ == "__main__":
    main()
