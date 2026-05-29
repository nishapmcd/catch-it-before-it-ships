#!/bin/bash
set -e

echo "==> Installing Terraform..."
TERRAFORM_VERSION="1.15.5"
curl -fsSL "https://releases.hashicorp.com/terraform/${TERRAFORM_VERSION}/terraform_${TERRAFORM_VERSION}_linux_amd64.zip" -o /tmp/terraform.zip
unzip -o /tmp/terraform.zip -d /tmp
sudo mv /tmp/terraform /usr/local/bin/terraform
rm /tmp/terraform.zip
terraform version

echo "==> Installing Checkov..."
pip3 install checkov --quiet
checkov --version

echo "==> All done. You are ready."
