
import time

import cases
import core


def main():
    micro = cases.accum()
    n = len(micro)
    L = len(micro[0])
    core.reset_stats()
    t0 = time.perf_counter()
    for _ in range(200):
        core.accumulate(micro, 4)
    dt = (time.perf_counter() - t0) / 200.0
    st = core.stats()
    print("accum slots=%d adds=%d adds_per_call=%d peak=%d ms=%.4f"
          % (n * L, st["adds"], st["adds"] // 200, st["peak"], dt * 1e3))
    print("accum groups=1/4/16 的耗时与峰值按上面口径重复测三次即可对比")


if __name__ == "__main__":
    main()
