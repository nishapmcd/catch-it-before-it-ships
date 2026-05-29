# ============================================================
# REFERENCE — Clean, Compliant Terraform
# This file is the instructor reference and late-joiner
# catch-up. Do not scan this directory during the session.
# Participants work in participant/main.tf only.
# ============================================================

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
# NIST 800-53 Rev 5: SC-28, AC-3, AC-22, AU-2, AU-12, CP-9

resource "aws_s3_bucket" "data" {
  bucket = "catch-it-before-it-ships-<your-initials>"

  tags = {
    Name        = "catch-it-before-it-ships-data"
    Environment = "lab"
  }
}

# SC-28 — Protection of Information at Rest
resource "aws_s3_bucket_server_side_encryption_configuration" "data" {
  bucket = aws_s3_bucket.data.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

# AC-3, AC-22 — Access Enforcement, Publicly Accessible Content
resource "aws_s3_bucket_public_access_block" "data" {
  bucket                  = aws_s3_bucket.data.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# CP-9 — System Backup
resource "aws_s3_bucket_versioning" "data" {
  bucket = aws_s3_bucket.data.id
  versioning_configuration { status = "Enabled" }
}

# AU-2, AU-12 — Event Logging, Audit Record Generation
resource "aws_s3_bucket" "logs" {
  bucket = "catch-it-before-it-ships-<your-initials>-logs"

  tags = {
    Name        = "catch-it-before-it-ships-logs"
    Environment = "lab"
  }
}

resource "aws_s3_bucket_logging" "data" {
  bucket        = aws_s3_bucket.data.id
  target_bucket = aws_s3_bucket.logs.id
  target_prefix = "access-logs/"
}

resource "aws_s3_bucket_versioning" "logs" {
  bucket = aws_s3_bucket.logs.id
  versioning_configuration { status = "Enabled" }
}

resource "aws_s3_bucket_public_access_block" "logs" {
  bucket                  = aws_s3_bucket.logs.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}


# ── IAM POLICY ────────────────────────────────────────────────────────────────
# NIST 800-53 Rev 5: AC-3, AC-6, AC-2

# AC-3, AC-6 — Access Enforcement, Least Privilege
resource "aws_iam_policy" "read_only" {
  name        = "catch-it-before-it-ships-read-only"
  description = "Scoped read-only S3 policy for lab"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["s3:GetObject", "s3:ListBucket"]
      Resource = [
        aws_s3_bucket.data.arn,
        "${aws_s3_bucket.data.arn}/*"
      ]
    }]
  })
}

# AC-2 — Account Management (policies attached to roles, not users directly)
resource "aws_iam_role" "app" {
  name = "catch-it-before-it-ships-app-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "app" {
  role       = aws_iam_role.app.name
  policy_arn = aws_iam_policy.read_only.arn
}


# ── SECURITY GROUP ────────────────────────────────────────────────────────────
# NIST 800-53 Rev 5: SC-7

# SC-7 — Boundary Protection
resource "aws_security_group" "app" {
  name        = "catch-it-before-it-ships-app-sg"
  description = "App security group for lab"

  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["10.0.0.0/8"]
    description = "HTTPS from internal network only"
  }

  egress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "HTTPS egress only"
  }
}
