terraform {
  required_version = ">= 1.6.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  backend "s3" {
    bucket         = var.s3_backend_bucket
    dynamodb_table = var.dynamodb_lock_table
    region         = var.aws_region
    key            = "envs/dev/terraform.tfstate"
    encrypt        = true
  }
}

provider "aws" {
  region = var.aws_region
}

module "vpc" {
  source = "../../modules/vpc"

  name   = "mcp-dev"
  region = var.aws_region
}

module "eks" {
  source = "../../modules/eks"

  cluster_name       = "mcp-dev"
  vpc_id             = module.vpc.vpc_id
  private_subnet_ids = module.vpc.private_subnet_ids
  public_subnet_ids  = module.vpc.public_subnet_ids
}

module "iam" {
  source = "../../modules/iam"

  cluster_name = module.eks.cluster_name
  oidc_issuer  = module.eks.cluster_oidc_issuer
}

module "route53" {
  source = "../../modules/route53"

  zone_id      = var.route53_zone_id
  domain       = var.environment_domain
  cluster_name = module.eks.cluster_name
}

variable "aws_region" {
  type        = string
  description = "AWS region for deployment"
}

variable "route53_zone_id" {
  type        = string
  description = "Hosted zone ID for application records"
}

variable "environment_domain" {
  type        = string
  description = "Base domain for DNS entries"
}

variable "s3_backend_bucket" {
  type        = string
  description = "S3 bucket for Terraform state"
}

variable "dynamodb_lock_table" {
  type        = string
  description = "DynamoDB table for state locking"
}
