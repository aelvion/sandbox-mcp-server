variable "zone_id" {
  description = "Hosted zone ID"
  type        = string
}

variable "domain" {
  description = "Base domain for records"
  type        = string
}

variable "cluster_name" {
  description = "Name of the cluster"
  type        = string
}

resource "aws_route53_record" "app" {
  zone_id = var.zone_id
  name    = "api.${var.domain}"
  type    = "CNAME"
  ttl     = 60
  records = ["lb.${var.cluster_name}.example.com"]
}

output "record_fqdn" {
  value = aws_route53_record.app.fqdn
}
