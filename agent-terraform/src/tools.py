import boto3

# This client is specifically for inspecting Lambda functions — separate
# from the Bedrock client in agent.py, because it talks to a different
# AWS service with a different purpose.
lambda_client = boto3.client("lambda", region_name="us-east-1")


# This is the schema the model reads to know what tools exist and how to
# call them. It's pure description — no logic lives here, just the
# "menu" the model chooses from.
tool_config = {
    "tools": [
        {
            "toolSpec": {
                "name": "list_lambda_functions",
                "description": (
                    "Lists all AWS Lambda functions in the account/region, "
                    "including their name, runtime, and last modified date."
                ),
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
                "description": (
                    "Given a Lambda function name, returns its configuration "
                    "details (runtime, memory, timeout, last modified, etc.)"
                ),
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


def list_lambda_functions():
    """Real AWS call — no knowledge of the model or the agent loop at all."""
    response = lambda_client.list_functions()
    return [
        {
            "name": f["FunctionName"],
            "runtime": f.get("Runtime", "n/a"),
            "lastModified": f["LastModified"],
        }
        for f in response["Functions"]
    ]


def get_lambda_function_details(function_name):
    try:
        response = lambda_client.get_function(FunctionName=function_name)
        config = response["Configuration"]
        return {
            "name": config["FunctionName"],
            "runtime": config.get("Runtime", "n/a"),
            "memory": config.get("MemorySize", "n/a"),
            "timeout": config.get("Timeout", "n/a"),
            "lastModified": config.get("LastModified", "n/a"),
        }
    except lambda_client.exceptions.ResourceNotFoundException:
        return {"error": f"Function {function_name} not found."}


def execute_tool(tool_name, tool_input):
    """
    The single place that maps a tool name (a string the model sends back)
    to the actual Python function that does the work. agent.py calls this
    without needing to know the individual tool functions exist —
    this is the only file you touch when adding tool #3, #4, #5.
    """
    if tool_name == "list_lambda_functions":
        return list_lambda_functions()
    elif tool_name == "get_lambda_function_details":
        return get_lambda_function_details(tool_input["function_name"])
    else:
        raise ValueError(f"Unknown tool: {tool_name}")
