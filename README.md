# Swarm Architecture Simulator

A Python-based simulation of different swarm architectures using Pygame. This project demonstrates three modes of swarm behavior: Leader-Follower, Co-Leader (Hierarchical), and Fully Decentralized.

## Features

- **Leader-Follower Mode**: One leader drone that others follow.
- **Co-Leader Mode**: Hierarchical structure with a top leader, co-leaders, and followers.
- **Decentralized Mode**: All drones operate independently.
- Interactive controls to switch modes, adjust drone counts, and simulate leader failures.
- Real-time visualization of drone movements and connections.

## Requirements

- Python 3.x
- Pygame

## Installation

1. Clone or download the repository.
2. Install Pygame: `pip install pygame`

## Usage

Run the simulation with:

```bash
python swarms.py
```

### Controls

- **1, 2, 3**: Switch between modes (Leader-Follower, Co-Leader, Decentralized)
- **Up/Down Arrows**: Increase/decrease total number of drones
- **Left/Right Arrows** (Co-Leader mode only): Adjust number of co-leaders
- **Spacebar**: Simulate leader failure (triggers succession in hierarchical modes)
- **Mouse**: Move the target that the leader(s) follow

## Project Structure

- `swarms.py`: Main simulation script
- `drone.py`: Drone class with movement and physics logic
- `configs.py`: Configuration constants (screen size, colors, etc.)

## Simulation Details

- Drones avoid collisions with each other.
- In hierarchical modes, followers track their assigned leaders.
- Leader failure in Co-Leader mode triggers a chain of succession: promotes co-leaders and reassigns followers.