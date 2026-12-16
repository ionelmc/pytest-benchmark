import time
from functools import partial
from itertools import count

import pytest
from freezegun import freeze_time

from pytest_benchmark.timers import compute_timer_precision


def test_precision_with_frozen_clocks(monkeypatch):
    # Limit reads so a regression fails the test rather than hanging the suite.
    reads = iter(range(1000))

    def timer():
        next(reads)
        return time.perf_counter()

    with freeze_time('2026-01-01'):
        monkeypatch.setattr(time, 'process_time', partial(next, count(0.0, 0.25)))
        with pytest.raises(RuntimeError, match='timer did not advance'):
            compute_timer_precision(timer)


def test_precision_with_coarse_timer():
    reads = count()
    assert compute_timer_precision(lambda: next(reads) // 100) == 1


def test_cached_precision_with_frozen_clock(benchmark, monkeypatch):
    if not benchmark.enabled:
        pytest.skip('Calibration requires benchmarking to be enabled.')

    # Reuse a timer whose identity stays the same across the freeze.
    reads = iter(range(1000))

    def clock():
        next(reads)
        return time.perf_counter()

    monkeypatch.setattr(type(benchmark), '_precisions', {clock: 0.001})
    benchmark._timer = clock
    calls = iter(range(100))
    with freeze_time('2026-01-01'):
        monkeypatch.setattr(time, 'process_time', partial(next, count(0.0, 0.25)))
        with pytest.raises(RuntimeError, match='timer did not advance'):
            benchmark(partial(next, calls))


@pytest.mark.benchmark(max_time=0, min_rounds=1, warmup=False)
def test_cached_precision_with_coarse_clock(benchmark, monkeypatch):
    if not benchmark.enabled:
        pytest.skip('Calibration requires benchmarking to be enabled.')

    # First round measures zero. One tick is sufficient to check for progress.
    reads = iter(range(50))

    def clock():
        return next(reads) // 3

    monkeypatch.setattr(type(benchmark), '_precisions', {clock: 0.001})
    benchmark._timer = clock
    calls = iter([42] * 100)
    assert benchmark(partial(next, calls)) == 42


def slow_warmup():
    x = 0
    for _ in range(1000):
        x *= 1


@pytest.mark.benchmark(warmup=True, warmup_iterations=10**8, max_time=10)
def test_calibrate(benchmark):
    benchmark(slow_warmup)


@pytest.mark.benchmark(warmup=True, warmup_iterations=10**8, max_time=10)
def test_calibrate_fast(benchmark):
    benchmark(lambda: [int] * 100)


@pytest.mark.benchmark(warmup=True, warmup_iterations=10**8, max_time=10)
def test_calibrate_xfast(benchmark):
    benchmark(lambda: None)


@pytest.mark.benchmark(warmup=True, warmup_iterations=10**8, max_time=10)
def test_calibrate_slow(benchmark):
    benchmark(partial(time.sleep, 0.00001))


def timer(ratio, step, additive):
    t = 0
    slowmode = False
    while 1:
        if additive:
            slowmode |= bool((yield t))
        else:
            slowmode = bool((yield t))
        if slowmode:
            t += step * ratio
        else:
            t += step


@pytest.mark.parametrize('minimum', [1, 0.01, 0.000000001, 0.0000000001, 1.000000000000001])
@pytest.mark.parametrize('skew_ratio', [0, 1, -1])
@pytest.mark.parametrize('additive', [True, False])
@pytest.mark.benchmark(max_time=0, min_rounds=1, calibration_precision=100)
def test_calibrate_stuck(benchmark, minimum, additive, skew_ratio):
    # if skew_ratio:
    #     ratio += skew_ratio * SKEW
    if skew_ratio > 0:
        ratio = 50 * 1.000000000000001
    elif skew_ratio < 0:
        ratio = 50 / 1.000000000000001
    else:
        ratio = 50
    t = timer(ratio, minimum, additive)
    benchmark._timer = partial(next, t)
    benchmark._min_time = minimum
    benchmark(t.send, True)
