import copy
import json
from pathlib import Path
import tempfile
import unittest

from unitree_sdk2_preflight import DEFAULT_DEMO_MANIFEST, audit_preflight
from unitree_sdk2_preflight.cli import main as cli_main


class TestSdk2Preflight(unittest.TestCase):
    def test_01_demo_go2_edu_mid360_passes_clean(self) -> None:
        report = audit_preflight(copy.deepcopy(DEFAULT_DEMO_MANIFEST))
        self.assertEqual(report.status, "PASS")
        self.assertTrue(report.sdk2_lowlevel_unlocked)
        self.assertTrue(report.orin_nx_unlocked)
        self.assertTrue(report.cyclonedds_ok)
        self.assertTrue(report.lidar_subnet_ok)
        self.assertEqual(report.findings, [])

    def test_02_go2_air_rejected_when_sdk2_or_orin_required(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_MANIFEST)
        cfg["edition"] = "air"
        report = audit_preflight(cfg)
        self.assertEqual(report.status, "REJECT")
        self.assertFalse(report.sdk2_lowlevel_unlocked)
        self.assertIn("EDITION_LOCKED_FOR_DEV", {f.code for f in report.findings})

    def test_03_go2_pro_rejected_for_lowlevel_and_warns_highlevel_only(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_MANIFEST)
        cfg["edition"] = "pro"
        r1 = audit_preflight(cfg)
        self.assertEqual(r1.status, "REJECT")
        self.assertIn("PRO_LACKS_EDU_ORIN_LOWLEVEL", {f.code for f in r1.findings})

        cfg["require_lowlevel_sdk2"] = False
        cfg["require_orin_nx_ssh"] = False
        r2 = audit_preflight(cfg)
        self.assertEqual(r2.status, "WARN")
        self.assertIn("PRO_HIGHLEVEL_ONLY", {f.code for f in r2.findings})

    def test_04_missing_cyclonedds_uri_or_loopback_rejected(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_MANIFEST)
        cfg["cyclonedds_uri_set"] = False
        cfg["network_interface"] = "lo"
        report = audit_preflight(cfg)
        self.assertEqual(report.status, "REJECT")
        self.assertFalse(report.cyclonedds_ok)
        codes = {f.code for f in report.findings}
        self.assertIn("MISSING_CYCLONEDDS_URI", codes)
        self.assertIn("INVALID_DDS_INTERFACE", codes)

    def test_05_mtu_below_1500_and_invalid_domain_id_rejected(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_MANIFEST)
        cfg["mtu"] = 1280
        cfg["domain_id"] = 250
        report = audit_preflight(cfg)
        self.assertEqual(report.status, "REJECT")
        codes = {f.code for f in report.findings}
        self.assertIn("MTU_TOO_SMALL", codes)
        self.assertIn("INVALID_ROS_DOMAIN_ID", codes)

    def test_06_domain_zero_and_non_cyclonedds_rmw_warn(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_MANIFEST)
        cfg["domain_id"] = 0
        cfg["rmw_implementation"] = "rmw_fastrtps_cpp"
        report = audit_preflight(cfg)
        self.assertEqual(report.status, "WARN")
        codes = {f.code for f in report.findings}
        self.assertIn("SHARED_DEFAULT_DOMAIN_ZERO", codes)
        self.assertIn("NON_CYCLONEDDS_RMW", codes)

    def test_07_subnet_mismatch_ip_collision_and_no_discovery_rejected(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_MANIFEST)
        cfg["host_ip"] = "203.0.113.10"
        cfg["multicast_enabled"] = False
        cfg["unicast_peers"] = []
        r1 = audit_preflight(cfg)
        codes = {f.code for f in r1.findings}
        self.assertIn("DDS_SUBNET_MISMATCH", codes)
        self.assertIn("NO_MULTICAST_OR_UNICAST_PEERS", codes)

        cfg2 = copy.deepcopy(DEFAULT_DEMO_MANIFEST)
        cfg2["host_ip"] = cfg2["robot_ip"]
        r2 = audit_preflight(cfg2)
        self.assertIn("ROBOT_HOST_IP_COLLISION", {f.code for f in r2.findings})

    def test_08_lidar_subnet_mismatch_and_timesync_warning(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_MANIFEST)
        cfg["host_lidar_ip"] = "198.51.100.99"
        cfg["ptp_or_timesync_ok"] = False
        report = audit_preflight(cfg)
        self.assertEqual(report.status, "REJECT")
        self.assertFalse(report.lidar_subnet_ok)
        codes = {f.code for f in report.findings}
        self.assertIn("LIDAR_SUBNET_MISMATCH", codes)
        self.assertIn("LIDAR_TIMESYNC_MISSING", codes)

    def test_09_preowned_48pt_orin_ssh_and_estop_gates(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_MANIFEST)
        cfg["preowned_unit"] = True
        cfg["inspection_48pt_passed"] = False
        cfg["orin_ssh_verified"] = False
        cfg["estop_keyfob_tested"] = False
        report = audit_preflight(cfg)
        self.assertEqual(report.status, "REJECT")
        codes = {f.code for f in report.findings}
        self.assertIn("MISSING_48PT_PREOWNED_INSPECTION", codes)
        self.assertIn("ORIN_SSH_UNVERIFIED", codes)
        self.assertIn("ESTOP_NOT_TESTED", codes)

    def test_10_battery_soh_thresholds_and_g1_edu_l1_uart(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_MANIFEST)
        cfg["platform"] = "g1"
        cfg["lidar_model"] = "l1_uart"
        cfg["battery_soh_pct"] = 75.0
        r_warn = audit_preflight(cfg)
        self.assertEqual(r_warn.status, "WARN")
        self.assertIn("BATTERY_SOH_DEGRADED", {f.code for f in r_warn.findings})

        cfg["battery_soh_pct"] = 64.0
        r_rej = audit_preflight(cfg)
        self.assertEqual(r_rej.status, "REJECT")
        self.assertIn("BATTERY_SOH_TOO_LOW", {f.code for f in r_rej.findings})

    def test_11_nan_soh_or_bad_domain_fails_closed(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_MANIFEST)
        cfg["battery_soh_pct"] = float("nan")
        with self.assertRaises(ValueError):
            audit_preflight(cfg)

        cfg2 = copy.deepcopy(DEFAULT_DEMO_MANIFEST)
        cfg2["domain_id"] = 1.5
        with self.assertRaises(ValueError):
            audit_preflight(cfg2)

    def test_12_cli_demo_audit_strict_and_json(self) -> None:
        self.assertEqual(cli_main(["demo", "--json"]), 0)
        cfg = copy.deepcopy(DEFAULT_DEMO_MANIFEST)
        cfg["domain_id"] = 0
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "warn_cfg.json"
            p.write_text(json.dumps(cfg), encoding="utf-8")
            self.assertEqual(cli_main(["audit", str(p)]), 0)
            self.assertEqual(cli_main(["audit", str(p), "--strict"]), 1)


if __name__ == "__main__":
    unittest.main()
