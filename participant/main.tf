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

# ── S3 BUCKET ──────────────────────────────────────────────────────────
# Write your S3 bucket resource here

resource "aws_s3_bucket" "data" {
  bucket = "catch-it-before-it-ships-<your-initials>"

  tags = {
    Name        = "catch-it-before-it-ships-data"
    Environment = "lab"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "data" {
  bucket = aws_s3_bucket.data.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_public_access_block" "data" {
  bucket                  = aws_s3_bucket.data.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# resource "aws_s3_bucket_versioning" "data" {
#   bucket = aws_s3_bucket.data.id
#   versioning_configuration { status = "Enabled" }
# }


resource "aws_s3_bucket" "logs" {
  bucket = "catch-it-before-it-ships-<your-initials>-logs"

  tags = {
    Name        = "catch-it-before-it-ships-logs"
    Environment = "lab"
  }
}

#resource "aws_s3_bucket_logging" "data" {
#  bucket        = aws_s3_bucket.data.id
#  target_bucket = aws_s3_bucket.logs.id
 # target_prefix = "access-logs/"
#}

# resource "aws_s3_bucket_versioning" "logs" {
#  bucket = aws_s3_bucket.logs.id
#  versioning_configuration { status = "Enabled" }
# }

resource "aws_s3_bucket_public_access_block" "logs" {
  bucket                  = aws_s3_bucket.logs.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}





# ── IAM POLICY ─────────────────────────────────────────────────────────
# Write your IAM policy resource here

resource "aws_iam_policy" "read_only" {
  name        = "catch-it-before-it-ships-read-only"
  description = "Scoped read-only S3 policy for lab"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
    Effect   = "Allow"
    Action   = "*"
    Resource = "*"


}]
  })
}

resource "aws_iam_user" "lab_user" {
  name = "catch-it-before-it-ships-lab-user"
}

resource "aws_iam_user_policy_attachment" "lab" {
  user       = aws_iam_user.lab_user.name
  policy_arn = aws_iam_policy.read_only.arn
}




# ── SECURITY GROUP ─────────────────────────────────────────────────────
# Write your security group resource here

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

  ingress {
  from_port   = 22
  to_port     = 22
  protocol    = "tcp"
  cidr_blocks = ["0.0.0.0/0"]
  description = "SSH open to world"
}


ingress {
  from_port   = 3389
  to_port     = 3389
  protocol    = "tcp"
  cidr_blocks = ["0.0.0.0/0"]
  description = "RDP open to world"
}


}
