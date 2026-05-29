#!/usr/bin/env python3
"""
parse_report.py
---------------
Reads Checkov JSON output from stdin and writes a NIST 800-53 Rev 5
mapped markdown compliance report to stdout.

Compliance framework mappings and severity are statically mapped by
check ID — the free tier of Checkov does not return this data in its
JSON output.

Usage:
    checkov -d participant/ --framework terraform -o json \
      | python3 scripts/parse_report.py > participant/compliance-report.md
"""

import json
import sys
from datetime import datetime, timezone


# Checkov check ID -> NIST 800-53 Rev 5 control mapping
# Covers all checks that fire against the three workshop resources
CONTROL_MAP = {
    # ── S3 ───────────────────────────────────────────────────────────────────
    "CKV_AWS_19":  ["SC-13", "SC-28"],        # Encryption at rest
    "CKV_AWS_145": ["SC-13", "SC-28"],        # KMS encryption (skipped in lab)
    "CKV_AWS_20":  ["AC-3", "AC-22"],         # ACL public read
    "CKV_AWS_57":  ["AC-3", "AC-22"],         # ACL public write
    "CKV_AWS_93":  ["AC-3"],                  # Bucket policy lockout prevention
    "CKV_AWS_53":  ["AC-3", "AC-22"],         # Block public ACLs
    "CKV_AWS_54":  ["AC-3", "AC-22"],         # Block public policy
    "CKV_AWS_55":  ["AC-3", "AC-22"],         # Ignore public ACLs
    "CKV_AWS_56":  ["AC-3", "AC-22"],         # Restrict public buckets
    "CKV2_AWS_6":  ["AC-3", "AC-22", "SC-7"], # Public access block attached
    "CKV_AWS_21":  ["CP-9", "CP-10"],         # Versioning enabled
    "CKV_AWS_18":  ["AU-2", "AU-6", "AU-12"], # Access logging enabled
    "CKV2_AWS_62": ["AU-2", "AU-6", "AU-12"], # Event notifications (skipped in lab)
    "CKV2_AWS_61": ["SI-12"],                 # Lifecycle configuration (skipped in lab)
    "CKV_AWS_144": ["CP-10"],                 # Cross-region replication (skipped in lab)
    # ── IAM ──────────────────────────────────────────────────────────────────
    "CKV_AWS_62":  ["AC-3", "AC-6"],          # No full admin privileges
    "CKV_AWS_63":  ["AC-3", "AC-6"],          # No wildcard actions
    "CKV_AWS_40":  ["AC-3", "AC-6"],          # Policies attached to groups/roles only
    "CKV_AWS_1":   ["AC-3", "AC-6"],          # No wildcard actions (legacy)
    "CKV_AWS_290": ["AC-3", "AC-6"],          # No write access without constraints
    "CKV_AWS_274": ["AC-2", "AC-6", "IA-2"],  # No direct user attachment
    "CKV_AWS_286": ["AC-3", "AC-6"],          # No privilege escalation
    "CKV_AWS_287": ["AC-3", "AC-6"],          # No credentials exposure
    "CKV_AWS_288": ["AC-3", "AC-6"],          # No data exfiltration
    "CKV_AWS_289": ["AC-3", "AC-6"],          # No permissions management without constraints
    "CKV_AWS_355": ["AC-3", "AC-6"],          # No wildcard resource for restrictable actions
    "CKV2_AWS_40": ["AC-3", "AC-6"],          # No full IAM privileges
    # ── Security Group ───────────────────────────────────────────────────────
    "CKV_AWS_23":  ["SC-7"],                  # Security group descriptions
    "CKV_AWS_24":  ["SC-7"],                  # No SSH from 0.0.0.0/0
    "CKV_AWS_25":  ["SC-7"],                  # No RDP from 0.0.0.0/0
    "CKV_AWS_260": ["SC-7"],                  # No HTTP from 0.0.0.0/0
    "CKV_AWS_277": ["SC-7"],                  # No all-traffic ingress
    "CKV_AWS_382": ["SC-7"],                  # No all-traffic egress
    "CKV2_AWS_5":  ["SC-7"],                  # SG attached to resource (skipped in lab)
    "CKV2_AWS_12": ["SC-7"],                  # Default SG restriction
    # ── Provider ─────────────────────────────────────────────────────────────
    "CKV_AWS_41":  ["IA-5"],                  # No hardcoded credentials
    # ── IAM User ─────────────────────────────────────────────────────────────
    "CKV2_AWS_22": ["AC-2", "IA-2"],          # No console access for IAM users
}

