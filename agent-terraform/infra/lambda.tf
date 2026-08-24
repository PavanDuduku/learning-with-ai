module "lambda_function" {
  source  = "terraform-aws-modules/lambda/aws"
  version = "~> 8.0"

  function_name = "agent-service"
  handler       = "handler.lambda_handler"   # note: handler.py, not lambda_function.py
  runtime       = "python3.13"
  timeout       = 30
  memory_size   = 256

  source_path = [
    {
      path             = "${path.root}/../src"
      pip_requirements = "${path.root}/../requirements.txt"
    }
  ]

  create_role = false
  lambda_role = aws_iam_role.agent_role.arn

  tracing_mode = "Active"
}
