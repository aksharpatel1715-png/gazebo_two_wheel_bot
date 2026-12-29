# Two-Wheel Robot in Gazebo (ROS 2 Jazzy)

A simple two-wheel robot I built from scratch: using URDF for the body and Gazebo Harmonic for the simlulation, the goal is to get the car to drive 
in a 1-meter square with a Python ROS 2 node.

## Demo


https://github.com/user-attachments/assets/b4f8f40c-3f92-40f1-90fe-e4035a0a1064


## What you need

- Ubuntu (I used version 24.04 for this project)
- ROS 2 (this project uses jazzy)
- Gazebo Harmonic and the ROS 2 to Gazebo tools, plus the build tool and git:

```bash
sudo apt update
sudo apt install ros-jazzy-ros-gz ros-jazzy-robot-state-publisher python3-colcon-common-extensions git
```

## Setup

Create a workspace, download this project into it, and build:

```bash
mkdir -p ~/robot_ws/src
cd ~/robot_ws/src
git clone https://github.com/aksharpatel1715-png/gazebo_two_wheel_bot.git

cd ~/robot_ws
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
source install/setup.bash
```

> **Note:** the downloaded folder is called `gazebo_two_wheel_bot`, but the ROS 2 package inside it is named `two_wheel_bot`. Use `two_wheel_bot` in all `ros2` commands.

## Run it

You need two separate terminals open side by side.

**Terminal 1: start the simulation**

```bash
cd ~/robot_ws
source install/setup.bash
ros2 launch two_wheel_bot sim.launch.py
```

Wait until Gazebo opens and the robot is resting on the ground.

**Terminal 2: drive the square**

```bash
source /opt/ros/jazzy/setup.bash
source ~/robot_ws/install/setup.bash
ros2 run two_wheel_bot square_driver
```

The robot is supposed to drive forward 1 meter, turns left 90°, and repeat this process four times, then stop.

**Optional: drive it yourself.** With the simulation running, send a speed command instead of running the node:

```bash
# Forward at 0.2 m/s
ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.2}, angular: {z: 0.0}}"

# Turn left in place at 0.5 rad/s
ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.0}, angular: {z: 0.5}}"
```

Press `Ctrl+C` to stop sending.

## How it works

```
square_driver (Python node)
        │  publishes Twist messages on /cmd_vel
        ▼
ros_gz_bridge  ──►  Gazebo diff drive plugin  ──►  spins the wheels
```

### The robot model (URDF)

The robot is made of **4 links** connected by **3 joints**:

| Part | Shape | Size | Joint |
|---|---|---|---|
| `base_link` (body) | Box | 0.30 × 0.20 × 0.10 m, 1.0 kg | The root of the robot |
| `left_wheel`, `right_wheel` | Cylinder | Radius 0.05 m, width 0.04 m, 0.2 kg each | `continuous`: spins around the axle (y axis) |
| `caster` | Sphere | Radius 0.025 m, 0.1 kg | `fixed`: a frictionless ball that slides along the ground |

Each link has three parts:
- **visual**: what you see
- **collision**: the shape Gazebo treats as solid
- **inertial**: mass and inertia, calculated from the standard formulas for boxes, cylinders and spheres

The wheels sit 0.08 m behind the body's center, so the robot rests on the caster instead of tipping backward. The caster's height is set so it touches the ground level with the bottoms of the wheels.

### Driving

- The **diff drive plugin** (`gz-sim-diff-drive-system`), defined at the bottom of the URDF, steers by spinning the two wheels at different speeds. It needs the robot's real measurements: wheel separation 0.24 m and wheel radius 0.05 m.
- The **bridge** (`ros_gz_bridge`) passes `/cmd_vel` messages from ROS 2 into Gazebo.
- The **square driver** node runs a timer 10 times a second and switches between two states:
  - **Forward:** `linear.x = 0.2` m/s for 5 seconds (1 m ÷ 0.2 m/s)
  - **Turn:** `angular.z = 0.5` rad/s for about 3.14 seconds (90° = π/2 rad, ÷ 0.5 rad/s)

  After four sides, it sends a zero-speed command and stops.

The square won't close perfectly. Wheels slip slightly and the robot speeds up gradually, so turns come out a little short or long, just like a real robot.

### Launch file

`sim.launch.py` starts everything for the simulation:
1. **Gazebo**, with an empty world
2. **robot_state_publisher**, which reads the URDF and publishes it on `/robot_description`
3. Gazebo's **create** tool, which spawns the robot from that topic
4. The **bridge** for `/cmd_vel`

## Project files

```
gazebo_two_wheel_bot/
├── urdf/two_wheel_bot.urdf        # Robot model and diff drive plugin
├── launch/sim.launch.py           # Starts Gazebo, spawns the robot, starts the bridge
├── two_wheel_bot/square_driver.py # Python node that drives the square
├── setup.py                       # Installs the URDF, launch file and node
├── package.xml                    # Package info and dependencies
└── LICENSE                        # MIT license
```

## Troubleshooting

**`ros2 run two_wheel_bot square_driver` prints progress, but nothing moves.**
`ros2 run` only starts the driver node, not Gazebo. Start the simulation first in Terminal 1, then run the driver in Terminal 2.

**`colcon build` fails with "No such file or directory" in the `install` folder.**
This happens after switching between a normal build and `--symlink-install`. Delete the generated folders and build fresh:

```bash
cd ~/robot_ws
rm -rf build install log
colcon build --symlink-install
```

**`Package 'two_wheel_bot' not found`.**
The terminal hasn't loaded the workspace. Run `source ~/robot_ws/install/setup.bash` in every new terminal.

## License

[MIT](LICENSE) © 2026 Akshar Patel
