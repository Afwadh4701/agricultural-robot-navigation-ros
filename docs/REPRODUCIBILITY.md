# Reproducibility and Setup Notes

## Environment used

The project was developed around the ROS1/Gazebo stack used in the dissertation:

- Ubuntu 20.04
- ROS Noetic
- Gazebo 11
- Clearpath Jackal simulation and navigation packages
- `move_base`
- `navfn`
- `dwa_local_planner`
- `teb_local_planner`
- Python 3

The analysis scripts also use Python's standard library, ROS `rosbag` APIs and Matplotlib.

## Catkin workspace

Clone the repository as `nav_benchmark` so the source path matches the package name:

```bash
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws/src
git clone https://github.com/Afwadh4701/agricultural-robot-navigation-ros.git nav_benchmark
chmod +x nav_benchmark/scripts/*.py
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

Open a separate terminal for each running node and source `~/catkin_ws/devel/setup.bash` in each. These instructions target the original simulator environment.

## Launching a world

Example using the final cleaned Scenario 3 environment:

```bash
roslaunch jackal_gazebo jackal_world.launch \
  config:=front_laser \
  world_name:=$(rospack find nav_benchmark)/worlds/real_uae_agri_scenario3_final_clean_v1.world
```

## Navigation stack

The repository contains DWA and TEB launch wrappers:

```bash
roslaunch nav_benchmark odom_dwa_scenario1.launch
```

or

```bash
roslaunch nav_benchmark odom_teb_demo.launch
```

The launch files build on the Clearpath `jackal_navigation` odometry navigation demo and load the planner configurations under `config/`.

## Terrain-risk monitor

```bash
rosrun nav_benchmark terrain_risk_monitor.py
```

Expected output topics:

```text
/terrain_monitor/slip_ratio
/terrain_monitor/speed_error
/terrain_monitor/roughness_index
/terrain_monitor/risk_score
```

## Safety supervisor

For DWA with the default baseline speed used by the supervisor:

```bash
rosrun nav_benchmark safety_velocity_supervisor.py \
  _planner:=dwa \
  _base_speed:=0.30
```

The node publishes its active state on:

```text
/safety_supervisor/risk_level
/safety_supervisor/target_speed
/safety_supervisor/speed_factor
/safety_supervisor/active_risk
/safety_supervisor/status
```

## Experiment runners

The `scripts/` directory contains the final waypoint runners recovered for the public subset. For example:

```bash
rosrun nav_benchmark run_s3e01_dwa_normal_high_noise_final.py
```

The scripts communicate with `move_base` through the action interface and assume that the appropriate world, navigation stack and planner parameters are already active.

## Analysis scripts and raw data

Raw bag files are not included. The original experiment archive was several gigabytes, so the public repository keeps the analysis source, summary CSVs and report-ready figures instead.

Many of the original analysis scripts expect the archived data tree under:

```text
~/thesis_data/
```

For example:

```text
~/thesis_data/scenario1_official_v3/
~/thesis_data/scenario2_official_v1/
~/thesis_data/scenario3_official_v1/
```

With the original bags restored to that layout, the retained analysis scripts can be rerun.

## Scope of this release

This release excludes development backups, intermediate tuning configurations, Catkin build output and large bags.

Two historical tools depended on inputs outside this release.

- The Scenario 3 TEB batch wrapper depended on a separate `run_s3_teb_waypoints.py` helper.
- The Scenario 1 world-generation helper depended on an earlier development world that is not part of the final source subset.

The final worlds, planner configuration, experiment results and core terrain-risk/safety-supervisor implementation are retained.