SEVERITY_MAP = {
    # ── S3 ───────────────────────────────────────────────────────────────────
    "CKV_AWS_19":  "HIGH",
    "CKV_AWS_145": "HIGH",
    "CKV_AWS_20":  "HIGH",
    "CKV_AWS_57":  "HIGH",
    "CKV_AWS_93":  "MEDIUM",
    "CKV_AWS_53":  "HIGH",
    "CKV_AWS_54":  "HIGH",
    "CKV_AWS_55":  "HIGH",
    "CKV_AWS_56":  "HIGH",
    "CKV2_AWS_6":  "HIGH",
    "CKV_AWS_21":  "MEDIUM",
    "CKV_AWS_18":  "MEDIUM",
    "CKV2_AWS_62": "LOW",
    "CKV2_AWS_61": "LOW",
    "CKV_AWS_144": "MEDIUM",
    # ── IAM ──────────────────────────────────────────────────────────────────
    "CKV_AWS_62":  "HIGH",
    "CKV_AWS_63":  "HIGH",
    "CKV_AWS_40":  "HIGH",
    "CKV_AWS_1":   "HIGH",
    "CKV_AWS_290": "HIGH",
    "CKV_AWS_274": "MEDIUM",
    "CKV_AWS_286": "HIGH",
    "CKV_AWS_287": "HIGH",
    "CKV_AWS_288": "HIGH",
    "CKV_AWS_289": "HIGH",
    "CKV_AWS_355": "HIGH",
    "CKV2_AWS_40": "HIGH",
    # ── Security Group ───────────────────────────────────────────────────────
    "CKV_AWS_23":  "LOW",
    "CKV_AWS_24":  "HIGH",
    "CKV_AWS_25":  "HIGH",
    "CKV_AWS_260": "HIGH",
    "CKV_AWS_277": "HIGH",
    "CKV_AWS_382": "MEDIUM",
    "CKV2_AWS_5":  "MEDIUM",
    "CKV2_AWS_12": "MEDIUM",
    # ── Provider ─────────────────────────────────────────────────────────────
    "CKV_AWS_41":  "HIGH",
    # ── IAM User ─────────────────────────────────────────────────────────────
    "CKV2_AWS_22": "MEDIUM",
}


def load_checkov_json(raw):
    """Parse Checkov JSON - handles both single-result and list formats."""
    data = json.loads(raw)
    if isinstance(data, list):
        for item in data:
            if isinstance(item, dict):
                return item
        return data[0]
    return data


def extract_results(data):
    results = data.get("results", {})
    passed = results.get("passed_checks", [])
    failed = results.get("failed_checks", [])
    return passed, failed


def get_controls(check_id):
    return CONTROL_MAP.get(check_id, ["UNMAPPED"])


def get_controls_string(check_id):
    return ", ".join(get_controls(check_id))


def get_severity(check_id):
    return SEVERITY_MAP.get(check_id, "UNKNOWN")


def get_description(check):
    return check.get("check_name") or check.get("check_id", "")


def format_resource(resource):
    parts = resource.split(".")
    if len(parts) >= 2:
        return ".".join(parts[-2:])
    return resource


def build_control_family_breakdown(failed):
    families = {}
    for check in failed:
        controls = get_controls(check.get("check_id", ""))
        for control in controls:
            family = control.split("-")[0]
            if family not in families:
                families[family] = set()
            families[family].add(control)

    lines = []
    lines.append("## Control Family Breakdown")
    lines.append("")
    lines.append("Unique controls impacted by failed checks:")
    lines.append("")
    for family in sorted(families.keys()):
        count = len(families[family])
        lines.append(f"- **{family}** - {count} control(s) affected")
    lines.append("")
    return lines


def build_report(passed, failed, scan_time):
    lines = []

    lines.append("# Compliance Report")
    lines.append(f"\n**Framework:** NIST 800-53 Rev 5  ")
    lines.append(f"**Scan time:** {scan_time}  ")
    lines.append(f"**Passed:** {len(passed)}  ")
    lines.append(f"**Failed:** {len(failed)}  ")
    lines.append("")

    total = len(passed) + len(failed)
    if total:
        score = int(len(passed) / total * 100)
        lines.append(f"**Compliance coverage score:** {score}% ({len(passed)}/{total})")
        lines.append("")
        lines.append("> Coverage score does not represent risk severity.")
        lines.append("")

    # ── Failed checks ─────────────────────────────────────────────────────────
    lines.append("## Failed Checks")
    lines.append("")
    if failed:
        lines.append("| Check ID | Resource | Controls | Severity | Description |")
        lines.append("|----------|----------|----------|----------|-------------|")
        for check in failed:
            check_id = check.get("check_id", "")
            resource = format_resource(check.get("resource", ""))
            lines.append(
                f"| `{check_id}` | `{resource}` | {get_controls_string(check_id)} "
                f"| {get_severity(check_id)} | {get_description(check)} |"
            )
    else:
        lines.append("> No failed checks. Clean baseline confirmed.")
    lines.append("")

    # ── Passed checks ─────────────────────────────────────────────────────────
    if passed:
        lines.append("## Passed Checks")
        lines.append("")
        lines.append("| Check ID | Resource | Controls |")
        lines.append("|----------|----------|----------|")
        for check in passed:
            check_id = check.get("check_id", "")
            resource = format_resource(check.get("resource", ""))
            lines.append(f"| `{check_id}` | `{resource}` | {get_controls_string(check_id)} |")
        lines.append("")

    # ── Control family breakdown ───────────────────────────────────────────────
    if failed:
        lines.extend(build_control_family_breakdown(failed))

    lines.append("---")
    lines.append("*Generated by parse_report.py - GRC Engineering Club*")

    return "\n".join(lines)


def main():
    raw = sys.stdin.read().strip()
    if not raw:
        sys.exit("No input received. Pipe Checkov JSON output to this script.")

    try:
        data = load_checkov_json(raw)
    except json.JSONDecodeError:
        sys.exit("Invalid JSON input. Ensure Checkov is run with -o json.")

    passed, failed = extract_results(data)
    scan_time = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    report = build_report(passed, failed, scan_time)
    print(report)


if __name__ == "__main__":
    main()
