resource "aws_cloudwatch_event_rule" "daily_4pm_berlin" {
  name        = "ec2-auto-terminate-schedule"
  description = "Runs Lambda at 2 PM Europe/Berlin"
  schedule_expression = "cron(0 16 * * ? *)"
}

resource "aws_cloudwatch_event_target" "lambda_target" {
  rule      = aws_cloudwatch_event_rule.daily_4pm_berlin.name
  target_id = "ec2-auto-terminate"
  arn       = aws_lambda_function.ec2_auto_terminate.arn
}

resource "aws_lambda_permission" "allow_events" {
  statement_id  = "AllowExecutionFromCloudWatch"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.ec2_auto_terminate.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.daily_4pm_berlin.arn
}