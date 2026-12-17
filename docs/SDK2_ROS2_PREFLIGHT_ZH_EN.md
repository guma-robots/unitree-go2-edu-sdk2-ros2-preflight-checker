# Unitree Go2 EDU & G1 EDU SDK2 / ROS 2 Preflight Rules (EN / 中文)

Reference thresholds implemented in `unitree_sdk2_preflight.checker.audit_preflight`:

1. **Edition Gate (`go2` / `g1`)**
   - `edu`: exposes `Orin NX` SSH, `unitree_sdk2` `rt/lowcmd` / `rt/lowstate`, and full `ROS 2 CycloneDDS` topics.
   - `air` / `standard`: rejected (`EDITION_LOCKED_FOR_DEV`) when low-level SDK2, Orin NX SSH, or full ROS 2 dev access is required.
   - `pro`: rejected (`PRO_LACKS_EDU_ORIN_LOWLEVEL`) when low-level torque control or Orin NX compute is required; warns (`PRO_HIGHLEVEL_ONLY`) for high-level bridge setups.

2. **CycloneDDS & Wired NIC Gates**
   - `cyclonedds_uri_set == True` required for `require_ros2_dds=True`.
   - `rmw_implementation` expected to be `rmw_cyclonedds_cpp`.
   - `network_interface` must be a physical Ethernet NIC unless `single_host_sim=True`.
   - `mtu >= 1500` required to keep PointCloud2 and DDS messages unfragmented.
   - `domain_id` must fall in `[0, 232]`; `0` triggers `SHARED_DEFAULT_DOMAIN_ZERO`.
   - `robot_ip` and `host_ip` must be distinct IPv4 addresses inside `subnet_cidr`.
   - Either `multicast_enabled=True` or non-empty `unicast_peers` is required.

3. **LiDAR & IMU Parity**
   - Ethernet LiDAR (`mid360_eth`, `l1_eth`, `hesai_xt16`) requires distinct `lidar_ip` and `host_lidar_ip` inside `lidar_subnet_cidr`.
   - `ptp_or_timesync_ok=False` raises `LIDAR_TIMESYNC_MISSING` warning on Ethernet LiDARs.
   - `imu_frame_present=False` fails closed (`REJECT`).

4. **Pre-Owned 48-Point Lab Readiness (`robotandpet.com` / `lllrobots.com`)**
   - `preowned_unit=True` requires `inspection_48pt_passed=True`.
   - `orin_ssh_verified=True` required when `require_orin_nx_ssh=True`.
   - `estop_keyfob_tested=True` required before actuator torque experiments.
   - `battery_soh_pct`: `< 70%` -> `REJECT`, `70-79.9%` -> `WARN`, `>= 80%` -> `PASS`.
