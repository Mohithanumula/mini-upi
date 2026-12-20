provider "aws" {
  alias  = "us_east_1"
  region = "us-east-1"
}

variable "alert_email" {
  type        = string
  description = "Email that receives billing alerts"
}

resource "aws_sns_topic" "billing_alerts" {
  provider = aws.us_east_1
  name     = "billing-alerts"
}

resource "aws_sns_topic_subscription" "billing_email" {
  provider  = aws.us_east_1
  topic_arn = aws_sns_topic.billing_alerts.arn
  protocol  = "email"
  endpoint  = var.alert_email
}

resource "aws_cloudwatch_metric_alarm" "billing_over_5" {
  provider            = aws.us_east_1
  alarm_name          = "billing-over-5-usd"
  namespace           = "AWS/Billing"
  metric_name         = "EstimatedCharges"
  dimensions          = { Currency = "USD" }
  statistic           = "Maximum"
  period              = 21600
  evaluation_periods  = 1
  threshold           = 5
  comparison_operator = "GreaterThanThreshold"
  alarm_actions       = [aws_sns_topic.billing_alerts.arn]
}