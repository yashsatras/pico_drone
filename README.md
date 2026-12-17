# 🚁 Pico Drone | ROS 2 Simulation & Autonomous Waypoint Navigation

\<p align="center">   \<img src="[https://img.shields.io/badge/ROS_2-Robotics-22314E?logo=ros&logoColor=white](https://img.shields.io/badge/ROS_2-Robotics-22314E?logo=ros\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white](https://img.shields.io/badge/Python-3.x-blue?logo=python\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/Project-Pico_Drone-success](https://img.shields.io/badge/Project-Pico_Drone-success)" />   \<img src="[https://img.shields.io/badge/Status-Development-orange](https://img.shields.io/badge/Status-Development-orange)" /> \</p>

\<p align="center">   \<b>A ROS 2-based drone simulation project focused on waypoint navigation, communication between Python nodes, and autonomous drone control.\</b> \</p>

---

## 📌 About The Project

Welcome to **Pico Drone**!

This repository contains the source code and implementation of a drone simulation project using ROS 2 and Python.

The project focuses on simulating drone movement, sending navigation commands, communicating with the drone through server-client architecture, and executing waypoint-based navigation.

The objective is to explore autonomous drone navigation and understand how different ROS 2 components communicate to control a simulated drone.

### ✨ Key Features

- 🚁 Drone simulation using ROS 2.
- 📍 Waypoint-based navigation.
- 🐍 Python-based control scripts.
- 🔗 Server-client communication.
- ⚙️ Autonomous navigation experiments.
- 🖥️ Simulation launch through ROS 2.
- 📡 Communication between different project components.

---

## 📂 Repository Structure

```text
pico_drone/
│
├── src/
│   └── swift_pico/
│       ├── launch/
│       │   └── swift_pico_simulation.launch.py
│       │
│       ├── waypoint_service.py
│       ├── pico_server.py
│       ├── pico_client.py
│       │
│       └── ... other project files
│
├── README.md
├── analyze_csv.py
│
└── .gitignore
```

*Note: This is an illustrative structure. Refer to the actual `src` directory for the complete source tree.*

---

## 🛠️ Requirements & Prerequisites

Before running the project, make sure you have the following:

| Requirement             | Description                          |
| ----------------------- | ------------------------------------ |
| Ubuntu Linux            | Recommended Linux environment        |
| ROS 2                   | Compatible ROS 2 distribution        |
| Python 3                | Python scripting                     |
| Colcon                  | ROS 2 workspace build tool           |
| Git                     | Repository cloning                   |
| Simulation dependencies | As specified by the project packages |

### 📚 Useful Installation Resources

