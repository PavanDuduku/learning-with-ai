import boto3
import json
from aws_xray_sdk.core import patch_all

patch_all()
bedrock = boto3.client("bedrock-runtime")
lambda_client = boto3.client("lambda")
dynamodb = boto3.resource("dynamodb")

MODEL_ID = "amazon.nova-lite-v1:0"
table = dynamodb.Table("agent-conversations")

# 1. Define the tool the model is allowed to call
tool_config = {
    "tools": [
        {
            "toolSpec": {
                "name": "list_lambda_functions",
                "description": "Lists all AWS Lambda functions in the account/region, including their name, runtime, and last modified date.",
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                }
            }
        },
        {
            "toolSpec": {
                "name": "get_lambda_function_details",
                "description": "Given a Lambda function name, returns its configuration details (runtime, memory, timeout, last modified, etc.)",
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {
                            "function_name": {
                                "type": "string",
                                "description": "The name of the Lambda function to retrieve details for."
                            }
                        },
                        "required": ["function_name"]
                    }
                }
            }
        }
    ]
}

# 2. The actual Python function behind the tool
def list_lambda_functions():
    response = lambda_client.list_functions()
    functions = [
        {"name": f["FunctionName"], "runtime": f.get("Runtime", "n/a"), "lastModified": f["LastModified"]}
        for f in response["Functions"]
    ]
    return functions

def get_lambda_function_details(function_name):
    try:
        response = lambda_client.get_function(FunctionName=function_name)
        config = response["Configuration"]
        details = {
            "name": config["FunctionName"],
            "runtime": config.get("Runtime", "n/a"),
            "memory": config.get("MemorySize", "n/a"),
            "timeout": config.get("Timeout", "n/a"),
            "lastModified": config.get("LastModified", "n/a"),
        }
        return details
    except lambda_client.exceptions.ResourceNotFoundException:
        return {"error": f"Function {function_name} not found."}

def run_agent(user_message, messages=None):
    if messages is None:
        messages = []
    messages.append({"role": "user", "content": [{"text": user_message}]})

    while True:
        response = bedrock.converse(
            modelId=MODEL_ID,
            messages=messages,
            toolConfig=tool_config,
        )

        stop_reason = response["stopReason"]
        output_message = response["output"]["message"]
        messages.append(output_message)  # keep the model's turn in history

        if stop_reason == "tool_use":
            tool_use_blocks = [c["toolUse"] for c in output_message["content"] if "toolUse" in c]
            tool_result_contents = []

            for block in tool_use_blocks:
                tool_name = block["name"]
                tool_use_id = block["toolUseId"]
                tool_input = block.get("input", {})

                print(f"[agent is calling tool: {tool_name} with input {tool_input}]")

                try:
                    if tool_name == "list_lambda_functions":
                        result = list_lambda_functions()
                    elif tool_name == "get_lambda_function_details":
                        result = get_lambda_function_details(tool_input["function_name"])
                    else:
                        result = {"error": f"Unknown tool {tool_name}"}
                        raise ValueError(result["error"])
                    status = "success"
                except Exception as e:
                    result = {"error": str(e)}
                    status = "error"

                tool_result_contents.append({
                    "toolResult": {
                        "toolUseId": tool_use_id,
                        "content": [{"json": {"result": result}}],
                        "status": status
                    }
                })

            messages.append({"role": "user", "content": tool_result_contents})
            continue

        else:
            final_text = next(c["text"] for c in output_message["content"] if "text" in c)
            return final_text, messages

def load_messages(session_id):
    response = table.get_item(Key={"session_id": session_id})
    item = response.get("Item")
    return json.loads(item["messages"]) if item else []

def save_messages(session_id, messages):
    table.put_item(Item={"session_id": session_id, "messages": json.dumps(messages)})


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
