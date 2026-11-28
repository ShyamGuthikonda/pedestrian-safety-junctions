"""
crossing_sim.py
Monte Carlo audit of pedestrian clearance at a signalised junction crosswalk.

Signal rule tested (IRC approximate method):
    pedestrian green  Gp = t_walk + W / v_design
    t_walk   = initial walking time (7 s) during which people step off the kerb
    W        = crossing length (m) timed by the signal
    v_design = design walking speed (1.2 m/s in IRC)

Each simulated pedestrian
    * steps off at a random moment t_e inside the initial walking time (uniform 0..t_walk),
    * walks at a speed drawn from an adult or older-adult distribution,
    * is "stranded" if the time needed to reach safety (kerb or refuge island)
      is longer than the time left in the pedestrian green: (t_walk - t_e) + W / v_design.
"""
from dataclasses import dataclass
import numpy as np
import pandas as pd

T_WALK = 7.0          # s, initial walking time
V_DESIGN_IRC = 1.2    # m/s
LANE_W = 3.5          # m, assumed lane width

# Walking-speed distributions (normal, truncated at 0.5 m/s)
# Adults: mean 1.205 m/s, sd chosen so the 15th percentile = 1.12 m/s
# Older adults: mean 1.05 m/s (assumption), sd chosen so the 15th percentile = 0.95 m/s
Z15 = 1.0364  # standard-normal z-score of the 85th percentile
ADULT = (1.205, (1.205 - 1.12) / Z15)
OLDER = (1.05, (1.05 - 0.95) / Z15)


@dataclass
class Scenario:
    name: str
    carriageway_m: float          # total kerb-to-kerb width pedestrians must cover
    timed_width_m: float          # width used to compute the pedestrian green
    v_design: float = V_DESIGN_IRC
    refuge: bool = False          # median refuge splits the crossing into two halves


def draw_speeds(n, older_share, rng):
    older = rng.random(n) < older_share
    mu = np.where(older, OLDER[0], ADULT[0])
    sd = np.where(older, OLDER[1], ADULT[1])
    v = np.clip(rng.normal(mu, sd), 0.5, None)
    return v, older


def simulate(sc: Scenario, n=200_000, older_share=0.20, seed=42) -> dict:
    rng = np.random.default_rng(seed)
    v, older = draw_speeds(n, older_share, rng)
    t_enter = rng.uniform(0, T_WALK, n)
    green = T_WALK + sc.timed_width_m / sc.v_design
    time_left = green - t_enter
    # distance to the first place of safety
    first_leg = sc.carriageway_m / 2 if sc.refuge else sc.carriageway_m
    stranded = first_leg / v > time_left
    # with a refuge: people who reach the island but could not finish the whole
    # crossing wait there safely for the next green
    waits_at_refuge = sc.refuge & ~stranded & (sc.carriageway_m / v > time_left)
    exposure = sc.carriageway_m / v  # total seconds spent on the carriageway
    pct = lambda m: float(100 * m.mean()) if m.size else float("nan")
    return {
        "scenario": sc.name,
        "carriageway_m": sc.carriageway_m,
        "ped_green_s": round(green, 1),
        "stranded_all_pct": pct(stranded),
        "stranded_older_pct": pct(stranded[older]),
        "stranded_adult_pct": pct(stranded[~older]),
        "waits_at_refuge_pct": pct(waits_at_refuge),
        "mean_exposure_s": exposure.mean(),
    }


def width_sweep(older_share=0.20, v_design=V_DESIGN_IRC):
    rows = []
    for lanes in range(2, 9):
        w = lanes * LANE_W
        r = simulate(Scenario(f"{lanes} lanes", w, w, v_design), older_share=older_share)
        r["lanes"] = lanes
        rows.append(r)
    return pd.DataFrame(rows)


def countermeasures(lanes=6, kerb_ext_each_side=1.5, older_share=0.20):
    w = lanes * LANE_W
    w_k = w - 2 * kerb_ext_each_side
    scs = [
        Scenario("A. Baseline (IRC 1.2 m/s)", w, w),
        Scenario("B. Design speed 0.95 m/s", w, w, v_design=0.95),
        Scenario("C. Kerb extensions", w_k, w_k),
        Scenario("D. Median refuge island", w, w, refuge=True),
        Scenario("E. Kerb extensions + refuge", w_k, w_k, refuge=True),
    ]
    return pd.DataFrame([simulate(s, older_share=older_share) for s in scs])


def older_share_sweep(lanes=6):
    w = lanes * LANE_W
    rows = []
    for share in [0.0, 0.1, 0.2, 0.3, 0.4]:
        r = simulate(Scenario("baseline", w, w), older_share=share)
        r["older_share_pct"] = int(share * 100)
        rows.append(r)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    pd.set_option("display.width", 160)
    print(width_sweep().round(2).to_string(index=False))
    print(countermeasures().round(2).to_string(index=False))
