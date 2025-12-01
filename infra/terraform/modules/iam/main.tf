variable "cluster_name" {
  type        = string
  description = "EKS cluster name"
}

variable "oidc_issuer" {
  type        = string
  description = "OIDC issuer from EKS cluster"
}

data "tls_certificate" "cluster" {
  url = var.oidc_issuer
}

resource "aws_iam_openid_connect_provider" "oidc" {
  url             = var.oidc_issuer
  client_id_list  = ["sts.amazonaws.com"]
  thumbprint_list = [data.tls_certificate.cluster.certificates[0].sha1_fingerprint]
}

resource "aws_iam_role" "service_account" {
  name = "${var.cluster_name}-sa-role"

  assume_role_policy = data.aws_iam_policy_document.sa_assume_role.json
}

data "aws_iam_policy_document" "sa_assume_role" {
  statement {
    actions = ["sts:AssumeRoleWithWebIdentity"]

    principals {
      type        = "Federated"
      identifiers = [aws_iam_openid_connect_provider.oidc.arn]
    }

    condition {
      test     = "StringEquals"
      variable = "${replace(var.oidc_issuer, "https://", "")}:sub"
      values   = ["system:serviceaccount:default:mcp"]
    }
  }
}

output "oidc_provider_arn" {
  value = aws_iam_openid_connect_provider.oidc.arn
}

output "service_account_role_arn" {
  value = aws_iam_role.service_account.arn
}
