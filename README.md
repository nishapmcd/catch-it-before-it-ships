# Catch It Before It Ships

**GRC Engineering Club**
Automate Compliance Scanning with Checkov & Framework Mapping

---

## What You Will Build

You will write compliant Terraform for three AWS resources, run a pre-scan confirming zero findings, deliberately introduce misconfigurations, and generate a NIST 800-53 Rev 5 mapped compliance report from your own code.

**Walkaway artifact:** `participant/compliance-report.md` - a real compliance report generated from infrastructure you wrote and deliberately broke.

---

## Repo Structure

```
catch-it-before-it-ships/
├── .devcontainer/
│   ├── devcontainer.json       # Codespaces config
│   └── setup.sh                # Installs Terraform + Checkov
├── participant/
│   └── main.tf                 # <- you write here
├── terraform/
│   └── reference.tf            # clean reference (read-only)
├── scripts/
│   └── parse_report.py         # Checkov JSON -> markdown report
├── .checkov.yaml               # skips checks not applicable in lab
└── README.md
```

---

## Pre-Requisites

Complete before joining the session.

- Completed the Terraform 101 lab
- GitHub account with Codespaces access (free tier is fine)
- Your own copy of this repo created from the template (steps below)

### Step 1 - Create Your Own Copy

1. Click the green **Use this template** button near the top right of this page
2. Click **Create a new repository**
3. Give your repo a name (e.g. `catch-it-before-it-ships`)
4. Leave it set to **Public** or **Private** - either is fine
5. Click **Create repository**

### Step 2 - Open Your Copy in Codespaces

1. Go to your newly created repo
2. Click the green **Code** button near the top right
3. Click the **Codespaces** tab
4. Click **Create codespace on main**
5. Wait 60 to 90 seconds for the environment to build. Terraform and Checkov install automatically.
6. When the editor loads, open the terminal: **Terminal > New Terminal**

### Smoke Test

Run both commands in the Codespace terminal. If both return output without errors, you are ready.

```bash
# 1. Confirm Terraform is installed
terraform version

# 2. Confirm Checkov is installed and can see the participant directory
checkov -d participant/ --framework terraform
```

**Expected output:** `terraform version` returns a version number. The Checkov command returns `Passed checks: 0, Failed checks: 0`. Zero findings on an empty file is the green light.

---

## Running the Scan

From the repo root:

```bash
# Step 1 - human-readable output in the terminal
checkov -d participant/ --framework terraform

# Step 2 - machine-readable JSON (what a pipeline or platform consumes)
checkov -d participant/ --framework terraform -o json > participant/results.json

# Step 3 - human-readable compliance report (what an auditor reads)
checkov -d participant/ --framework terraform -o json \
  | python3 scripts/parse_report.py > participant/compliance-report.md
```

Open `participant/compliance-report.md` to see your findings mapped to NIST 800-53 Rev 5 controls. Open `participant/results.json` to see the raw machine-readable output.

---

## The Six Misconfigurations

| Resource | Core | NIST 800-53 | Stretch | NIST 800-53 |
|---|---|---|---|---|
| S3 Bucket | Versioning disabled | CP-9 | Access logging disabled | AU-2, AU-12 |
| IAM Policy | Policy attached directly to user | AC-2, AC-6 | Wildcard action and resource (`*`) | AC-3, AC-6 |
| Security Group | SSH open to `0.0.0.0/0` | SC-7 | RDP open to `0.0.0.0/0` | SC-7 |
