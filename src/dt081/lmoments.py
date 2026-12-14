"""L-moments mau theo Hosking (1990), qua cac PWM khong chech b0..b3.

  b_r = (1/n) * sum_{j=1..n} [ C(j-1, r) / C(n-1, r) ] * x_(j)
  l1 = b0
  l2 = 2 b1 - b0
  l3 = 6 b2 - 6 b1 + b0
  l4 = 20 b3 - 30 b2 + 12 b1 - b0
  t3 = l3 / l2  (L-skewness),  t4 = l4 / l2  (L-kurtosis)

Bai bao dung thu vien lmoments3; tests/test_lmoments.py doi chieu voi thu vien nay.
Dac trung dung trong bai bao: [l1, l2, t3, t4].
"""
from __future__ import annotations

import numpy as np


def lmoments4(data) -> list[float]:
    x = np.sort(np.asarray(data, dtype=np.float64))
    n = len(x)
    if n == 0:
        return [0.0, 0.0, 0.0, 0.0]
    if n < 4 or np.all(x == x[0]):
        return [float(x.mean()), 0.0, 0.0, 0.0]
    j = np.arange(n, dtype=np.float64)  # j = (thu tu - 1)
    b0 = x.mean()
    b1 = np.sum(j / (n - 1) * x) / n
    b2 = np.sum(j * (j - 1) / ((n - 1) * (n - 2)) * x) / n
    b3 = np.sum(j * (j - 1) * (j - 2) / ((n - 1) * (n - 2) * (n - 3)) * x) / n
    l1 = b0
    l2 = 2 * b1 - b0
    l3 = 6 * b2 - 6 * b1 + b0
    l4 = 20 * b3 - 30 * b2 + 12 * b1 - b0
    if l2 == 0:
        return [float(l1), 0.0, 0.0, 0.0]
    return [float(l1), float(l2), float(l3 / l2), float(l4 / l2)]
