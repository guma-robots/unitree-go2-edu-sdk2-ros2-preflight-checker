# Security & Responsible Disclosure

`unitree-go2-edu-sdk2-ros2-preflight-checker` runs offline against user-provided JSON manifests (`unitree_sdk2` / `ROS 2` / `CycloneDDS` / LiDAR network parameters) using Python's standard library only. It never opens network sockets, modifies robot firmware, or transmits telemetry.

To report a security issue or incorrect SDK2/CycloneDDS constraint:
- Open a GitHub Issue on this repository (omit real lab VPN credentials or private serial numbers), or
- Email `opensource@lllrobots.com`.
