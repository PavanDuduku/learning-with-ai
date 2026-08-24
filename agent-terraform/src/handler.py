from aws_xray_sdk.core import patch_all
patch_all()  # must run before boto3 clients are created in agent.py/tools.py/storage.py

import json

from agent import run_agent
from storage import load_messages, save_messages


def lambda_handler(event, context):
    body = json.loads(event["body"]) if "body" in event and event["body"] else event

    session_id = body.get("session_id", "default")
    user_message = body.get("question", "What Lambda functions do I have?")

    messages = load_messages(session_id)
    answer, updated_messages = run_agent(user_message, messages)
    save_messages(session_id, updated_messages)

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"answer": answer})
    }
