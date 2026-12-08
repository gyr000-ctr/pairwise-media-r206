
import time

import cases
import core


def main():
    vals = cases.sample("offset")
    print("sample n=%d base=%.1e" % (len(vals), vals[0]))
    for c in (1.0, 1e-20, 1e20):
        data = vals if c == 1.0 else cases.scaled(vals, c)
        core.reset_stats()
        t0 = time.perf_counter()
        res = core.shape(data)
        dt = (time.perf_counter() - t0) * 1e3
        st = core.stats()
        print("shape scale=%-8g mean=%.6g std=%.6g skew=%.6g kurt=%.6g visits=%d peak=%d ms=%.3f"
              % (c, res[0], res[1], res[2], res[3], st["visits"], st["peak"], dt))
    for case in cases.PUBLIC[1:]:
        data = cases.sample(case)
        core.reset_stats()
        t0 = time.perf_counter()
        res = core.shape(data)
        dt = (time.perf_counter() - t0) * 1e3
        st = core.stats()
        print("case=%-8s n=%d skew=%.6g kurt=%.6g visits=%d ms=%.3f"
              % (case, len(data), res[2], res[3], st["visits"], dt))


if __name__ == "__main__":
    main()
