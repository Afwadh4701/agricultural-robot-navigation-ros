# Agricultural robot navigation on uneven terrain

**[Compare all 24 test conditions](https://afwadh4701.github.io/#project/rover-navigation)**

**Afwadh Vezhapilly Basheer** · MSc Robotics dissertation · Heriot-Watt University Dubai

A robot crosses a sandy track, steers around obstacles and drives diagonally over shallow ruts. Which local planner gets it there faster? Which one stops closer to the goal? I used a simulated Clearpath Jackal in **ROS Noetic and Gazebo 11** to measure both outcomes, then added a Python supervisor to slow the robot down when the terrain disrupted its motion.

[Simulation setup](docs/REPRODUCIBILITY.md) · [Methodology](docs/METHODOLOGY.md) · [Results and figures](docs/RESULTS.md) · [ROS nodes](scripts)

## Follow a run

For the diagonal crossing, start with the [Scenario 3 comparison](analysis/scenario3/scenario3_dwa_vs_teb_comparison.csv). Read the S3E06 row across for time, path length and final goal error. The [run summary](analysis/scenario3/scenario3_dwa_teb_summary_by_experiment.csv) gives the repeat count. I tested this condition once per planner, so a difference between the two runs cannot establish repeatability.

To see what the extra controller changed, compare the DWA run with the [supervised crossing](analysis/safety_supervisor/scenario3_dwa_baseline_vs_supervisor_comparison.md). This is a separate comparison from DWA versus TEB.

## Speed and stopping accuracy

Across **24 test conditions**, DWA had a shorter mean duration in **23**, while TEB had a smaller mean final goal error in **all 24**. The full soft-sand crossing in Scenario 1 was the only condition where TEB finished faster.

| Scenario | Conditions | DWA time | TEB time | DWA goal error | TEB goal error |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Baseline](analysis/scenario1/dwa_vs_teb_scenario1_comparison.csv) | 12 | 50.75 s | 80.27 s | 0.338 m | 0.269 m |
| [Uneven ground](analysis/scenario2/scenario2_dwa_vs_teb_comparison.csv) | 6 | 61.00 s | 107.64 s | 0.338 m | 0.270 m |
| [High-noise terrain](analysis/scenario3/scenario3_dwa_vs_teb_comparison.csv) | 6 | 74.10 s | 109.81 s | 0.339 m | 0.213 m |

Each row gives equal weight to each condition within that scenario. The results describe the tested waypoint sets and planner settings in simulation.

## What changed when the robot crossed ruts?

On the diagonal route, the supervisor cut mean odometry speed from **0.2472 to 0.2183 m/s**. The trip took **9.3 seconds longer**. Mean speed fell in all three supervised comparisons. The mean risk score fell in two and rose slightly in the higher-speed run.

![Baseline and supervised DWA mean odometry speed across three routes](analysis/figures/supervisor_odom_speed_comparison.png)

1. Navfn supplies a global route to `move_base`. DWA or TEB selects local motion commands.
2. The [terrain monitor](scripts/terrain_risk_monitor.py) compares commanded and measured speed and estimates roughness from longitudinal acceleration and yaw-rate variation. It weights speed mismatch at 65% and roughness at 35%.
3. The [velocity supervisor](scripts/safety_velocity_supervisor.py) adjusts the planner's speed and acceleration limits through `dynamic_reconfigure`. It keeps the route in place. The controller uses speed mismatch as a proxy for slip, and this experiment cannot establish safety in the field.

[Inspect the supervised runs](analysis/safety_supervisor/scenario3_dwa_baseline_vs_supervisor_comparison.md) · [View the planner configurations](config) · [Explore the Gazebo worlds](worlds)

## Check the numbers without ROS

From the repository root, run the following command with Python 3. It uses the standard library and the included tables.

```bash
python3 analysis/verify_results.py
```

The script recomputes the scenario averages and checks the supervised speed and duration changes. To run the simulated robot, follow the [Catkin and Gazebo guide](docs/REPRODUCIBILITY.md). The package includes four world files for three scenarios, launch files, experiment scripts, tables and figures. The multi-gigabyte rosbag dataset and two historical development helpers are excluded. Reprocessing the raw sensor streams requires those recordings.
