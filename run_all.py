"""
run_all.py - reproduce every table and figure in the report.
Usage:  python run_all.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

import crash_stats, crossing_sim, speed_risk, figures  # noqa: E402

log = []
def say(line=""):
    print(line)
    log.append(line)

# 1. Crash data
s = crash_stats.summary()
s["junction_type"].round(2).to_csv(OUT / "junction_type_metrics.csv", index=False)
s["traffic_control"].round(2).to_csv(OUT / "traffic_control_metrics.csv", index=False)
tc = s["traffic_control"].set_index("traffic_control")

# 2. Crossing simulation
sweep = crossing_sim.width_sweep()
cm = crossing_sim.countermeasures()
older = crossing_sim.older_share_sweep()
sweep.round(2).to_csv(OUT / "width_sweep.csv", index=False)
cm.round(2).to_csv(OUT / "countermeasures_6lane.csv", index=False)
older.round(2).to_csv(OUT / "older_share_sweep.csv", index=False)

# 3. Speed risk
a, b = speed_risk.fit()

say("$ python run_all.py")
say(f"Junction crashes 2024: {s['junction_accidents']:,} | killed: {s['junction_killed']:,}")
say(f"Signalised severity: {tc.loc['Traffic light signal','severity_killed_per_100']:.1f} killed/100 | "
    f"uncontrolled: {tc.loc['Uncontrolled','severity_killed_per_100']:.1f} killed/100")
say("6-lane crosswalk (21.0 m), 20% older pedestrians, 200,000 simulated crossings")
for _, r in cm.iterrows():
    extra = f" | wait on refuge {r.waits_at_refuge_pct:4.1f}%" if r.waits_at_refuge_pct > 0 else ""
    say(f"  {r.scenario:<29} green {r.ped_green_s:4.1f} s | stranded {r.stranded_all_pct:5.2f}% "
        f"(older {r.stranded_older_pct:5.2f}%){extra}")
say(f"Fatality risk: 25 km/h {100*speed_risk.risk(25,a,b):.1f}% | 40 km/h {100*speed_risk.risk(40,a,b):.1f}% "
    f"| ratio {speed_risk.risk(40,a,b)/speed_risk.risk(25,a,b):.2f}x")

(OUT / "run_log.txt").write_text("\n".join(log) + "\n")

figures.fig_crossing_schematic()
figures.fig_severity()
figures.fig_width_sweep()
figures.fig_run_log(log)
figures.fig_speed_risk()
print("Figures written to", OUT / "figures")
