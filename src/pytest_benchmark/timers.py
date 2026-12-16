"""
..
  PYTEST_DONT_REWRITE
"""

import time

try:
    from __pypy__.time import CLOCK_MONOTONIC  # type: ignore
    from __pypy__.time import clock_gettime  # type: ignore

    def monotonic():
        return clock_gettime(CLOCK_MONOTONIC)

except ImportError:
    from timeit import default_timer
else:
    default_timer = monotonic


def compute_timer_precision(timer, *, samples=100):
    precision = None
    points = 0
    timeout = time.monotonic() + 1.0
    # Time-freezing fixtures can stop both the benchmark timer and the deadline.
    cpu_timeout = time.process_time() + 1.0
    previous = timer()
    # Stop as soon as we have enough data points or the timeout expires.
    while time.monotonic() < timeout and points < samples:
        for _ in range(10):
            t1 = timer()
            t2 = timer()
            dt = t2 - t1
            if 0 < dt:
                break
        else:
            dt = t2 - previous
            if dt <= 0.0:
                if time.process_time() >= cpu_timeout:
                    break
                continue
        if precision is not None:
            precision = min(precision, dt)
        else:
            precision = dt
        points += 1
        previous = timer()
    if precision is None:
        raise RuntimeError('Benchmark timer did not advance during calibration. Disable time freezing or choose a different timer.')
    return precision
