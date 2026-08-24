resource "aws_cloudwatch_metric_alarm" "agent_errors" {
  alarm_name          = "agent-service-errors"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 1
  metric_name         = "Errors"
  namespace           = "AWS/Lambda"
  period              = 300
  statistic           = "Sum"
  threshold           = 0
  alarm_description   = "Alerts when the agent Lambda throws any error"

  dimensions = {
    FunctionName = module.lambda_function.lambda_function_name
  }
}
