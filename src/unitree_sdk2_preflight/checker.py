"""Pure-Python Unitree Go2 EDU & G1 EDU SDK2 / ROS 2 CycloneDDS preflight checks."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import ipaddress
import math
from typing import Any, Dict, List


SUPPORTED_PLATFORMS = {"go2", "g1"}
SUPPORTED_EDITIONS = {"edu", "pro", "air", "standard"}
SUPPORTED_LIDARS = {"l1_uart", "l1_eth", "mid360_eth", "hesai_xt16", "none"}

DEFAULT_DEMO_MANIFEST: Dict[str, Any] = {
    "unit_id": "go2_edu_lab_demo_01",
    "platform": "go2",
    "edition": "edu",
    "ros2_distro": "humble",
    "rmw_implementation": "rmw_cyclonedds_cpp",
    "cyclonedds_uri_set": True,
    "network_interface": "enp3s0",
    "mtu": 1500,
    "domain_id": 12,
    "subnet_cidr": "198.51.100.0/24",
    "robot_ip": "198.51.100.161",
    "host_ip": "198.51.100.10",
    "multicast_enabled": True,
    "unicast_peers": [],
    "single_host_sim": False,
    "require_lowlevel_sdk2": True,
    "require_orin_nx_ssh": True,
    "require_ros2_dds": True,
    "lidar_model": "mid360_eth",
    "lidar_subnet_cidr": "203.0.113.0/24",
    "lidar_ip": "203.0.113.112",
    "host_lidar_ip": "203.0.113.50",
    "ptp_or_timesync_ok": True,
    "imu_frame_present": True,
    "preowned_unit": True,
    "inspection_48pt_passed": True,
    "orin_ssh_verified": True,
    "estop_keyfob_tested": True,
    "battery_soh_pct": 92.5,
}


@dataclass(frozen=True)
class PreflightFinding:
    """Single validation outcome with severity and deterministic remediation."""

    code: str
    severity: str
    message: str
    remediation: str


@dataclass(frozen=True)
class PreflightReport:
    """Structured SDK2 / CycloneDDS / LiDAR / 48-pt lab readiness verdict."""

    unit_id: str
    platform: str
    edition: str
    status: str
    sdk2_lowlevel_unlocked: bool
    orin_nx_unlocked: bool
    cyclonedds_ok: bool
    lidar_subnet_ok: bool
    battery_soh_pct: float
    findings: List[PreflightFinding]

    def to_dict(self) -> Dict[str, Any]:
        payload = asdict(self)
        payload["findings"] = [asdict(item) for item in self.findings]
        return payload


def _finite_number(value: Any, field_name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field_name} must be a finite number")
    num = float(value)
    if not math.isfinite(num):
        raise ValueError(f"{field_name} must be finite (got {value!r})")
    return num


def _parse_network(cidr: Any, field_name: str) -> ipaddress.IPv4Network:
    if not isinstance(cidr, str) or not cidr.strip():
        raise ValueError(f"{field_name} must be a non-empty IPv4 CIDR string")
    net = ipaddress.ip_network(cidr.strip(), strict=False)
    if not isinstance(net, ipaddress.IPv4Network):
        raise ValueError(f"{field_name} must be IPv4")
    return net


def _parse_ip(raw: Any, field_name: str) -> ipaddress.IPv4Address:
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError(f"{field_name} must be a non-empty IPv4 address string")
    addr = ipaddress.ip_address(raw.strip())
    if not isinstance(addr, ipaddress.IPv4Address):
        raise ValueError(f"{field_name} must be an IPv4 address")
    return addr


def audit_preflight(manifest: Dict[str, Any]) -> PreflightReport:
    """Evaluate Unitree Go2/G1 EDU SDK2, ROS 2 CycloneDDS, LiDAR, and 48-pt lab gates."""
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be a JSON object")

    unit_id = str(manifest.get("unit_id") or "unknown_unit").strip()
    platform = str(manifest.get("platform") or "").strip().lower()
    edition = str(manifest.get("edition") or "").strip().lower()
    if platform not in SUPPORTED_PLATFORMS:
        raise ValueError(f"unsupported platform {platform!r}; expected one of {sorted(SUPPORTED_PLATFORMS)}")
    if edition not in SUPPORTED_EDITIONS:
        raise ValueError(f"unsupported edition {edition!r}; expected one of {sorted(SUPPORTED_EDITIONS)}")

    lidar_model = str(manifest.get("lidar_model") or "none").strip().lower()
    if lidar_model not in SUPPORTED_LIDARS:
        raise ValueError(f"unsupported lidar_model {lidar_model!r}; expected one of {sorted(SUPPORTED_LIDARS)}")

    soh_pct = _finite_number(manifest.get("battery_soh_pct"), "battery_soh_pct")
    if soh_pct < 0.0 or soh_pct > 100.0:
        raise ValueError("battery_soh_pct must be between 0 and 100")

    mtu = _finite_number(manifest.get("mtu"), "mtu")
    domain_id_num = _finite_number(manifest.get("domain_id"), "domain_id")
    if int(domain_id_num) != domain_id_num:
        raise ValueError("domain_id must be an integer")
    domain_id = int(domain_id_num)

    findings: List[PreflightFinding] = []

    req_lowlevel = bool(manifest.get("require_lowlevel_sdk2", True))
    req_orin = bool(manifest.get("require_orin_nx_ssh", True))
    req_ros2 = bool(manifest.get("require_ros2_dds", True))

    sdk2_unlocked = edition == "edu"
    orin_unlocked = edition == "edu"

    # 1. Edition vs SDK2 / Orin NX boundary
    if edition in {"air", "standard"}:
        if req_lowlevel or req_orin or req_ros2:
            findings.append(
                PreflightFinding(
                    code="EDITION_LOCKED_FOR_DEV",
                    severity="REJECT",
                    message=(
                        f"{platform.upper()} {edition.upper()} does not unlock Orin NX SSH or "
                        "low-level unitree_sdk2 / full ROS 2 dev control."
                    ),
                    remediation="Select an EDU-unlocked unit (Go2 EDU / G1 EDU) for secondary robotics development.",
                )
            )
    elif edition == "pro":
        if req_lowlevel or req_orin:
            findings.append(
                PreflightFinding(
                    code="PRO_LACKS_EDU_ORIN_LOWLEVEL",
                    severity="REJECT",
                    message=(
                        f"{platform.upper()} PRO lacks the EDU Orin NX compute payload and "
                        "unrestricted low-level rt/lowcmd SDK2 unlock."
                    ),
                    remediation="Upgrade or procure EDU configuration with Orin NX dev access before lab deployment.",
                )
            )
        elif req_ros2:
            findings.append(
                PreflightFinding(
                    code="PRO_HIGHLEVEL_ONLY",
                    severity="WARN",
                    message="PRO supports high-level app/bridge modes only without onboard Orin NX ROS 2 workspace.",
                    remediation="Run external companion compute or confirm EDU compute for onboard SLAM/Nav2.",
                )
            )

    # 2. CycloneDDS & NIC / Subnet checks
    cyclonedds_ok = True
    single_host_sim = bool(manifest.get("single_host_sim", False))
    nic = str(manifest.get("network_interface") or "").strip()
    rmw = str(manifest.get("rmw_implementation") or "").strip()
    dds_uri_set = bool(manifest.get("cyclonedds_uri_set", False))
    multicast_enabled = bool(manifest.get("multicast_enabled", True))
    unicast_peers = manifest.get("unicast_peers") or []
    if not isinstance(unicast_peers, list):
        raise ValueError("unicast_peers must be a list of IPv4 strings")

    if req_ros2 and not dds_uri_set:
        cyclonedds_ok = False
        findings.append(
            PreflightFinding(
                code="MISSING_CYCLONEDDS_URI",
                severity="REJECT",
                message="CYCLONEDDS_URI is not configured; ROS 2 may bind to the wrong interface or loopback.",
                remediation="Export CYCLONEDDS_URI pointing to a pinned XML profile bound to the wired robot NIC.",
            )
        )

    if rmw and rmw != "rmw_cyclonedds_cpp":
        findings.append(
            PreflightFinding(
                code="NON_CYCLONEDDS_RMW",
                severity="WARN",
                message=f"RMW_IMPLEMENTATION={rmw!r} differs from Unitree SDK2 standard 'rmw_cyclonedds_cpp'.",
                remediation="Set RMW_IMPLEMENTATION=rmw_cyclonedds_cpp to prevent DDS discovery mismatch.",
            )
        )

    if not nic or (not single_host_sim and nic.lower() in {"lo", "lo0", "loopback"}):
        cyclonedds_ok = False
        findings.append(
            PreflightFinding(
                code="INVALID_DDS_INTERFACE",
                severity="REJECT",
                message=f"Invalid network_interface={nic!r} for physical robot DDS link.",
                remediation="Bind CycloneDDS to the physical Ethernet interface connected to the robot switch.",
            )
        )

    if mtu < 1500:
        cyclonedds_ok = False
        findings.append(
            PreflightFinding(
                code="MTU_TOO_SMALL",
                severity="REJECT",
                message=f"Interface MTU={int(mtu)} is below 1500 bytes, risking PointCloud2/DDS fragmentation loss.",
                remediation="Raise wired NIC MTU to at least 1500 bytes (or 9000 for high-rate sensor streams).",
            )
        )

    if domain_id < 0 or domain_id > 232:
        cyclonedds_ok = False
        findings.append(
            PreflightFinding(
                code="INVALID_ROS_DOMAIN_ID",
                severity="REJECT",
                message=f"ROS_DOMAIN_ID={domain_id} is outside valid DDS domain range [0, 232].",
                remediation="Choose a dedicated integer ROS_DOMAIN_ID in [1, 101] per robot cell.",
            )
        )
    elif domain_id == 0:
        findings.append(
            PreflightFinding(
                code="SHARED_DEFAULT_DOMAIN_ZERO",
                severity="WARN",
                message="ROS_DOMAIN_ID=0 risks cross-robot topic collisions in multi-unit labs.",
                remediation="Assign a non-zero domain ID (for example 10-99) per physical robot.",
            )
        )

    net = _parse_network(manifest.get("subnet_cidr"), "subnet_cidr")
    robot_ip = _parse_ip(manifest.get("robot_ip"), "robot_ip")
    host_ip = _parse_ip(manifest.get("host_ip"), "host_ip")
    if robot_ip == host_ip:
        cyclonedds_ok = False
        findings.append(
            PreflightFinding(
                code="ROBOT_HOST_IP_COLLISION",
                severity="REJECT",
                message=f"robot_ip and host_ip both equal {robot_ip}.",
                remediation="Assign distinct host and robot IPv4 addresses within the robot subnet.",
            )
        )
    if robot_ip not in net or host_ip not in net:
        cyclonedds_ok = False
        findings.append(
            PreflightFinding(
                code="DDS_SUBNET_MISMATCH",
                severity="REJECT",
                message=f"robot_ip={robot_ip} or host_ip={host_ip} falls outside subnet_cidr={net}.",
                remediation="Align host workstation NIC static IP and robot control IP on the same /24 subnet.",
            )
        )

    if not multicast_enabled and len(unicast_peers) == 0:
        cyclonedds_ok = False
        findings.append(
            PreflightFinding(
                code="NO_MULTICAST_OR_UNICAST_PEERS",
                severity="REJECT",
                message="Multicast is disabled and unicast_peers is empty; DDS participants cannot discover each other.",
                remediation="Enable multicast on the wired link or list explicit <Peer address=.../> unicast targets.",
            )
        )

    # 3. LiDAR & Sensor Parity
    lidar_subnet_ok = True
    imu_ok = bool(manifest.get("imu_frame_present", True))
    ptp_ok = bool(manifest.get("ptp_or_timesync_ok", True))

    if lidar_model in {"l1_eth", "mid360_eth", "hesai_xt16"}:
        lnet = _parse_network(manifest.get("lidar_subnet_cidr"), "lidar_subnet_cidr")
        lip = _parse_ip(manifest.get("lidar_ip"), "lidar_ip")
        hlip = _parse_ip(manifest.get("host_lidar_ip"), "host_lidar_ip")
        if lip == hlip or lip not in lnet or hlip not in lnet:
            lidar_subnet_ok = False
            findings.append(
                PreflightFinding(
                    code="LIDAR_SUBNET_MISMATCH",
                    severity="REJECT",
                    message=f"LiDAR IP {lip} and host LiDAR IP {hlip} are inconsistent with {lnet}.",
                    remediation="Place the host LiDAR NIC alias on the same subnet as the Ethernet LiDAR without IP collision.",
                )
            )
        if lidar_model in {"mid360_eth", "hesai_xt16"} and not ptp_ok:
            findings.append(
                PreflightFinding(
                    code="LIDAR_TIMESYNC_MISSING",
                    severity="WARN",
                    message=f"{lidar_model} lacks PTP/chrony time sync; LIO/SLAM scans may drift vs IMU.",
                    remediation="Enable ptpd/chrony between host Orin NX and Ethernet LiDAR before recording.",
                )
            )
    elif lidar_model == "none":
        findings.append(
            PreflightFinding(
                code="NO_LIDAR_CONFIGURED",
                severity="WARN",
                message="lidar_model is 'none'; onboard 3D SLAM and obstacle mapping will be unavailable.",
                remediation="Attach Unitree L1 or Livox Mid-360 if running autonomous Nav2 missions.",
            )
        )

    if not imu_ok:
        lidar_subnet_ok = False
        findings.append(
            PreflightFinding(
                code="IMU_FRAME_MISSING",
                severity="REJECT",
                message="IMU topic/frame health check is False; odometry and locomotion state estimation fail closed.",
                remediation="Verify /imu or rt/lowstate IMU packets before launching navigation or RL policies.",
            )
        )

    # 4. Pre-owned 48-point & lab safety gates
    preowned = bool(manifest.get("preowned_unit", False))
    insp_48 = bool(manifest.get("inspection_48pt_passed", False))
    orin_ssh_ok = bool(manifest.get("orin_ssh_verified", False))
    estop_ok = bool(manifest.get("estop_keyfob_tested", False))

    if preowned and not insp_48:
        findings.append(
            PreflightFinding(
                code="MISSING_48PT_PREOWNED_INSPECTION",
                severity="REJECT",
                message="Pre-owned lab robot is missing a verified 48-point inspection report.",
                remediation="Complete a 48-point actuator, reducer, BMS, and Orin NX inspection before lab deployment.",
            )
        )
    if req_orin and not orin_ssh_ok:
        findings.append(
            PreflightFinding(
                code="ORIN_SSH_UNVERIFIED",
                severity="REJECT",
                message="Orin NX SSH login/credentials are unverified for lab handoff.",
                remediation="Verify SSH access and sudo permissions on the EDU Orin NX board prior to shipping.",
            )
        )
    if not estop_ok:
        findings.append(
            PreflightFinding(
                code="ESTOP_NOT_TESTED",
                severity="REJECT",
                message="Physical hardware E-stop / remote damping keyfob has not been verified.",
                remediation="Test damping stop response on a cradle before commanding rt/lowcmd torques.",
            )
        )

    if soh_pct < 70.0:
        findings.append(
            PreflightFinding(
                code="BATTERY_SOH_TOO_LOW",
                severity="REJECT",
                message=f"Battery SOH {soh_pct:.1f}% is below 70.0% minimum lab threshold.",
                remediation="Replace or re-cell the battery pack before sustained lab sessions.",
            )
        )
    elif soh_pct < 80.0:
        findings.append(
            PreflightFinding(
                code="BATTERY_SOH_DEGRADED",
                severity="WARN",
                message=f"Battery SOH {soh_pct:.1f}% is Grade C (70-79.9%); expect shorter continuous run time.",
                remediation="Monitor pack sag under peak torque or keep a spare Grade A/B battery ready.",
            )
        )

    severities = {item.severity for item in findings}
    if "REJECT" in severities:
        status = "REJECT"
    elif "WARN" in severities:
        status = "WARN"
    else:
        status = "PASS"

    return PreflightReport(
        unit_id=unit_id,
        platform=platform,
        edition=edition,
        status=status,
        sdk2_lowlevel_unlocked=sdk2_unlocked,
        orin_nx_unlocked=orin_unlocked,
        cyclonedds_ok=cyclonedds_ok,
        lidar_subnet_ok=lidar_subnet_ok,
        battery_soh_pct=round(soh_pct, 1),
        findings=findings,
    )
