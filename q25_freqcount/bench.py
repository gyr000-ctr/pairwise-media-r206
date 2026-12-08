
import time

import cases
import core


def main():
    text = cases.corpus()
    nb = len(text)
    core.reset_stats()
    t0 = time.perf_counter()
    top = core.counts(text, 20)
    t_new = time.perf_counter() - t0
    st = core.stats()
    t0 = time.perf_counter()
    core.baseline(text)
    t_old = time.perf_counter() - t0
    print("freq bytes=%d uniq=%d tokens=%d top=%d peak_bytes=%d budget=%d"
          % (nb, st["uniq"], st["tokens"], len(top), st["peak_bytes"], nb // 16))
    print("freq ms_base=%.3f ms_new=%.3f speedup=%.2fx"
          % (t_old * 1e3, t_new * 1e3, t_old / t_new))


if __name__ == "__main__":
    main()
