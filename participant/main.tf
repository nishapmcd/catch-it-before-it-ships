terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "us-east-1"
}

# ── S3 BUCKET ──────────────────────────────────────────────────────────────────
# Write your S3 bucket resource here




# ── IAM POLICY ────────────────────────────────────────────────────────────────
# Write your IAM policy resource here




# ── SECURITY GROUP ────────────────────────────────────────────────────────────
# Write your security group resource here
