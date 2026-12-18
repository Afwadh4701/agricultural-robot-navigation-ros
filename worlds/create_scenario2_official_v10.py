#!/usr/bin/env python3

import os
import re

base_world = os.path.expanduser(
    "~/catkin_ws/src/nav_benchmark/worlds/real_uae_agri_scenario1_official_v3.world"
)

out_world = os.path.expanduser(
    "~/catkin_ws/src/nav_benchmark/worlds/real_uae_agri_scenario2_official_v10.world"
)

if not os.path.exists(base_world):
    raise FileNotFoundError("Base Scenario 1 world not found: " + base_world)

with open(base_world, "r") as f:
    world = f.read()

# Remove inherited artificial obstacle-like objects.
remove_keywords = ["obstacle", "black", "box", "cube", "block", "crate"]
model_pattern = re.compile(r'\s*<model name="([^"]+)">.*?</model>', re.DOTALL)

def should_remove_model(name):
    lower = name.lower()
    return any(k in lower for k in remove_keywords)

world = model_pattern.sub(lambda m: "" if should_remove_model(m.group(1)) else m.group(0), world)


def box_model(name, x, y, z, sx, sy, sz, r, g, b, yaw=0.0):
    return f"""
    <model name="{name}">
      <static>true</static>
      <pose>{x} {y} {z} 0 0 {yaw}</pose>
      <link name="link">
        <collision name="collision">
          <geometry>
            <box>
              <size>{sx} {sy} {sz}</size>
            </box>
          </geometry>
        </collision>
        <visual name="visual">
          <geometry>
            <box>
              <size>{sx} {sy} {sz}</size>
            </box>
          </geometry>
          <material>
            <ambient>{r} {g} {b} 1</ambient>
            <diffuse>{r} {g} {b} 1</diffuse>
          </material>
        </visual>
      </link>
    </model>
"""


insert = """
    <!-- ========================================================= -->
    <!-- Scenario 2 official v10                                   -->
    <!-- UAE-inspired medium-noise uneven sandy agricultural field  -->
    <!-- Main challenge: traversable sand roughness and shallow ruts -->
    <!-- distributed across the lane. No artificial centre obstacles.-->
    <!-- ========================================================= -->
"""

ridge = (0.48, 0.32, 0.15)
patch = (0.62, 0.45, 0.22)
light_patch = (0.68, 0.50, 0.26)
dry_debris = (0.30, 0.18, 0.08)

# Low broad soft-sand patches across the traversable area.
# These are very low and wide, so they represent uneven terrain rather than walls.
patches = [
    (3.6, -0.65, 0.010, 0.85, 0.45, 0.020, patch, 0.10),
    (4.4,  0.35, 0.011, 0.90, 0.48, 0.022, light_patch, -0.12),
    (5.6, -0.10, 0.012, 1.00, 0.50, 0.024, patch, 0.08),
    (6.8,  0.70, 0.011, 0.90, 0.45, 0.022, light_patch, -0.14),
    (7.8, -0.55, 0.012, 1.00, 0.50, 0.024, patch, 0.12),
    (8.8,  0.15, 0.013, 1.05, 0.52, 0.026, light_patch, -0.10),
    (10.0, -0.75, 0.012, 0.95, 0.48, 0.024, patch, 0.14),
    (11.2, 0.45, 0.012, 0.95, 0.48, 0.024, light_patch, -0.12),
    (12.4, -0.15, 0.011, 0.90, 0.45, 0.022, patch, 0.10),
    (13.6, 0.65, 0.010, 0.85, 0.42, 0.020, light_patch, -0.10),
]

for i, (x, y, z, sx, sy, sz, col, yaw) in enumerate(patches, start=1):
    r, g, b = col
    insert += box_model(
        f"s2_v10_soft_sand_patch_{i:02d}",
        x, y, z, sx, sy, sz, r, g, b, yaw
    )

# Sparse shallow rut lines, spread but not forming a dense blocked corridor.
ruts = [
    (3.8,  0.05, 0.012, 0.90, 0.040, 0.024, ridge, 0.18),
    (5.2, -0.55, 0.012, 0.95, 0.040, 0.024, ridge, -0.16),
    (6.4,  0.30, 0.013, 1.00, 0.040, 0.026, ridge, 0.12),
    (7.6, -0.05, 0.013, 0.95, 0.040, 0.026, ridge, -0.10),
    (8.9,  0.55, 0.013, 0.95, 0.040, 0.026, ridge, 0.16),
    (10.3,-0.20, 0.013, 1.00, 0.040, 0.026, ridge, -0.14),
    (11.5, 0.20, 0.012, 0.95, 0.040, 0.024, ridge, 0.12),
    (12.8,-0.55, 0.012, 0.90, 0.040, 0.024, ridge, -0.16),
    (14.0, 0.05, 0.011, 0.85, 0.040, 0.022, ridge, 0.10),
]

for i, (x, y, z, sx, sy, sz, col, yaw) in enumerate(ruts, start=1):
    r, g, b = col
    insert += box_model(
        f"s2_v10_shallow_rut_{i:02d}",
        x, y, z, sx, sy, sz, r, g, b, yaw
    )

# Very sparse side debris only.
insert += box_model(
    "s2_v10_fallen_palm_frond_left",
    6.0, 1.25, 0.020, 0.95, 0.060, 0.040,
    *dry_debris,
    yaw=0.18
)

insert += box_model(
    "s2_v10_fallen_palm_frond_right",
    11.0, -1.25, 0.020, 0.95, 0.060, 0.040,
    *dry_debris,
    yaw=-0.16
)

if "</world>" not in world:
    raise RuntimeError("Could not find </world> in base world.")

world = world.replace("</world>", insert + "\n  </world>")

with open(out_world, "w") as f:
    f.write(world)

print("Scenario 2 official v10 world created:")
print(out_world)
