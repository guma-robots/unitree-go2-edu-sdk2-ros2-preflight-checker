"""CLI entrypoint for unitree-go2-edu-sdk2-ros2-preflight-checker."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import List, Optional

from .checker import DEFAULT_DEMO_MANIFEST, PreflightReport, audit_preflight


def _format_report(report: PreflightReport) -> str:
    lines = [
        f"Unitree Go2/G1 EDU SDK2 & ROS 2 Preflight [{report.status}]",
        (
            f"  Unit / Edition : {report.unit_id} | {report.platform.upper()} {report.edition.upper()}"
            f" | SOH={report.battery_soh_pct:.1f}%"
        ),
        (
            f"  Dev & DDS Gates: sdk2_lowlevel={report.sdk2_lowlevel_unlocked}"
            f" | orin_nx={report.orin_nx_unlocked} | cyclonedds={report.cyclonedds_ok}"
            f" | lidar_imu={report.lidar_subnet_ok}"
        ),
    ]
    if not report.findings:
        lines.append("  Checks         : ALL GATES PASSED (0 warnings, 0 blockers)")
    else:
        for item in report.findings:
            lines.append(f"  [{item.severity:6s}] {item.code}: {item.message}")
            lines.append(f"           Fix: {item.remediation}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="unitree-sdk2-preflight",
        description="Zero-dependency Unitree Go2 EDU & G1 EDU SDK2 / CycloneDDS / LiDAR preflight auditor.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    for cmd_name in ("demo", "audit"):
        cmd = sub.add_parser(cmd_name)
        if cmd_name == "audit":
            cmd.add_argument("manifest", type=Path, help="Path to JSON preflight manifest")
        cmd.add_argument("--json", action="store_true", help="Emit structured JSON report")
        cmd.add_argument("--strict", action="store_true", help="Exit 1 on WARN as well as REJECT")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "demo":
            payload = dict(DEFAULT_DEMO_MANIFEST)
        else:
            payload = json.loads(args.manifest.read_text(encoding="utf-8"))
        report = audit_preflight(payload)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
    else:
        print(_format_report(report))

    if report.status == "REJECT":
        return 1
    if args.strict and report.status == "WARN":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
