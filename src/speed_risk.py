"""
speed_risk.py
Pedestrian fatality risk vs vehicle impact speed.

Fits a logistic curve  p(v) = 1 / (1 + exp(-(a + b*v)))  to the published average
risk-of-death points in Tefft (2011, AAA Foundation): 10% at 23 mph, 25% at 32 mph,
50% at 42 mph, 75% at 50 mph, 90% at 58 mph (US data, converted to km/h).
Taking logit(p) = ln(p / (1-p)) turns the curve into a straight line, so an ordinary
least-squares fit of logit(p) on v gives a and b.
"""
import numpy as np

MPH = 1.609344
POINTS_MPH = np.array([23, 32, 42, 50, 58])
POINTS_P = np.array([0.10, 0.25, 0.50, 0.75, 0.90])


def fit():
    v = POINTS_MPH * MPH
    logit = np.log(POINTS_P / (1 - POINTS_P))
    b, a = np.polyfit(v, logit, 1)
    return a, b


def risk(v_kmh, a=None, b=None):
    if a is None:
        a, b = fit()
    return 1 / (1 + np.exp(-(a + b * np.asarray(v_kmh, dtype=float))))


if __name__ == "__main__":
    a, b = fit()
    print(f"a = {a:.3f}, b = {b:.4f} per km/h")
    for s in [20, 25, 30, 40, 50, 60]:
        print(f"{s:>3} km/h -> {100 * risk(s, a, b):5.1f}% fatality risk")
    print(f"40 -> 25 km/h risk ratio: {risk(40, a, b) / risk(25, a, b):.2f}x")
