"""Check the published aggregate comparisons with the Python standard library."""
from pathlib import Path
from statistics import mean
import csv
import math

BASE = Path(__file__).resolve().parent
SCENARIOS = [
    ("scenario1/dwa_vs_teb_scenario1_comparison.csv", 12,
     "mean_nav_duration_s", "mean_final_goal_error_m"),
    ("scenario2/scenario2_dwa_vs_teb_comparison.csv", 6,
     "mean_navigation_duration_s", "mean_final_goal_error_m"),
    ("scenario3/scenario3_dwa_vs_teb_comparison.csv", 6,
     "mean_duration_s", "mean_goal_error_m"),
]

def load_comparisons(path, count, duration, error):
    with (BASE / path).open(newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    if len(rows) != count or len({r["experiment"] for r in rows}) != count:
        raise ValueError(f"Unexpected number of experiments in {path}")
    measures = []
    for row in rows:
        values = tuple(float(row[f"{planner}_{metric}"])
                       for metric in (duration, error) for planner in ("dwa", "teb"))
        if any(not math.isfinite(x) or x < 0 for x in values):
            raise ValueError(f"Invalid comparison for {row['experiment']}")
        measures.append(values)
    return measures

def main():
    totals = []
    print("Scenario  Conditions  Duration (s) DWA / TEB  Goal error (m) DWA / TEB")
    for index, inputs in enumerate(SCENARIOS, 1):
        data = load_comparisons(*inputs)
        totals.extend(data)
        a, b, c, d = (mean(column) for column in zip(*data))
        print(f"{index:8d}{len(data):12d}  {a:9.2f} / {b:6.2f}  {c:13.3f} / {d:.3f}")
    faster = sum(a < b for a, b, _, _ in totals)
    closer = sum(d < c for _, _, c, d in totals)
    print(f"DWA faster in {faster}/{len(totals)} conditions")
    print(f"TEB closer in {closer}/{len(totals)} conditions")
    if (faster, closer) != (23, 24):
        raise ValueError("The summary counts have changed. Check the README.")
    table = BASE / "safety_supervisor/scenario3_dwa_baseline_vs_supervisor_comparison.md"
    experiments = [row.strip("|").split("|") for row in table.read_text().splitlines()
                   if row.strip().startswith("| S3E")]
    if len(experiments) != 3:
        raise ValueError("Expected three supervised comparisons")
    for row in experiments:
        name = row[0].strip()
        dt = float(row[2]) - float(row[1])
        speed = 100 * (float(row[5]) / float(row[4]) - 1)
        if abs(speed - float(row[6])) > .1 or abs(dt - float(row[3])) > .02:
            raise ValueError(f"Inconsistent rounded values for {name}")
        print(f"{name}  speed {speed:+.1f}%  duration {dt:+.1f} s")

if __name__ == "__main__":
    main()
