
import time

import cases
import core


def main():
    data = cases.stream()
    nb = len(data)
    print("stream bytes=%d recs=%d max_record=%d"
          % (nb, len(cases.expected(data)), cases.max_record(data)))
    for chunks in cases.chunkings(data, (1, 7, 64)):
        core.reset_stats()
        t0 = time.perf_counter()
        got = core.parse(chunks)
        dt = (time.perf_counter() - t0) * 1e3
        st = core.stats()
        print("parse chunks=%d recs=%d touches=%d per_byte=%.2f peak=%d ms=%.3f"
              % (len(chunks), len(got), st["touches"],
                 st["touches"] / float(nb), st["peak"], dt))


if __name__ == "__main__":
    main()
