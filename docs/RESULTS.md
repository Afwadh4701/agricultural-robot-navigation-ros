# Results

This document summarizes the numerical outputs retained in `analysis/`. The raw rosbag dataset is not included in the public repository.

## 1. Planner comparison across scenarios

### Scenario 1 — baseline agricultural navigation

Twelve experiment types were compared. Both DWA and TEB recorded 100% success in the retained summary. DWA had a shorter mean navigation duration in 11 of the 12 experiment types. TEB had lower mean final goal error in all 12.

Across the 12 experiment-level means:

- DWA mean navigation duration: **50.75 s**
- TEB mean navigation duration: **80.27 s**
- DWA mean final goal error: **0.338 m**
- TEB mean final goal error: **0.269 m**

The main exception to the duration pattern was the full soft-sand crossing (S1E11), where the retained summary shows TEB completing faster than DWA.

### Scenario 2 — uneven terrain

Six experiment types were compared, with 100% success for both planners in the retained summary.

Across the six experiment-level means:

- DWA mean navigation duration: **61.00 s**
- TEB mean navigation duration: **107.64 s**
- DWA mean final goal error: **0.338 m**
- TEB mean final goal error: **0.270 m**

DWA was faster in all six experiment types, while TEB produced lower final goal error in all six.

### Scenario 3 — high-noise agricultural terrain

| Experiment | DWA duration (s) | TEB duration (s) | DWA goal error (m) | TEB goal error (m) | DWA max risk | TEB max risk |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S3E01 Normal | 68.10 | 104.37 | 0.339 | 0.209 | 0.8662 | 0.8043 |
| S3E02 Reduced | 86.35 | 132.91 | 0.336 | 0.220 | 0.8629 | 0.8568 |
| S3E03 Higher | 70.16 | 99.72 | 0.336 | 0.213 | 0.8739 | 0.8832 |
| S3E04 Shifted Left | 72.27 | 111.61 | 0.338 | 0.206 | 0.8639 | 0.8739 |
| S3E05 Shifted Right | 72.66 | 100.46 | 0.342 | 0.216 | 0.8835 | 0.8716 |
| S3E06 Diagonal | 75.08 | 109.83 | 0.340 | 0.215 | 0.8635 | 0.8738 |

Across the six experiment-level means:

- DWA mean duration: **74.10 s**
- TEB mean duration: **109.81 s**
- DWA mean final goal error: **0.339 m**
- TEB mean final goal error: **0.213 m**

DWA completed all six Scenario 3 routes faster on average. TEB finished closer to each goal.

## 2. Safety-supervisor comparison

Three official DWA runs were repeated with the safety-aware velocity supervisor enabled.

| Experiment | Baseline duration (s) | Supervised duration (s) | Baseline odom speed (m/s) | Supervised odom speed (m/s) | Speed change | Baseline mean risk | Supervised mean risk |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S3E01 Normal | 68.10 | 80.61 | 0.2722 | 0.2306 | -15.3% | 0.0982 | 0.0917 |
| S3E03 Higher | 70.16 | 73.72 | 0.2659 | 0.2525 | -5.0% | 0.1046 | 0.1069 |
| S3E06 Diagonal | 75.08 | 84.36 | 0.2472 | 0.2183 | -11.7% | 0.0964 | 0.0832 |

The supervisor reduced achieved mean odometry speed in all three selected experiments. Traversal duration increased, which is the expected trade-off for the velocity-regulation strategy.

Mean risk decreased in S3E01 and S3E06 but increased slightly in S3E03. These results show **risk-triggered speed regulation**. The supervisor cannot guarantee a reduction in risk.

S3E06 showed the strongest discrete intervention, with HIGH and VERY_HIGH supervisor states present in the retained analysis and a minimum target speed of `0.12 m/s`.

## 3. Selected figures

### Mean odometry speed

![Mean odometry speed](../analysis/figures/supervisor_odom_speed_comparison.png)

### Duration

![Duration](../analysis/figures/supervisor_duration_comparison.png)

### Mean risk

![Mean risk](../analysis/figures/supervisor_mean_risk_comparison.png)

### Mean roughness

![Mean roughness](../analysis/figures/supervisor_mean_roughness_comparison.png)

## 4. Detailed source tables

The repository retains the experiment-level CSV and Markdown outputs under:

- `analysis/scenario1/`
- `analysis/scenario2/`
- `analysis/scenario3/`
- `analysis/safety_supervisor/`

These are the preferred sources for checking individual run/experiment values.