- [ROS 2 Official Documentation](https://docs.ros.org/)
- [ROS 2 Installation Guide](https://docs.ros.org/en/humble/Installation.html)
- [ROS 2 Tutorials](https://docs.ros.org/en/humble/Tutorials.html)
- [Colcon Documentation](https://colcon.readthedocs.io/en/released/)
- [Python Official Documentation](https://docs.python.org/3/)
- [Git Documentation](https://git-scm.com/doc)

---

## 📥 1. Clone the Repository

Open your terminal and clone the repository:

```bash
git clone https://github.com/yashsatras/pico_drone.git
```

Navigate into the project:

```bash
cd pico_drone
```

If you want to use the workspace path expected by the commands below, clone it directly as:

```bash
git clone https://github.com/yashsatras/pico_drone.git ~/pico_ws
cd ~/pico_ws
```

---

## ⚙️ 2. Build the ROS 2 Workspace

Source your installed ROS 2 distribution.

For ROS 2 Humble:

```bash
source /opt/ros/humble/setup.bash
```

Install dependencies declared by the ROS packages:

```bash
sudo apt update
sudo apt install python3-rosdep python3-colcon-common-extensions -y
```

If rosdep has not been initialized:

```bash
sudo rosdep init
rosdep update
```

Install the dependencies:

```bash
cd ~/pico_ws

rosdep install --from-paths src --ignore-src -r -y
```

Build the workspace:

```bash
colcon build --symlink-install
```

Source the workspace:

```bash
source ~/pico_ws/install/setup.bash
```

**Note:** Use the ROS 2 distribution and simulation dependencies compatible with the source code. The Humble commands above are an example configuration; verify package compatibility before running.

---

## 🚀 3. Run the Drone Simulation

Once the workspace is built successfully, open four separate terminals.

**Terminal 1 – Launch the Drone Simulation**

```bash
source /opt/ros/humble/setup.bash
source ~/pico_ws/install/setup.bash

ros2 launch swift_pico swift_pico_simulation.launch.py
```

This launches the drone simulation environment.

**Terminal 2 – Start the Waypoint Service**

```bash
source /opt/ros/humble/setup.bash
source ~/pico_ws/install/setup.bash

python3 ~/pico_ws/src/swift_pico/src/waypoint_service.py
```

This starts the waypoint service responsible for handling waypoint-related requests.

**Terminal 3 – Start the Pico Server**

```bash
source /opt/ros/humble/setup.bash
source ~/pico_ws/install/setup.bash

python3 ~/pico_ws/src/swift_pico/src/pico_server.py
```

This starts the server component for communication with the drone control system.

**Terminal 4 – Start the Pico Client**

```bash
source /opt/ros/humble/setup.bash
source ~/pico_ws/install/setup.bash

python3 ~/pico_ws/src/swift_pico/src/pico_client.py
```

This starts the client component, which communicates with the server and sends control-related requests.

### 🔄 Execution Order

Run the components in the following order:

1. Drone Simulation
2. Waypoint Service
3. Pico Server
4. Pico Client

Keep all four terminals running while testing the simulation.

---

## 🎮 4. Simulation Workflow

The project follows this general execution workflow:

```text
        ROS 2 Simulation
               |
               v
        Drone Environment
               |
               v
        Waypoint Service
               |
               v
          Pico Server
               |
               v
          Pico Client
               |
               v
       Navigation Commands
               |
               v
        Drone Movement
```

The individual components work together to provide the simulation and waypoint-control workflow.

---

## 📸 5. Simulation Screenshots

Here are some spaces reserved for simulation screenshots and project demonstrations.

Add your screenshots inside a folder named `docs/images/`.

### 🌍 Simulation Environment



### 🚁 Drone in Simulation



### 📍 Waypoint Navigation



*Replace these placeholder image paths with your actual screenshots.*

---

## 🎥 6. Project Demonstration Video

Watch the complete simulation and project demonstration here:

\<p align="center">
&#x20; \<a href="YOUR_YOUTUBE_VIDEO_LINK">
&#x20;   ▶️ Watch Pico Drone Simulation on YouTube
&#x20; \</a>
\</p>

**YouTube Video:** [Add your demonstration video link here](YOUR_YOUTUBE_VIDEO_LINK)

---

## 📚 7. References & Learning Resources

Useful documentation for understanding and extending this project:

| Resource            | Link                                                                                                                                          |
| ------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| Project Repository  | [GitHub](https://github.com/yashsatras/pico_drone)                                                                                            |
| ROS 2 Documentation | [ROS 2 Docs](https://docs.ros.org/)                                                                                                           |
| ROS 2 Humble        | [Humble Docs](https://docs.ros.org/en/humble/)                                                                                                |
| ROS 2 Launch System | [Launch Tutorials](https://docs.ros.org/en/humble/Tutorials/Intermediate/Launch/Launch-Main.html)                                             |
| ROS 2 Services      | [Service Tutorials](https://docs.ros.org/en/humble/Tutorials/Beginner-CLI-Tools/Understanding-ROS2-Services/Understanding-ROS2-Services.html) |
| ROS 2 Topics        | [Topic Tutorials](https://docs.ros.org/en/humble/Tutorials/Beginner-CLI-Tools/Understanding-ROS2-Topics/Understanding-ROS2-Topics.html)       |
| Colcon Build System | [Colcon](https://colcon.readthedocs.io/en/released/)                                                                                          |
| Python              | [Python Docs](https://docs.python.org/3/)                                                                                                     |
| Git & GitHub        | [GitHub Docs](https://docs.github.com/en)                                                                                                     |

---

## 🔮 8. Future Improvements

Potential improvements and extensions:

- [ ] Improve autonomous waypoint navigation.
- [ ] Add real-time drone telemetry visualization.
- [ ] Integrate RViz 2 for visualization.
- [ ] Add obstacle detection and avoidance.
- [ ] Improve drone trajectory planning.
- [ ] Add additional autonomous flight experiments.
- [ ] Record and document simulation performance.
- [ ] Explore real hardware integration.

---

## 🤝 9. Contributions

Contributions, suggestions, and improvements are welcome!

If you would like to contribute:

1. Fork this repository.
2. Create a new branch.
3. Make your changes.
4. Commit your changes.
5. Submit a Pull Request.

---

## 👨‍💻 10. Author

**Yash Satras**

Engineering Student | Embedded Systems | Robotics | ROS 2 | Autonomous Systems

- GitHub: [@yashsatras](https://github.com/yashsatras)
- Project: [Pico Drone](https://github.com/yashsatras/pico_drone)

---

\<p align="center">
&#x20; ⭐ If you find this project useful, consider giving the repository a star!
\</p>

\<p align="center">
&#x20; \<b>Built with curiosity, robotics, and a passion for autonomous systems. 🚀\</b>
\</p>
