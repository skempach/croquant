"""Hand-checked engine tests on toy inputs (no market data). Run: python test_engine.py"""
import numpy as np

from engine import profile, tape_speed, walk


def m1(rows):
    a = np.array(rows, float)
    return {"o": a[:, 0], "h": a[:, 1], "l": a[:, 2], "c": a[:, 3]}


def test_profile():
    # range 0..10, 10 bins of width 1. volumes by typical price:
    tp = np.array([0.5, 1.5, 4.5, 4.6, 5.5, 9.5])
    v = np.array([10, 10, 50, 20, 30, 5])
    poc, val, vah = profile(tp, v, 0.0, 10.0, 10, 0.70)
    # bin 4 = 70, bin 5 = 30, bins 0,1 = 10, bin 9 = 5; total 125, 70% = 87.5
    # sorted: 4 (70), 5 (100 >= 87.5) -> VA bins {4, 5}
    assert poc == 4.5, poc
    assert (val, vah) == (4.0, 6.0), (val, vah)
    # non-contiguous VA: VAL/VAH are the extremes of the included bins
    poc, val, vah = profile(np.array([1.5, 8.5, 5.5]), np.array([40, 40, 20]), 0.0, 10.0, 10, 0.70)
    assert poc == 1.5 and (val, vah) == (1.0, 9.0), (poc, val, vah)
    print("profile ok")


def test_walk():
    # long from 100, stop 5 (95), target 110
    w = m1([[100, 104, 99, 103], [103, 111, 102, 110], [110, 112, 108, 111]])
    assert walk(w, 0, 3, 1, 100, 5, 110) == (110, "target", 1)
    w = m1([[100, 101, 94, 96], [96, 120, 90, 110]])
    assert walk(w, 0, 2, 1, 100, 5, 110) == (95, "stop", 0)
    # both in the same bar -> stop first
    w = m1([[100, 101, 99, 100], [100, 111, 94, 105]])
    assert walk(w, 0, 2, 1, 100, 5, 110) == (95, "stop", 1)
    # gap through the stop -> filled at the open
    w = m1([[100, 101, 99, 100], [92, 93, 91, 92]])
    assert walk(w, 0, 2, 1, 100, 5, 110) == (92, "stop", 1)
    # gap through the target -> filled at the (better) open
    w = m1([[100, 101, 99, 100], [112, 113, 111, 112]])
    assert walk(w, 0, 2, 1, 100, 5, 110) == (112, "target", 1)
    # nothing -> last close
    w = m1([[100, 101, 99, 100], [100, 102, 98, 101]])
    assert walk(w, 0, 2, 1, 100, 5, 110) == (101, "eod", 1)
    # short mirror: short from 100, stop 105, target 90
    w = m1([[100, 101, 99, 100], [100, 101, 89, 90]])
    assert walk(w, 0, 2, -1, 100, 5, 90) == (90, "target", 1)
    w = m1([[100, 106, 99, 100], [100, 101, 89, 90]])
    assert walk(w, 0, 2, -1, 100, 5, 90) == (105, "stop", 0)
    # through-1-tick target: touch 110 exactly is not a fill, 110.25 is
    w = m1([[100, 110, 99, 105], [105, 110.25, 104, 110]])
    assert walk(w, 0, 2, 1, 100, 5, 110, thru=True) == (110, "target", 1)
    print("walk ok")


def test_tape():
    c = np.array([10, 11, 12, 13, 14, 15, 16, 15, 14, 13, 12, 11], float)
    v = np.array([100] * 12, float)
    ts = tape_speed({"c": c, "v": v}, 5)
    # rising for 5 bars with flat volume: sign +1 x ratio 1 -> 1 after smoothing
    assert np.isnan(ts[6]) and ts[7] == 1.0, ts
    # c[11]-c[6] = -5 -> -1; c[10]-c[5] = -3; c[9]-c[4] = -1 -> SMA3 = -1
    assert ts[11] == -1.0, ts
    print("tape ok")


test_profile()
test_walk()
test_tape()
