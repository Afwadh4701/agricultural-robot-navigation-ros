# Methodology

## 1. Experimental objective

The project evaluates autonomous navigation for a Jackal-type wheeled UGV in simulated agricultural terrain and investigates whether a supervisory speed-regulation layer can reduce robot speed when terrain-interaction risk increases.

The navigation stack uses `move_base` with Navfn as the global planner and either DWA or TEB as the local planner.

## 2. Scenarios

Three simulation stages were retained in the final dataset:

1. **Scenario 1 — baseline agricultural navigation**: controlled routes used to establish DWA/TEB behaviour and planner tuning.
2. **Scenario 2 — uneven terrain**: routes include uneven/rutted terrain and shifted-start or diagonal traversal cases.
3. **Scenario 3 — high-noise / higher-risk terrain**: the most demanding environment, including a low-friction soft-sand contact region, shallow scattered ruts, irrigation boundaries and palm-row geometry.

The final Scenario 3 experiments include normal, reduced-speed, higher-speed, shifted-left, shifted-right and diagonal/rut-crossing routes.

## 3. Terrain-risk monitor

`terrain_risk_monitor.py` uses two online indicators.

### 3.1 Slip proxy

For commanded forward speed `v_cmd` and achieved odometry speed `v_odom`, the monitor computes:

```text
slip_proxy = max(0, (|v_cmd| - |v_odom|) / max(|v_cmd|, epsilon))
```

The proxy is only evaluated above a minimum commanded speed. It indicates a velocity mismatch and is not a direct physical tire-slip measurement.

### 3.2 Roughness proxy

Longitudinal acceleration is estimated from successive odometry velocities. A rolling window stores acceleration and yaw-rate samples. The standard deviations are normalized and combined as:

```text
roughness = 0.6 * normalized_acceleration_std
          + 0.4 * normalized_yaw_rate_std
```

### 3.3 Combined risk score

The monitor combines both normalized indicators:

```text
risk = 0.65 * slip_proxy + 0.35 * roughness
```

The value is clamped to `[0, 1]` and published on `/terrain_monitor/risk_score`.

## 4. Safety-aware velocity supervisor

`safety_velocity_supervisor.py` subscribes to the terrain-risk score and applies planner limits through `dynamic_reconfigure`.

Default thresholds and speed factors are:

| Risk level | Risk interval | Speed factor |
| --- | ---: | ---: |
| LOW | `< 0.25` | `1.00` |
| MEDIUM | `0.25–<0.45` | `0.80` |
| HIGH | `0.45–<0.65` | `0.60` |
| VERY_HIGH | `>= 0.65` | `0.40` |

With the default DWA baseline of `0.30 m/s`, the supervisor therefore targets approximately `0.30`, `0.24`, `0.18` or `0.12 m/s`, subject to the configured minimum speed.

A short hold period is used after HIGH/VERY_HIGH events to avoid immediately returning to a higher speed when the risk signal falls.

The supervisor also lowers acceleration limits at HIGH and VERY_HIGH risk levels. It does **not** replan around the terrain feature.

## 5. Planner comparison

DWA and TEB were evaluated with repeatable waypoint sequences. Depending on the experiment, one or three official runs were used. Recorded topics include navigation status, odometry, planner paths, laser data, Gazebo model state and terrain-risk signals.

## 6. Metrics

The analysis scripts extract metrics including:

- mission/waypoint completion,
- navigation duration,
- path length,
- final goal error,
- commanded and achieved speed,
- slip proxy,
- roughness index,
- combined risk score,
- supervisor risk level, speed factor and target speed.

## 7. Scope

The methodology is designed for controlled simulation comparison. It does not claim that the proxy signals are equivalent to direct field measurements of wheel slip, soil strength or terrain traversability.
