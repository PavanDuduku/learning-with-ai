# agent-terraform

`agent-terraform` is a learning project that combines an AI agent with AWS serverless infrastructure. It uses Amazon Bedrock to answer questions and inspect AWS Lambda functions.

## Overview

The application receives a question through API Gateway, sends it to an Amazon Bedrock model, and can call tools that retrieve information about Lambda functions in the AWS account. Conversation history is saved in DynamoDB by session ID.

## Architecture

- **API Gateway** exposes the agent over HTTP.
- **AWS Lambda** runs the Python application.
- **Amazon Bedrock** provides the `amazon.nova-lite-v1:0` model.
- **DynamoDB** stores conversation history.
- **AWS Lambda API** is used by the agent tools to list and inspect functions.
- **Terraform** provisions and manages the AWS resources.
- **AWS X-Ray** traces requests.
- **CloudWatch** monitors Lambda errors.
- **GitHub Actions** runs Terraform plans and applies infrastructure changes.

## Project structure

```text
agent-terraform/
├── src/
│   ├── handler.py   # Lambda entry point and HTTP request handling
│   ├── agent.py     # Bedrock conversation and tool-use loop
│   ├── tools.py     # Agent tool definitions and AWS operations
│   └── storage.py   # DynamoDB conversation storage
└── infra/
    ├── lambda.tf
    ├── api-gateway.tf
    ├── dynamodb.tf
    ├── iam.tf
    ├── monitoring.tf
    └── backend.tf
```

## Request format

Send a JSON request containing a session ID and a question:

```json
{
  "session_id": "example-session",
  "question": "What Lambda functions do I have?"
}
```

The Lambda function returns a JSON response with the agent's answer.
