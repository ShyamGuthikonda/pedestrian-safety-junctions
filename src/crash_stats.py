"""
crash_stats.py
Summarise MoRTH junction crash tables (Road Accidents in India 2024, Tables 3.6 and 3.7).

Severity index = persons killed per 100 accidents. It tells us how deadly a crash is
once it happens, which is a different question from how often crashes happen.
"""
from pathlib import Path
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"


def load_tables():
    jt = pd.read_csv(DATA / "morth_2024_junction_type.csv")
    tc = pd.read_csv(DATA / "morth_2024_traffic_control.csv")
    return jt, tc


def add_metrics(df: pd.DataFrame, year: int = 2024) -> pd.DataFrame:
    out = df.copy()
    a, k = f"accidents_{year}", f"killed_{year}"
    out["share_of_junction_accidents_pct"] = 100 * out[a] / out[a].sum()
    out["share_of_junction_deaths_pct"] = 100 * out[k] / out[k].sum()
    out["severity_killed_per_100"] = 100 * out[k] / out[a]
    out["killed_change_pct"] = 100 * (out[k] - out["killed_2023"]) / out["killed_2023"]
    return out


def summary(year: int = 2024) -> dict:
    jt, tc = load_tables()
    jt, tc = add_metrics(jt, year), add_metrics(tc, year)
    # Both tables classify the same set of junction crashes, so their totals must agree.
    assert jt[f"accidents_{year}"].sum() == tc[f"accidents_{year}"].sum()
    assert jt[f"killed_{year}"].sum() == tc[f"killed_{year}"].sum()
    return {"junction_type": jt, "traffic_control": tc,
            "junction_accidents": int(jt[f"accidents_{year}"].sum()),
            "junction_killed": int(jt[f"killed_{year}"].sum())}


if __name__ == "__main__":
    s = summary()
    pd.set_option("display.width", 140)
    cols = ["share_of_junction_accidents_pct", "share_of_junction_deaths_pct",
            "severity_killed_per_100", "killed_change_pct"]
    print("Junction accidents 2024:", s["junction_accidents"], "| killed:", s["junction_killed"])
    print(s["junction_type"][["junction_type"] + cols].round(1).to_string(index=False))
    print(s["traffic_control"][["traffic_control"] + cols].round(1).to_string(index=False))
