resource "aws_sns_topic" "ec2_shutdown_alerts" {
  name = "ec2-shutdown-alerts"
}

resource "aws_sns_topic_subscription" "email_sub" {
  topic_arn = aws_sns_topic.ec2_shutdown_alerts.arn
  protocol  = "email"
  endpoint  = var.alert_email
}