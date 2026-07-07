# AuroraOS Technical Overview

AuroraOS is Aurora Robotics' fleet-management and coordination platform. It runs both on-robot (as an embedded control stack on each Aurora Scout unit) and in the cloud (as a fleet-coordination service that customers access through a web dashboard and REST API).

## Architecture

AuroraOS is composed of three layers:

1. **On-robot control layer**: runs on each Scout unit's onboard compute module (an ARM-based single-board computer). Handles real-time obstacle avoidance, localization (via LIDAR and wheel odometry sensor fusion), and low-level motor control. This layer runs a hard real-time control loop at 100 Hz.
2. **Fleet coordination layer**: a cloud service (deployed on AWS) that assigns tasks to individual robots, resolves traffic conflicts between robots sharing the same warehouse aisles, and reroutes robots around blocked paths reported by any unit in the fleet. This layer communicates with robots over an encrypted MQTT connection.
3. **Customer integration layer**: a REST API and web dashboard that lets customers submit pick-and-place tasks, view real-time robot locations, and pull utilization reports. This layer integrates with common warehouse management systems (WMS) such as SAP EWM and Manhattan Associates via a connector framework.

## Key Capabilities

- **Dynamic task allocation**: AuroraOS assigns incoming pick tasks to the nearest available robot with sufficient battery charge and payload capacity, recalculating assignments every 2 seconds as conditions change.
- **Multi-robot traffic management**: prevents collisions and gridlock in shared aisles using a reservation-based intersection protocol, allowing fleets of up to 200 robots to operate in a single warehouse.
- **Predictive maintenance**: AuroraOS monitors motor current draw, battery health, and wheel-encoder drift to flag robots likely to need maintenance, typically 1-2 weeks before a failure would otherwise occur.
- **Battery and charging management**: robots are automatically routed to charging docks when battery falls below 20%, prioritizing high-utilization periods to avoid disrupting active operations.

## Deployment Requirements

Customers need a warehouse Wi-Fi network with 5 GHz coverage across the operating area, a wired uplink for the on-site AuroraOS edge gateway (a small on-premises server that buffers commands during any cloud connectivity interruption), and network firewall rules allowing outbound MQTT traffic to Aurora Robotics' AWS endpoints.

## Supported Fleet Size

AuroraOS supports fleets ranging from a single robot up to 200 robots per warehouse site in the current release (AuroraOS 4.2); larger multi-site deployments are supported through separate fleet instances coordinated by a central AuroraOS Enterprise console.
