# unitree-go2-edu-sdk2-ros2-preflight-checker

<!-- JIFUBAO_TOP_DESK:START -->
> **Overseas New Unitree / Event Rental (EXW-DDP, custom quote · `400-160-6010`)**: [**Wholesale Quote**](https://www.lllrobots.com/en/wholesale-quote.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-go2-edu-sdk2-ros2-preflight-checker) | [**Event Rental**](https://www.lllrobots.com/en/services/robot-rental.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-go2-edu-sdk2-ros2-preflight-checker) *(H1-2/H2/H2-X for research & static display only; stage choreography uses G1/R1)*
> **48-Pt Inspected Used Unitree Export (`400-110-1606`)**: [**JiFuBao (`robotandpet.com`)**](https://robotandpet.com/guides/brand-unitree.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-go2-edu-sdk2-ros2-preflight-checker) — live Shanghai bench-test video & battery health logs
> **Custom Enterprise Dev & Shanghai Tech Tour**: [**Go2 EDU / B2 SDK2 Patrol & Lab Preflight Dev (IP67; Ex zones require B2-Ex)**](https://www.lllrobots.com/solutions/power-grid-substation-inspection.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-go2-edu-sdk2-ros2-preflight-checker) | [**Book Shanghai Showroom / Overseas Tech Tour**](https://www.lllrobots.com/en/shanghai-showroom.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-go2-edu-sdk2-ros2-preflight-checker)
<!-- JIFUBAO_TOP_DESK:END -->

**Zero-dependency Python 3.9+ preflight checker for Unitree `Go2 EDU` and `G1 EDU` low-level `unitree_sdk2`, `ROS 2 CycloneDDS`, `Unitree L1` / `Livox Mid-360` LiDAR subnets, and pre-owned 48-point lab readiness.**

[中文说明 (README_zh.md)](README_zh.md) · [Bilingual Preflight Matrix](https://guma-robots.github.io/unitree-go2-edu-sdk2-ros2-preflight-checker/) · [GitHub Pages Guide](docs/SDK2_ROS2_PREFLIGHT_ZH_EN.md) · [GUMA Robots](https://www.lllrobots.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-go2-edu-sdk2-ros2-preflight-checker) · [JiFuBao Pre-Owned Lab Units](https://robotandpet.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-go2-edu-sdk2-ros2-preflight-checker)

---

<!-- HERO_VISUAL_30S:START -->
<table>
  <tr>
    <td width="36%"><img src="https://robotandpet.com/api/v1/assets/real-shots/go2-edu-bj-front.webp" alt="Unitree Go2 EDU hardware front view"></td>
    <td><strong>30-Second Preflight Check (No Dependencies):</strong><br><code>git clone https://github.com/guma-robots/unitree-go2-edu-sdk2-ros2-preflight-checker.git &amp;&amp; cd unitree-go2-edu-sdk2-ros2-preflight-checker &amp;&amp; PYTHONPATH=src python3 -m unitree_go2_preflight.cli demo</code><br><br>Verify <code>Orin NX</code>, <code>unitree_sdk2</code>, <code>CycloneDDS</code> MTU/XML, LiDAR subnet, and 48-point pre-owned BMS readiness · <a href="https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_hero&utm_campaign=unitree-go2-edu-sdk2-ros2-preflight-checker"><strong>JiFuBao 48-Pt Used Lab Units</strong></a> · <a href="https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_hero&utm_campaign=unitree-go2-edu-sdk2-ros2-preflight-checker"><strong>Robots Studio Demo</strong></a></td>
  </tr>
</table>
<!-- HERO_VISUAL_30S:END -->

## Why robotics labs run this before first power-on

Most lab setup delays on Unitree `Go2` and `G1` platforms happen before any locomotion or SLAM node runs:

1. Buying a `Go2 Air` or `Go2 Pro` assuming secondary `Orin NX` SSH and low-level `rt/lowcmd` control are available out of the box.
2. Forgetting `CYCLONEDDS_URI`, binding DDS to loopback `lo`, leaving `MTU < 1500`, or sharing `ROS_DOMAIN_ID=0` across multiple robots on the same lab VLAN.
3. Plugging in an Ethernet `Livox Mid-360` or `Unitree L1` whose static IP sits outside the workstation NIC alias subnet or lacks `PTP`/`chrony` sync.
4. Accepting a pre-owned unit without checking the 48-point actuator/BMS report, `Orin NX` SSH handoff, hardware E-stop response, and battery `SOH >= 80%`.

`unitree-go2-edu-sdk2-ros2-preflight-checker` catches all four failure classes offline from one JSON manifest using the Python standard library only.

---

## Checked Preflight Gates

| Gate Group | Checked Fields | Pass / Warn / Reject Rule |
|---|---|---|
| Edition vs Dev Access | `platform`, `edition`, `require_lowlevel_sdk2`, `require_orin_nx_ssh`, `require_ros2_dds` | `edu` enables `Orin NX` SSH & low-level SDK2; `air` / `standard` -> `REJECT`; `pro` -> `REJECT` for low-level/Orin NX, `WARN` if high-level bridge only |
| CycloneDDS & NIC | `cyclonedds_uri_set`, `rmw_implementation`, `network_interface`, `mtu`, `domain_id`, `subnet_cidr`, `robot_ip`, `host_ip`, `multicast_enabled`, `unicast_peers` | `CYCLONEDDS_URI` required for ROS 2; loopback rejected; `MTU < 1500` -> `REJECT`; `domain_id` outside `[0, 232]` -> `REJECT` (`0` -> `WARN`); IP mismatch/collision -> `REJECT`; `RMW != rmw_cyclonedds_cpp` -> `WARN` |
| LiDAR & Sensor Parity | `lidar_model`, `lidar_subnet_cidr`, `lidar_ip`, `host_lidar_ip`, `ptp_or_timesync_ok`, `imu_frame_present` | Ethernet LiDAR (`mid360_eth`, `l1_eth`, `hesai_xt16`) requires valid non-colliding subnet parity; missing `PTP`/time sync -> `WARN`; missing IMU frame -> `REJECT` |
| Pre-Owned 48-Pt & Safety | `preowned_unit`, `inspection_48pt_passed`, `orin_ssh_verified`, `estop_keyfob_tested`, `battery_soh_pct` | Pre-owned without 48-pt pass -> `REJECT`; missing `Orin NX` SSH verification -> `REJECT`; untested E-stop -> `REJECT`; `SOH < 70%` -> `REJECT`, `70-79.9%` -> `WARN` |

---

## Quick Start

```bash
git clone https://github.com/guma-robots/unitree-go2-edu-sdk2-ros2-preflight-checker.git
cd unitree-go2-edu-sdk2-ros2-preflight-checker

# Run bundled Go2 EDU + Mid-360 demo
PYTHONPATH=src python3 -m unitree_sdk2_preflight.cli demo

# Audit passing EDU manifest and rejecting Air/misconfigured manifest
PYTHONPATH=src python3 -m unitree_sdk2_preflight.cli audit examples/go2_edu_mid360_pass.json --json
PYTHONPATH=src python3 -m unitree_sdk2_preflight.cli audit examples/go2_air_cyclonedds_reject.json

# Run 12 unit tests
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

---

## Engineering & Pre-Owned Lab Support

- **New EDU Lab Delivery & SDK2 Integration (GUMA Robots)**: [Robots Studio Demo](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme&utm_campaign=unitree-go2-edu-sdk2-ros2-preflight-checker) · [DAQ Center Demo](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme&utm_campaign=unitree-go2-edu-sdk2-ros2-preflight-checker) · [GoOM Robot Specs](https://goomrobot.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-go2-edu-sdk2-ros2-preflight-checker)
- **48-Point Inspected Pre-Owned Unitree Units (JiFuBao)**: [robotandpet.com](https://robotandpet.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-go2-edu-sdk2-ros2-preflight-checker)
- **Contact**: `hi@lllrobots.com` · `hello@info.robotandpet.com` · WhatsApp `+86 199 0379 9558`

License: `MIT`
