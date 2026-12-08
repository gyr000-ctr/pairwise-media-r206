
import time

import cases
import core


def main():
    vecs = cases.batch()
    n = len(vecs)
    L = len(vecs[0])
    core.reset_stats()
    t0 = time.perf_counter()
    for _ in range(200):
        core.pool(vecs)
    dt = (time.perf_counter() - t0) / 200.0
    st = core.stats()
    print("pool elems=%d visits_per_call=%d adds_per_call=%d ms=%.4f"
          % (n * L, st["visits"] // 200, st["adds"] // 200, dt * 1e3))
    for idx, order in enumerate(cases.orders()):
        t0 = time.perf_counter()
        core.pool([vecs[i] for i in order])
        print("pool order=%d ms=%.4f" % (idx, (time.perf_counter() - t0) * 1e3))


if __name__ == "__main__":
    main()
