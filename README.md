# Pedestrian Safety Improvement at Signalised Junctions

Crossing-time audit and countermeasure simulation for Indian signalised junctions, using MoRTH 2024 crash data and the IRC pedestrian signal-timing rule.

## Run it

```bash
pip install -r requirements.txt
python run_all.py
```

This command writes the CSV tables to `outputs/` and the five report figures to `outputs/figures/`. It also writes the console output to `outputs/run_log.txt`.

## Repository layout

```
data/
  morth_2024_junction_type.csv     MoRTH Table 3.6 (2023, 2024)
  morth_2024_traffic_control.csv   MoRTH Table 3.7 (2023, 2024)
  national_totals.csv              pedestrian and Chennai figures with sources
  parameters.csv                   every model input, labelled as sourced or ASSUMPTION
src/
  crash_stats.py                   shares and severity (killed per 100 crashes)
  crossing_sim.py                  Monte Carlo crossing model and countermeasures
  speed_risk.py                    logistic fatality-risk vs impact-speed curve
  figures.py                       matplotlib figures
run_all.py                         reproduces everything
```

## What each file does

### `crash_stats.py`
- `load_tables()` reads the two MoRTH CSVs into pandas DataFrames.
- `add_metrics()` adds four derived columns:
  - share of junction crashes
  - share of junction deaths
  - **severity**, which is `100 × killed ÷ accidents` (how deadly a crash is once it happens)
  - % change in deaths from 2023
- `summary()` uses `assert` to check that both tables add up to the same totals (98,032 crashes and 30,712 deaths). MoRTH classifies the same crashes in two different ways, so the totals must match. This works as a data-integrity check.

### `crossing_sim.py`
- **Signal rule:** `green = T_WALK + timed_width / v_design`. Here `T_WALK` is 7 s and `v_design` is 1.2 m/s (IRC).
- **`draw_speeds()`** marks each person as older or not with probability `older_share`. It then draws a walking speed from that group's normal distribution and uses `np.clip` to set a floor of 0.5 m/s, so no one gets a zero or negative speed.
  - The standard deviation comes from the 15th percentile: `sd = (mean − p15) / 1.0364`. The value 1.0364 is the z-score that has 15% of a normal distribution below −z.
- **`simulate()`**:
  - `t_enter ~ Uniform(0, 7)` is the moment the person steps off the kerb.
  - `time_left = green − t_enter` is the walking time they still have.
  - `stranded = first_leg / v > time_left` is a vectorised boolean array, with one value per pedestrian.
  - With a refuge, `first_leg` is half the carriageway, because reaching the island counts as safe.
  - `waits_at_refuge` counts people who reach the island but could not finish the whole crossing.
  - Taking `.mean()` of a boolean array gives the fraction that are True.
- **`Scenario`** is a `@dataclass`, a small record type that bundles the inputs for one design option.
- `width_sweep()`, `countermeasures()` and `older_share_sweep()` loop over scenarios and collect the results into DataFrames.
- `seed=42` makes every run reproducible. Each scenario uses the same random pedestrians, so differences between scenarios come only from the design change. This technique is called *common random numbers*.

### `speed_risk.py`
- Fits `p = 1 / (1 + e^-(a + b·v))` to five published points. Taking `logit(p) = ln(p/(1-p))` turns the curve into a straight line, so `np.polyfit(v, logit, 1)` gives `b` (slope) and `a` (intercept).

### `figures.py`
- Uses `matplotlib.use("Agg")` so that figures render without a screen, for example on a server or in Colab.
- Colours follow a fixed order (blue, orange, aqua), and text is always grey or black, never the series colour.

## Assumptions to state honestly
- The older-adult mean speed (1.05 m/s) is an assumption. Only its 15th percentile (0.95 m/s) comes from a source.
- The model uses 3.5 m lanes, a 20% share of older pedestrians and 1.5 m kerb extensions. These are design assumptions, and `older_share_sweep()` shows how sensitive the results are to the older share.
- The fatality curve comes from US data (Tefft 2011). Use it only to compare speeds.
- The model treats the crossing as generic. It does not include red-light running, the effect of countdown timers or pedestrian non-compliance.
